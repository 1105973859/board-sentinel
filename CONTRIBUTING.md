# 参与贡献

欢迎 Issue 和 PR！板前哨是开源的嘉立创EDA转板前审查工具。

## 开发环境
- Python ≥ 3.10（运行时零第三方依赖）
- 测试：`./run_tests.sh`（单元测试 + 可运行案例，无需安装 EDA 客户端）
- 与 EDA 联调：需 Windows + 嘉立创EDA专业版 ≥ 4.1.70（半离线模式即可，无需登录）

## 目录导览
- `src/extract/dump.js` —— 编辑器内数据抽取（改数据源先看这里）
- `src/agent/rules/` —— 审查规则（每条规则一个 rule_id，新增规则请同步补测试与验收表）
- `src/agent/llm.py` —— 模型解读层（OpenAI 兼容，可换任意后端）
- `docs/acceptance-criteria.md` —— 验收目标表（新功能请勾选对应条目并附证据）

## 提交规范
- 一个 PR 做一件事；标题用 `feat:/fix:/docs:/test:` 前缀
- 新增规则必须带：单测（正例+反例）+ 至少一个可运行案例（`tests/cases/`）
- 涉及 EDA API 的行为变化，请在 `docs/capability-notes.md` 记录实测结论

## 规则贡献特别欢迎
嘉立创工艺参数相关的误报/漏报是最有价值的反馈——提 Issue 时请附（脱敏后的）工程 dump JSON。
