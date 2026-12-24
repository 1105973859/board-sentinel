"""模型接入层（AI Agent 赛道硬性要求）。

设计：
- OpenAI 兼容 /chat/completions，可指向 ModelScope / DeepSeek / 通义 / 本地 Ollama
- 无 key 或调用失败时**自动降级为模板文案**，保证离线测试与演示不中断
- 一次请求批量解读全部 findings，控制成本
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Callable, Iterable

from .types import Finding, Severity

DEFAULT_BASE_URL = "https://api-inference.modelscope.cn/v1"
DEFAULT_MODEL = "Qwen/Qwen3.8-Flash-Next"

_SYSTEM = (
    "你是资深硬件工程师，专精 PCB 转板（打样）前的设计审查。"
    "用户会给出一批审查发现，每条带唯一 key。请逐条给出：一句针对性的人话解释（为什么这是问题，"
    "要结合该条的定位/位号，不要复述规则文案）+ 一句可执行的修复动作。"
    "只输出 JSON 数组，元素形如 {\"key\": \"BOM002|R1\", \"rule_id\": \"BOM002\", \"explain\": \"...\", \"fix\": \"...\"}，不要多余文字。"
)


@dataclass
class LlmConfig:
    base_url: str
    api_key: str
    model: str
    timeout: int = 60


def from_env() -> LlmConfig | None:
    key = os.environ.get("BS_LLM_API_KEY") or os.environ.get("MODELSCOPE_API_KEY") or ""
    if not key.strip():
        return None
    return LlmConfig(
        base_url=os.environ.get("BS_LLM_BASE_URL", DEFAULT_BASE_URL).rstrip("/"),
        api_key=key.strip(),
        model=os.environ.get("BS_LLM_MODEL", DEFAULT_MODEL),
        timeout=int(os.environ.get("BS_LLM_TIMEOUT", "60")),
    )


def _http_post(cfg: LlmConfig, payload: dict) -> dict:
    req = urllib.request.Request(
        f"{cfg.base_url}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {cfg.api_key}",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=cfg.timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _extract_content(resp: dict) -> str:
    choices = resp.get("choices") or []
    if not choices:
        raise ValueError("empty choices")
    return (choices[0].get("message") or {}).get("content") or ""


def chat(cfg: LlmConfig, findings: Iterable[Finding],
         transport: Callable[[LlmConfig, dict], dict] | None = None) -> dict[str, dict]:
    """批量解读 findings，返回 {rule_id: {explain, fix}}。失败抛异常由上层降级。"""
    findings = list(findings)
    items = [
        {"key": f"{f.rule_id}|{f.location}", "rule_id": f.rule_id,
         "severity": f.severity.value, "title": f.title,
         "location": f.location, "detail": f.detail}
        for f in findings
    ]
    if not items:
        return {}
    payload = {
        "model": cfg.model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": json.dumps(items, ensure_ascii=False)},
        ],
    }
    resp = (transport or _http_post)(cfg, payload)
    content = _extract_content(resp).strip()
    # 容错：剥掉可能的 ```json 包裹
    if content.startswith("```"):
        content = content.strip("`")
        content = content[content.find("["):] if "[" in content else content
    try:
        data = json.loads(content)
    except json.JSONDecodeError:
        start, end = content.find("["), content.rfind("]")
        if start < 0 or end <= start:
            raise ValueError("模型输出非 JSON")
        data = json.loads(content[start:end + 1])
    out: dict[str, dict] = {}
    for item in data if isinstance(data, list) else []:
        rid = str(item.get("rule_id") or "")
        key = str(item.get("key") or rid)
        if rid or key:
            out[key or rid] = {"explain": str(item.get("explain") or ""),
                               "fix": str(item.get("fix") or "")}
    return out


_FALLBACK_EXPLAIN = {
    "BOM000": "工程里没有任何可导出元件，通常意味着原理图未完成或图页被排除在 BOM 之外。",
    "BOM001": "没有位号的元件无法贴片定位，工厂会退回工程。",
    "BOM002": "同一位号对应多个器件，贴片程序会冲突。",
    "BOM003": "没有封装的元件无法生成 PCB 与制造文件。",
    "BOM004": "缺制造商料号时采购需人工替代，打样可忍受、量产必须补。",
    "DRC000": "DRC 未通过但未取明细，无法定位问题。",
    "DRC001": "该违规会导致开路/短路或加工不良，转板前应处理。",
}


def fallback_text(finding: Finding) -> str:
    base = _FALLBACK_EXPLAIN.get(finding.rule_id, finding.detail or finding.title)
    fix = finding.suggestion or "按规则提示修改后复检。"
    return f"{base} 修复：{fix}"


def enrich(findings: list[Finding], cfg: LlmConfig | None = None,
           transport: Callable[[LlmConfig, dict], dict] | None = None) -> dict[str, str]:
    """给每条 finding 配一段解读；模型不可用时用模板。返回 {rule_id: 文本}。"""
    cfg = cfg or from_env()
    if cfg is not None:
        try:
            data = chat(cfg, findings, transport=transport)
            return {
                rid: f"{v['explain']} 修复：{v['fix']}".strip()
                for rid, v in data.items() if v.get("explain") or v.get("fix")
            }
        except Exception:  # 网络/解析/额度问题一律降级
            pass
    return {f.rule_id: fallback_text(f) for f in findings}
