#!/usr/bin/env bash
# 一键跑全部测试：单元测试 + 三个可运行案例
set -e
cd "$(dirname "$0")"
echo "== 单元测试 =="
python3 tests/run_all.py
echo
echo "== 可运行案例 T1/T2/T3 =="
python3 tests/cases/run_cases.py
