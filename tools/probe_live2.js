const out = { steps: [], errors: {} };
const log = (k, v) => out.steps.push({ [k]: v });

let pages = [];
try {
  pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  log("schPages", pages.map(p => ({ uuid: p.uuid, name: p.name, schematic: p.schematicName })));
} catch (e) { out.errors.pages = String(e); }

let schTab;
try {
  if (pages.length) {
    schTab = await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    const ready = await eda.dmt_EditorControl.waitForDocumentReady(schTab, 30000);
    log("schOpen", { tabId: schTab, ready });
  }
} catch (e) { out.errors.schOpen = String(e); }

try {
  const nets = await eda.sch_Netlist.getNetlist();
  log("netlist", { type: typeof nets, len: String(nets || "").length, head: String(nets || "").slice(0, 200) });
} catch (e) { out.errors.netlist = String(e); }

try {
  const bom = await eda.sch_ManufactureData.getBomFile("probe_bom", "csv");
  log("bom", { type: typeof bom, name: bom && bom.name, size: bom && bom.size });
} catch (e) { out.errors.bom = String(e); }

try {
  const png = await eda.sch_ManufactureData.getPngFile("probe_png", { width: 1200 });
  log("png", { type: typeof png, name: png && png.name, size: png && png.size });
} catch (e) { out.errors.png = String(e); }

try {
  const drc = await eda.sch_Drc.check();
  log("schDrc", drc);
} catch (e) { out.errors.schDrc = String(e); }

let pcbs = [];
try {
  pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  log("pcbList", pcbs.map(p => ({ uuid: p.uuid, name: p.name })));
} catch (e) { out.errors.pcbList = String(e); }

try {
  if (pcbs.length) {
    const pcbTab = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
    const ready = await eda.dmt_EditorControl.waitForDocumentReady(pcbTab, 30000);
    log("pcbOpen", { tabId: pcbTab, ready });
    const viol = await eda.pcb_Drc.check(true, false, true);
    log("pcbDrc", { type: typeof viol, count: Array.isArray(viol) ? viol.length : viol });
    const comps = await eda.pcb_Component.getAllComponents();
    log("pcbComps", { count: Array.isArray(comps) ? comps.length : typeof comps });
    const boards = await eda.dmt_Board.getAllBoardsInfo();
    log("boards", boards);
  }
} catch (e) { out.errors.pcbStage = String(e); }

return out;
