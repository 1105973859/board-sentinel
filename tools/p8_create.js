const r = {};
const ts = Date.now();
try {
  r.uuid = await eda.dmt_Project.createProject("BoardSentinel测试工程", "BoardSentinel-Test-" + ts, undefined, undefined, "AI设计审查自动化测试工程", undefined, "eprj3");
  r.ready = await eda.dmt_Project.waitForReady();
} catch (e) { r.createErr = String(e); }
try {
  if (r.uuid) {
    r.sch = await eda.dmt_Schematic.createSchematic();
    await eda.dmt_Project.waitForReady();
    r.pcb = await eda.dmt_Pcb.createPcb();
    await eda.dmt_Project.waitForReady();
  }
} catch (e) { r.docErr = String(e); }
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  r.pages = (pages || []).map(p => ({ uuid: p.uuid, name: p.name }));
} catch (e) { r.pagesErr = String(e); }
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  r.pcbs = (pcbs || []).map(p => ({ uuid: p.uuid, name: p.name }));
} catch (e) { r.pcbsErr = String(e); }
try {
  const cur = await eda.dmt_Project.getCurrentProjectInfo();
  r.current = { name: cur && cur.name, uuid: cur && cur.uuid };
} catch (e) { r.curErr = String(e); }
return r;
