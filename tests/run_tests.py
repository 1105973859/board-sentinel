"""零依赖测试运行器（无 pytest 环境用）：python3 tests/run_tests.py"""
import importlib.util
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("test_rules", HERE / "test_rules.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

tests = [(n, getattr(mod, n)) for n in dir(mod) if n.startswith("test_")]
passed = failed = 0
for name, fn in tests:
    try:
        fn()
        print(f"PASS {name}")
        passed += 1
    except Exception:
        print(f"FAIL {name}")
        traceback.print_exc()
        failed += 1

print(f"\n{passed} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
