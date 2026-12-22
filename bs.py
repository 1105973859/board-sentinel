"""免环境变量启动器：python bs.py --dump-dir ... （等价于 python -m agent.main）"""
import runpy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
runpy.run_module("agent.main", run_name="__main__")
