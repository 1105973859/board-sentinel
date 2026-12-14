# CLI 能力边界清单（精读文档 + 实测，持续更新）

> 依据：prodocs.lceda.cn CLI 文档、cli-for-ai.md、本机 4.1.128 实测。与安装版输出冲突时，以 `lceda-pro --help` 实测为准。

## 已实测确认（2026-12-13/14，headless 彩色丝印示例工程）

- `doctor` → connected:true，bridgeVersion 4.1.128.eafc08c8，versionMatch:true
- `open --path <eprj2> --headless true` → 会话创建成功；`session close --destroy` 干净回收
- 桥接按 Windows 用户隔离：CLI 必须与编辑器同用户运行
- PowerShell 无法直接捕获本程序 stdout，需 `Start-Process -RedirectStandardOutput`
- **PCB 链路全通**：`dmt_Pcb.getAllPcbsInfo` → `openDocument` → `waitForDocumentReady`（ready:true）→ `pcb_Drc.check(true,false,true)` 返回结构化违规（实测检出 1 条 Clearance Error / Line to Via，嵌套 name/list/errorType 结构）——F5 审查输入可行 ✅
- `doc api --search` 确认签名：`sch_ManufactureData.getBomFile(fileName, csv|xlsx, template, filterRules…)`、`sch_Netlist.getNetlist`、`sch_ManufactureData.getPngFile`、`dmt_Board.getBoardInfo`、`pcb_Layer` 全套

## 待解问题（下次实测重点）

- ⚠️ headless 下 `dmt_Schematic.getAllSchematicPagesInfo()` 返回 undefined；netlist/bom 链 invoke 超时挂起 → 疑 SCH_* 画布类接口需要可见窗口或先激活原理图编辑器（文档原话：waitForAllDocsConsistent 仅在原理图编辑器激活时可用）。下一步用可见窗口模式重测
- `dmt_Board.getAllBoardsInfo()` 在 PCB 文档激活后仍返回空数组 → 参数形态待查（doc api --class-name DMT_Board 细看）
- `invoke` 超时后代码仍在 render 内跑，必须 session close --destroy 兜底；探测脚本要拆小步短超时（本轮已验证此法有效）
- 丝印关键词检索 0 命中 → 丝印层实际走 `EPCB_LayerId` 枚举（TopSilkLayer 类），待确认枚举名

## 对本项目关键的只读能力（待逐项实测）

| 能力 | API（初判） | 用途 | 实测状态 |
|---|---|---|---|
| BOM 导出 | sch_ManufactureData / dmt 系列 | F2 输入 | ☐ |
| 网表读取 | sch_Document 系列 | F1/F5 | ☐ |
| DRC 执行与结果 | sch_Drc / pcb_Drc | F5 | ☐ |
| 元件/焊盘几何 | pcb_Source* / PCB_Pad 系列 | F3/F4 | ☐ |
| 板框参数 | dmt_Board 系列 | F4 越界判定 | ☐ |
| 截图取证 | sch/pcb_ManufactureData.getPngFile | 报告配图 | ☐ |
| 格式校验 | format validate（独立于编辑器） | T 案例自检 | ☐ |

## 已知红线/坑

- 写盘类 API 是异步的：落盘前 `waitForPersistReady`，读画布派生数据前 `waitForAllDocsConsistent`
- 不要绕过编辑器直接改 .eprj3（双向同步竞态）
- `--code` 有 ~32KB 命令行长度限制，大代码走 `--code-file`
- 批量 open 必须 `session close --destroy`，否则泄漏渲染进程
- 在线模式不可切换进来；系统库离线可用，在线服务不可用
