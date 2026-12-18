# 开发计划（里程碑）

> 2026-12-15 定稿。目标：**冲奖**——保底完赛拿福利，争取特/金/银（offer 档）。
> 原则：每个里程碑结束必有可验证产物 + commit。

## M1 能力闭环（12-15 ~ 12-16）
- [x] doctor / open / session 闭环（12-13）
- [x] PCB 链路实测：openDocument → waitForDocumentReady → pcb_Drc.check 返回结构化违规（12-14）
- [x] SCH 链路实测：pages / netlist / BOM / PNG / sch_Drc 全部通过（12-15，BS-Test-01）
- [x] 能力清单 docs/capability-notes.md 全绿（12-16 复核 getAllBoardsInfo 可用）

## M2 数据抽取层（12-16 ~ 12-18）
- [x] `src/extract/dump.js`：工程/原理图/图页/PCB/网表/BOM/DRC 一次导出（12-16）
- [x] `src/agent/cli.py`：lceda-pro 子进程封装（超时、会话清理、JSON 解析）
- [x] `src/agent/ingest.py`：BOM CSV 解析 + dump 落盘；main.py --from-dump 一步入库
- [ ] 器件放置（Source API add）实测 → 用来自动化造 T1/T2 埋错工程
- [x] 对官方示例工程跑通全量 dump（含几何段），T4 fixtures 入库（12-19）

## M3 审查规则引擎（12-17 ~ 12-20）
- [ ] **[P0] 模型接入层 `src/agent/llm.py`**：对 findings 生成解释与修复建议（DeepSeek/通义千问，OpenAI 兼容）；无 key 时模板降级，保证离线测试可跑
- [x] BOM 层：缺位号 / 重复位号 / 空封装 / 无制造商件（12-17）
- [x] 封装层：焊盘尺寸/异网重叠（12-19）；引脚数比对待真实工程
- [x] 丝印层：几何规则已实现（12-19）；丝印图层枚举已确认 3/4/11，待含丝印的真实工程回归
- [x] DRC 层：违例解析 + 分级（12-17）
- [ ] 单元测试：每条规则 ≥2 正例 1 反例（pytest，不依赖 EDA）

## M3.5 三个可运行测试案例（评委交付物，12-19 ~ 12-21）
- [ ] T1：BOM 三处埋错（缺位号/重复位号/空封装）→ fixture + expected + 一键运行
- [ ] T2：封装丝印四处埋错 → 同上
- [ ] T3：修复回路（T1 修复后复检全绿）
- 每个案例 = `tests/cases/Tx/`（fixture 工程 dump + expected.json + run.sh）

## M4 报告与闭环（12-20 ~ 12-26）
- [ ] Markdown/HTML 转板风险报告（评分 + 修复清单 + 证据截图）
- [ ] 修复后一键复检（前后对比）
- [ ] 埋错工程 T1/T2 联调（用户出工程，我写断言）

## M5 演示与提交（12-27 ~ 2027-01-20）
- [ ] 端到端演示脚本（一条命令：拉工程→审查→报告）
- [ ] 演示视频脚本 + 录制（屏幕录制+配音，不露脸）
- [ ] README 快速开始打磨（陌生人 10 分钟复现）
- [ ] 缓冲/评审维度补强（社区贡献、文档质量）

## 风险
- SCH 接口在 headless 下不可用 → 方案：要求编辑器保持打开（演示场景合理）
- 嘉立创工艺参数需从官方工艺页核对 → 丝印规则参数化，避免写死
- 比赛审核结果未知 → 不阻塞开发
- **合规硬性缺口：AI Agent 赛道必须接入模型**（见 docs/compliance-checklist.md），P0 优先补齐
