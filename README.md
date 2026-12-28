# 板前哨（Board Sentinel）

> 参赛作品 · **#嘉立创EDA AI生态热身赛** · AI Agent 赛道
> 演示视频：https://www.bilibili.com/video/BV1Zm2FzAEU8/

> 嘉立创 EDA「AI 驱动硬件开发工具生态」热身赛 · AI Agent 赛道参赛作品
> **一句话**：转板前的最后一道防线——自动审查 BOM / 封装 / 丝印 / DRC，输出修复清单与转板风险报告。

## 状态

- 🟢 开发中（立项提交：2026-12-13，本仓库自立项日起连续记录开发过程）
- 目标提交截止：2027-02-12
- 当前状态：审查引擎四层规则全部落地并在真实工程上回归通过；测试案例 5/5（含官方示例与用户真实工程两份真实数据）

## 解决什么问题

小批量打板场景里，BOM 缺漏、封装与焊盘不匹配、丝印压盘、DRC 违例这类错误往往到板子到手才暴露，一次白打损失 3-7 天工期和重制成本。现有 DRC 只查电气规则，缺少面向「转板成功」的综合审查。

## 核心功能（规划）

1. **拉工程**：通过嘉立创 EDA 专业版 CLI（`lceda-pro`）读取 `.eprj3` 工程数据（网表 / BOM / 板框参数）
2. **四层审查**：BOM 完整性 → 封装/焊盘匹配 → 丝印工艺边界 → DRC 与设计规范
3. **修复清单**：带定位（图页/坐标/元件位号）的可执行修复建议，模型生成人话解读
4. **转板风险报告**：Markdown / HTML 一页纸结论（评分 0-100）
5. **复检闭环**：修复后重新审查，`--compare` 输出已修复/新增/仍存在差异对比

实测战果：官方"彩色丝印"示例工程被检出 2 条真实间距违规；用户自建工程压焊盘丝印被 SILK001 命中。

## 技术路线

- 运行环境：嘉立创 EDA 专业版客户端 V4.1.128（CLI 内置，半离线模式 + 本地工程）
- AI 模型：DeepSeek、阿里通义千问（规则解释与修复建议生成）
- 架构：CLI 只读拉数 → 审查规则引擎 → LLM 解读/建议 → Markdown/HTML 报告

## 快速开始

```bash
git clone https://github.com/1105973859/board-sentinel.git
cd board-sentinel

# 1) 单元测试（零依赖，无需 EDA）
python3 tests/run_all.py

# 2) 三个可运行测试案例（T1 BOM 埋错 / T2 丝印DRC / T3 修复后全绿）
python3 tests/cases/run_cases.py

# 3) 用真实工程数据出报告
python3 -m agent.main --from-dump dump.json --dump-dir out/ --out report.md
```

### 接入模型（可选，用于生成人话解读）

任意 OpenAI 兼容端点均可（ModelScope / DeepSeek / 通义 / 本地 Ollama）：

```bash
export BS_LLM_API_KEY=sk-xxx
export BS_LLM_BASE_URL=https://api-inference.modelscope.cn/v1   # 默认值
export BS_LLM_MODEL=Qwen/Qwen3.8-Flash-Next                    # 默认值
python3 -m agent.main --dump-dir out/ --project Demo --out report.md
```

无 key 或调用失败时自动降级为模板文案，测试与离线演示不受影响。

### 在真实工程上运行（Windows + 嘉立创EDA专业版客户端）

```powershell
# 1. 打开工程并拿到会话 ID
lceda-pro open --path "C:\path\to\Project.eprj2" --headless true

# 2. 导出工程数据
lceda-pro invoke --session <sessionId> --code-file src/extract/dump.js --timeout 180000 > dump.json

# 3. 生成报告
python -m agent.main --from-dump dump.json --dump-dir out\ --out report.md
```

## 目录结构

```
src/extract/dump.js     编辑器内数据抽取（工程/网表/BOM/DRC）
src/agent/cli.py        lceda-pro 子进程封装
src/agent/ingest.py     dump → 规则输入
src/agent/rules/        BOM / DRC 规则
src/agent/llm.py        模型接入（OpenAI 兼容 + 自动降级）
src/agent/report.py     转板风险报告（Markdown）
tests/cases/            T1/T2/T3 可运行案例
```

## 文档索引

- [验收目标表](docs/acceptance-criteria.md)
- [CLI 能力边界清单](docs/capability-notes.md)
- [赛事合规核对](docs/compliance-checklist.md)
- [开发计划](docs/plan.md)
- [测试案例说明](tests/README.md)

## 开发记录约定

本仓库 commit 历史即真实开发过程记录：每个可验证的进展独立提交，不使用 squash，不补写历史。

## License

MIT
