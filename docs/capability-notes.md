# CLI 能力边界清单（精读文档 + 实测，持续更新）

> 依据：prodocs.lceda.cn CLI 文档、cli-for-ai.md、本机 4.1.128 实测。与安装版输出冲突时，以 `lceda-pro --help` 实测为准。

## 已实测确认（2026-12-13/14，headless 彩色丝印示例工程）

- `doctor` → connected:true，bridgeVersion 4.1.128.eafc08c8，versionMatch:true
- `open --path <eprj2> --headless true` → 会话创建成功；`session close --destroy` 干净回收
- 桥接按 Windows 用户隔离：CLI 必须与编辑器同用户运行
- PowerShell 无法直接捕获本程序 stdout，需 `Start-Process -RedirectStandardOutput`
- **PCB 链路全通**：`dmt_Pcb.getAllPcbsInfo` → `openDocument` → `waitForDocumentReady`（ready:true）→ `pcb_Drc.check(true,false,true)` 返回结构化违规（实测检出 1 条 Clearance Error / Line to Via，嵌套 name/list/errorType 结构）——F5 审查输入可行 ✅
- `doc api --search` 确认签名：`sch_ManufactureData.getBomFile(fileName, csv|xlsx, template, filterRules…)`、`sch_Netlist.getNetlist`、`sch_ManufactureData.getPngFile`、`dmt_Board.getBoardInfo`、`pcb_Layer` 全套

## 12-15 复查（重要更正）

- **此前"SCH 接口不可用"是误判**：五个官方示例工程（3D外壳/FPC补强/彩色丝印/面板按键/双面阻抗）经逐一验证**全部为纯 PCB 演示工程，没有原理图**。`getAllSchematicPagesInfo()` 返回空数组（不是 undefined 崩溃），netlist 返回空串，BOM 返回 undefined，`sch_Drc.check` 报 doctype(0) not support —— 全是"无原理图"的正常表现
- 结论：SCH 链路**尚未被证伪**，需要带原理图的工程才能验证（自建测试工程计划内）
- 可见窗口 vs headless 对本轮结论无影响（两种模式行为一致）

## 12-15 晚 · M1 能力闭环完成（BS-Test-01 实测全绿）

在 GUI 新建的 BS-Test-01（自带原理图 P1 + PCB）上实测：

| 能力 | 实测结果 |
|---|---|
| `getAllSchematicPagesInfo` | ✅ `[{name:"P1"}]` |
| `openDocument` + `waitForDocumentReady` | ✅ tab + ready:true |
| `sch_Netlist.getNetlist` | ✅ JSON 字符串 1098 字符（version/projectId/components/designRule） |
| `sch_ManufactureData.getBomFile("x","csv")` | ✅ File 对象 206 字节 |
| `getPngFile(width:1000)` | ✅ PNG 118KB（**需要先 openDocument，否则 30s 超时**） |
| `sch_Drc.check()` | ✅ 通过返回 true（空工程） |
| `pcb_Drc.check(true,false,true)` | ✅ 结构化违规（前轮在示例工程检出任 1 条 Clearance） |

**关键坑位（已固化）**：
- BOM CSV 是 **UTF-16LE + BOM**，解码必须先看 `FF FE` 头，否则全是 `\x00` 乱码
- `getPngFile` 在无激活文档时挂死 30s → 先 openDocument + ready
- `Start-Process -ArgumentList` 会拆散含空格的参数 → 长 JS 一律 `--code-file`
- `dmt_Project.createProject` 建出的工程**不含任何文档**，且离线模式可能忽略 fileFormat 生成单文件 .eprj3 → 测试工程走 GUI 新建更省事
- invoke 超时后代码仍在跑 → `session close --destroy` 兜底

## 待解问题

- `dmt_Board.getAllBoardsInfo()` 返回空数组 → 参数形态待查
- 丝印层枚举（`EPCB_LayerId` 具体成员名）待确认
- 元件放置（Source API 批量写）未实测 → 下一步造 T1/T2 埋错工程用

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
