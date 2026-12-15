# CLI 探测工具（PC 侧运行）

这些脚本通过 SSH 在 Windows PC 的嘉立创EDA专业版客户端上运行（会话账户须与编辑器同用户）。

| 文件 | 用途 |
|---|---|
| `p6_pages.js` | 原理图页列表 |
| `p6_open.js` | 打开首个图页并等待就绪 |
| `p6_netlist.js` | 网表长度 |
| `p6_bom.js` | BOM 文件对象信息 |
| `p6_png.js` | 原理图截图（需先开图页） |
| `p6_drc.js` | 原理图 DRC |
| `p9_dump.js` | **导出 BOM CSV + 网表**（UTF-16 感知解码），端到端数据源 |

调用方式：`lceda-pro invoke --session <sid> --code-file <file> --timeout <ms>`，PowerShell 下必须用 `Start-Process -RedirectStandardOutput` 捕获 stdout。
