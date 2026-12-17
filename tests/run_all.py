"""跑全部测试文件（零依赖）。"""
import importlib.util
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
total = passed = failed = 0
for f in sorted(HERE.glob("test_*.py")):
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for name in dir(mod):
        if not name.startswith("test_"):
            continue
        fn = getattr(mod, name)
        total += 1
        try:
            fn()
            passed += 1
        except Exception:
            print(f"FAIL {f.name}::{name}")
            traceback.print_exc()
            failed += 1
print(f"\n{passed}/{total} passed, {failed} failed")
raise SystemExit(1 if failed else 0)
