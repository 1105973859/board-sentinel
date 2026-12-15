const r = {};
let tab = null;
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  r.pages = (pages || []).map(p => ({ uuid: p.uuid, name: p.name }));
} catch (e) { r.pagesErr = String(e); }

try {
  if (r.pages && r.pages.length) {
    tab = await eda.dmt_EditorControl.openDocument(r.pages[0].uuid);
    r.tabId = tab;
    r.ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
  }
} catch (e) { r.openErr = String(e); }

try {
  const nets = await eda.sch_Netlist.getNetlist();
  r.netlist = { type: typeof nets, len: String(nets || "").length };
} catch (e) { r.netlistErr = String(e); }

try {
  const bom = await eda.sch_ManufactureData.getBomFile("probe_bom", "csv");
  r.bom = { type: typeof bom, name: bom && bom.name, size: bom && bom.size };
  if (bom) {
    const txt = await new Promise((res) => {
      const fr = new FileReader();
      fr.onload = () => res(String(fr.result || ""));
      fr.readAsText(bom);
    });
    r.bomText = txt.slice(0, 3000);
    r.bomTextLen = txt.length;
  }
} catch (e) { r.bomErr = String(e); }

try {
  const png = await eda.sch_ManufactureData.getPngFile("probe_png", { width: 1000 });
  r.png = { type: typeof png, name: png && png.name, size: png && png.size };
} catch (e) { r.pngErr = String(e); }

try {
  r.schDrc = await eda.sch_Drc.check();
} catch (e) { r.schDrcErr = String(e); }

return r;
