# 教程：用嘉立创EDA CLI 给 AI 装上"硬件之眼"

> 板前哨团队出品 · 适合想用 AI 做 PCB 工程自动化的开发者
> 本文基于嘉立创EDA专业版 4.1.128 实测，所有代码在本仓库可直接运行。

## 为什么是 CLI？

嘉立创EDA专业版 4.1.70+ 内置了命令行客户端（`lceda-pro`），同一个 exe 既能开图形界面，也能把**正在运行的编辑器当作可编程后端**：打开工程、执行 JavaScript 调用全部扩展 API、导出 BOM/网表/DRC/截图，全部返回统一 JSON。这意味着 AI Agent 不需要"看图猜"，直接读工程源数据。

## 五分钟上手

```powershell
# 1. 安装最新版专业版客户端（CLI 内置）
# 2. 验证桥接
lceda-pro doctor          # connected:false 是正常的（没开编辑器）

# 3. 打开一个工程（headless 无窗口）
lceda-pro open --path "C:\path\to\my.eprj2" --headless true
# → 返回 sessionId

# 4. 跑一段 JS 读数据
lceda-pro invoke --session <sid> --code "return await eda.dmt_Schematic.getAllSchematicPagesInfo()"
```

## 三个必知的坑（我们踩过）

1. **PowerShell 抓不到 stdout**：官方已知问题。用 `Start-Process -Wait -RedirectStandardOutput 文件` 或换 Git Bash。
2. **BOM CSV 是 UTF-16LE**：直接按 UTF-8 解码会得到满屏 `\x00`。先读字节，认 `FF FE` 头再选解码器。
3. **画布类接口要先开图页**：`getPngFile`/网表/DRC 调用前必须 `openDocument` + `waitForDocumentReady`，否则挂死或报 `doctype(-1) not support`。Source 类接口不需要。

## 数据从哪些 API 拿（实测清单）

| 数据 | 调用 | 说明 |
|---|---|---|
| 工程/板/图页结构 | `dmt_Project` / `dmt_Board` / `dmt_Schematic` | `getAllBoardsInfo` 返回完整层级 |
| BOM | `sch_ManufactureData.getBomFile(name, "csv")` | 返回 File，支持过滤规则 |
| 网表 | `sch_Netlist.getNetlist()` | JSON 字符串 |
| PCB DRC | `pcb_Drc.check(true, false, true)` | 返回嵌套违规明细（顶层长度是类别数不是错误数！） |
| 焊盘/丝印几何 | `pcb_PrimitivePad.getAll()` 等 | 坐标单位 mil；丝印层=3/4，板框=11 |
| 截图 | `sch_ManufactureData.getPngFile()` | 需先开图页 |

## 用板前哨直接跑

本仓库 `src/extract/dump.js` 把上面全部打包成一次调用：

```bash
lceda-pro invoke --session <sid> --code-file src/extract/dump.js --timeout 180000 > dump.json
python -m agent.main --from-dump dump.json --dump-dir out/ --out report.html
```

浏览器打开 `report.html`：评分、阻断/警告分级、每条问题的定位和 AI 修复建议，一目了然。

## 下一步

- 想看完整审查规则怎么写的：`src/agent/rules/`，每条规则带正反例测试
- 想接自己的模型：`src/agent/llm.py`，OpenAI 兼容接口，支持 ModelScope/DeepSeek/Ollama
- 欢迎提 Issue：误报漏报最有价值（附脱敏 dump.json）

---
*本文同步发布于嘉立创EDA社区。转载请注明出处。*
