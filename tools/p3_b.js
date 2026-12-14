const r = {};
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  const tab = await eda.dmt_EditorControl.openDocument(pages[0].uuid);
  await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
} catch (e) { r.preErr = String(e); }
try {
  const nets = await eda.sch_Netlist.getNetlist();
  r.netlist = { type: typeof nets, len: String(nets || "").length, head: String(nets || "").slice(0, 150) };
} catch (e) { r.netlistErr = String(e); }
try {
  const bom = await eda.sch_ManufactureData.getBomFile("probe_bom", "csv");
  r.bom = { type: typeof bom, name: bom && bom.name, size: bom && bom.size };
} catch (e) { r.bomErr = String(e); }
try {
  const png = await eda.sch_ManufactureData.getPngFile("probe_png", { width: 1000 });
  r.png = { type: typeof png, name: png && png.name, size: png && png.size };
} catch (e) { r.pngErr = String(e); }
return r;
