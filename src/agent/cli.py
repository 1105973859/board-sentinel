"""lceda-pro CLI 封装（在装 EDA 客户端的 Windows 机器上运行）。

要点：
- 本程序 stdout 在 PowerShell 下抓不到 → 一律用 subprocess 直接拿（Python 可以）
- invoke 超时后执行仍在继续 → 调用方负责 session close --destroy
- --code 有 ~32KB 限制且易被 shell 拆参数 → 统一走 --code-file
"""
from __future__ import annotations

import json
import os
import subprocess
import tempfile
import time
import uuid
from pathlib import Path
from typing import Any

DEFAULT_EXE = r"E:\lceda-pro\lceda-pro.exe"


class LcedaCli:
    def __init__(self, exe: str | None = None, timeout: int = 180):
        self.exe = exe or os.environ.get("LCEDA_PRO_EXE", DEFAULT_EXE)
        self.timeout = timeout

    # -- 基础调用 -------------------------------------------------------
    def run(self, *args: str, timeout: int | None = None) -> dict[str, Any]:
        cmd = [self.exe, *args]
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout or self.timeout, encoding="utf-8", errors="replace")
        raw = (proc.stdout or "").strip()
        # 输出前面可能混有 Electron 噪音，取最后一个 JSON 对象
        start = raw.find("{")
        if start < 0:
            return {"ok": False, "error": {"code": "NO_OUTPUT",
                                           "message": (proc.stderr or raw or "no output")[:500]}}
        try:
            return json.loads(raw[start:])
        except json.JSONDecodeError:
            return {"ok": False, "error": {"code": "BAD_JSON", "message": raw[start:start + 500]}}

    def doctor(self) -> dict[str, Any]:
        return self.run("doctor")

    def sessions(self) -> list[dict[str, Any]]:
        r = self.run("session", "list")
        return r.get("value", []) if r.get("ok") else []

    # -- 会话 -----------------------------------------------------------
    def open(self, project_path: str | None = None, headless: bool = True) -> str | None:
        args = ["open"]
        if project_path:
            args += ["--path", project_path]
        if headless:
            args += ["--headless", "true"]
        r = self.run(*args, timeout=120)
        return (r.get("value") or {}).get("sessionId")

    def close(self, session: str, destroy: bool = True) -> dict[str, Any]:
        args = ["session", "close", "--session", session]
        if destroy:
            args.append("--destroy")
        return self.run(*args, timeout=60)

    # -- 执行 -----------------------------------------------------------
    def invoke_file(self, session: str, js_path: str | Path, timeout_ms: int = 180000) -> dict[str, Any]:
        return self.run("invoke", "--session", session, "--code-file", str(js_path),
                        "--timeout", str(timeout_ms), timeout=timeout_ms // 1000 + 30)

    def invoke_code(self, session: str, code: str, timeout_ms: int = 60000) -> dict[str, Any]:
        """短代码内联执行（会写临时文件，避免命令行长度/引号问题）。"""
        tmp = Path(tempfile.gettempdir()) / f"bs-invoke-{uuid.uuid4().hex}.js"
        tmp.write_text(code, encoding="utf-8")
        try:
            return self.invoke_file(session, tmp, timeout_ms)
        finally:
            tmp.unlink(missing_ok=True)

    # -- 高层：整工程 dump ------------------------------------------------
    def dump_project(self, project_path: str, dump_js: str | Path) -> dict[str, Any]:
        sid = self.open(project_path, headless=True)
        if not sid:
            raise RuntimeError("打开工程失败")
        try:
            time.sleep(5)  # 等工程加载
            r = self.invoke_file(sid, dump_js, timeout_ms=180000)
            if not r.get("ok"):
                raise RuntimeError(f"dump 失败: {r.get('error')}")
            return r["value"]
        finally:
            self.close(sid, destroy=True)
