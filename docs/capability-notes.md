# CLI 能力边界清单（精读文档 + 实测，持续更新）

> 依据：prodocs.lceda.cn CLI 文档、cli-for-ai.md、本机 4.1.128 实测。与安装版输出冲突时，以 `lceda-pro --help` 实测为准。

## 已实测确认（2026-12-13）

- `doctor` → connected:true，bridgeVersion 4.1.128.eafc08c8，versionMatch:true
- `open --path <eprj2> --headless true` → 会话创建成功；`session close --destroy` 干净回收
- 桥接按 Windows 用户隔离：CLI 必须与编辑器同用户运行
- PowerShell 无法直接捕获本程序 stdout，需 `Start-Process -RedirectStandardOutput`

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
