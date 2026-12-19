import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent import llm                      # noqa: E402
from agent.types import Finding, Severity  # noqa: E402


def _f(rule_id="BOM002", title="位号重复：R1 出现 2 次"):
    return Finding(rule_id=rule_id, severity=Severity.BLOCK, title=title,
                   location="R1", detail="重复位号", suggestion="重新编号")


def test_from_env_none_without_key(monkeypatch=None):
    import os
    old = os.environ.pop("BS_LLM_API_KEY", None), os.environ.pop("MODELSCOPE_API_KEY", None)
    try:
        assert llm.from_env() is None
    finally:
        for k, v in zip(("BS_LLM_API_KEY", "MODELSCOPE_API_KEY"), old):
            if v:
                os.environ[k] = v


def test_chat_parses_json_array():
    def fake_transport(cfg, payload):
        assert payload["model"] == "m"
        return {"choices": [{"message": {"content": json.dumps(
            [{"rule_id": "BOM002", "explain": "重复位号会被贴片程序拒绝", "fix": "重新编号"}],
            ensure_ascii=False)}}]}

    cfg = llm.LlmConfig(base_url="http://x/v1", api_key="k", model="m")
    out = llm.chat(cfg, [_f()], transport=fake_transport)
    assert out["BOM002"]["fix"] == "重新编号"


def test_chat_handles_code_fence():
    def fake_transport(cfg, payload):
        content = "```json\n[{\"rule_id\":\"BOM001\",\"explain\":\"e\",\"fix\":\"f\"}]\n```"
        return {"choices": [{"message": {"content": content}}]}

    cfg = llm.LlmConfig(base_url="http://x/v1", api_key="k", model="m")
    out = llm.chat(cfg, [_f()], transport=fake_transport)
    assert out["BOM001"]["explain"] == "e"


def test_enrich_falls_back_on_error():
    def boom(cfg, payload):
        raise RuntimeError("network down")

    cfg = llm.LlmConfig(base_url="http://x/v1", api_key="k", model="m")
    out = llm.enrich([_f()], cfg=cfg, transport=boom)
    assert "BOM002" in out and "修复" in out["BOM002"]


def test_enrich_falls_back_without_config():
    import os
    saved = {k: os.environ.pop(k, None) for k in ("BS_LLM_API_KEY", "MODELSCOPE_API_KEY")}
    try:
        out = llm.enrich([_f()], cfg=None, transport=None)
    finally:
        for k, v in saved.items():
            if v:
                os.environ[k] = v
    assert "BOM002" in out


def test_enrich_uses_model_output():
    def fake_transport(cfg, payload):
        return {"choices": [{"message": {"content": json.dumps(
            [{"rule_id": "BOM002", "explain": "模型解释", "fix": "模型修复"}], ensure_ascii=False)}}]}

    cfg = llm.LlmConfig(base_url="http://x/v1", api_key="k", model="m")
    out = llm.enrich([_f()], cfg=cfg, transport=fake_transport)
    assert out["BOM002"] == "模型解释 修复：模型修复"
