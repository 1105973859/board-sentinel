/*
 * 板前哨 · 工程数据抽取脚本（在嘉立创EDA专业版编辑器内执行）
 *
 * 用法（PC 侧）:
 *   lceda-pro invoke --session <sid> --code-file dump.js --timeout 180000
 * 返回: 统一 JSON（ok/value），value 结构见 README。
 *
 * 设计原则: 只读；每段独立 try/catch；单段失败不影响其它段。
 */
const out = { meta: {}, project: {}, schematics: [], pcbs: [], boards: [], warnings: [] };
const dec = (bytes) => {
  if (bytes[0] === 0xFF && bytes[1] === 0xFE) return new TextDecoder("utf-16le").decode(bytes.subarray(2));
  if (bytes[0] === 0xEF && bytes[1] === 0xBB && bytes[2] === 0xBF) return new TextDecoder("utf-8").decode(bytes.subarray(3));
  return new TextDecoder("utf-8").decode(bytes);
};
const fileToText = async (f) => dec(new Uint8Array(await f.arrayBuffer()));
const guard = async (name, fn, fallback) => {
  try { return await fn(); } catch (e) { out.warnings.push(name + ": " + String(e)); return fallback; }
};

out.meta.ts = new Date().toISOString();
out.meta.version = await guard("version", () => eda.sys_Environment.getEditorCurrentVersion(), null);
out.meta.halfOffline = await guard("mode", () => eda.sys_Environment.isHalfOfflineMode(), null);

out.project = await guard("project", async () => {
  const p = await eda.dmt_Project.getCurrentProjectInfo();
  return { name: p && p.name, uuid: p && p.uuid, friendlyName: p && p.friendlyName };
}, {});

// 原理图 + 图页
out.schematics = await guard("schematics", async () => {
  const schematics = (await eda.dmt_Schematic.getAllSchematicsInfo()) || [];
  const pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
  return schematics.map(s => ({
    uuid: s.uuid, name: s.name,
    pages: pages.filter(p => p.parentSchematicUuid === s.uuid || p.schematicUuid === s.uuid || p.schematicName === s.name)
                .map(p => ({ uuid: p.uuid, name: p.name })),
  }));
}, []);

// 打开首个原理图页（netlist / BOM / PNG / sch DRC 的前置条件）
let schReady = false;
await guard("openSchematicPage", async () => {
  const pages = (await eda.dmt_Schematic.getAllSchematicPagesInfo()) || [];
  if (!pages.length) return;
  const tab = await eda.dmt_EditorControl.openDocument(pages[0].uuid);
  schReady = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
}, null);

if (schReady) {
  out.netlist = await guard("netlist", () => eda.sch_Netlist.getNetlist(), null);
  out.bomCsv = await guard("bom", async () => {
    const bom = await eda.sch_ManufactureData.getBomFile("dump_bom", "csv");
    return bom ? await fileToText(bom) : null;
  }, null);
  out.schDrc = await guard("schDrc", () => eda.sch_Drc.check(), null);
} else {
  out.warnings.push("schematic page not ready; netlist/bom/drc skipped");
}

// PCB 列表 + 首个 PCB 的 DRC
out.pcbs = await guard("pcbs", async () => {
  const pcbs = (await eda.dmt_Pcb.getAllPcbsInfo()) || [];
  return pcbs.map(p => ({ uuid: p.uuid, name: p.name }));
}, []);

if (out.pcbs.length) {
  out.pcbDrc = await guard("pcbDrc", async () => {
    const tab = await eda.dmt_EditorControl.openDocument(out.pcbs[0].uuid);
    const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 25000);
    if (!ready) return null;
    return await eda.pcb_Drc.check(true, false, true);
  }, null);
}

// 几何段：焊盘 / 丝印（线+文本）/ 板框多段线（原样导出，归一化在 ingest 侧做）
const CAP = 800;
const grab = async (path, method) => {
  const arr = await guard(path + "." + method, () => eda[path][method](), null);
  return Array.isArray(arr) ? arr.slice(0, CAP) : arr;
};
out.geometry = {};
out.geometry.pads = await grab("pcb_PrimitivePad", "getAll");
out.geometry.lines = await grab("pcb_PrimitiveLine", "getAll");
out.geometry.strings = await grab("pcb_PrimitiveString", "getAll");
out.geometry.polylines = await grab("pcb_PrimitivePolyline", "getAll");
out.geometry.vias = await grab("pcb_PrimitiveVia", "getAll");

out.boards = await guard("boards", () => eda.dmt_Board.getAllBoardsInfo(), []);

return out;
