const toText = async (f) => {
  const bytes = new Uint8Array(await f.arrayBuffer());
  if (bytes[0] === 0xFF && bytes[1] === 0xFE) return new TextDecoder("utf-16le").decode(bytes.subarray(2));
  if (bytes[0] === 0xEF && bytes[1] === 0xBB && bytes[2] === 0xBF) return new TextDecoder("utf-8").decode(bytes.subarray(3));
  return new TextDecoder("utf-8").decode(bytes);
};
const r = {};
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  r.pageName = pages && pages[0] && pages[0].name;
  if (pages && pages.length) {
    const tab = await eda.dmt_EditorControl.openDocument(pages[0].uuid);
    r.ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
  }
} catch (e) { r.preErr = String(e); }
try { r.netlist = await eda.sch_Netlist.getNetlist(); } catch (e) { r.netlistErr = String(e); }
try {
  const bom = await eda.sch_ManufactureData.getBomFile("probe_bom", "csv");
  r.bomCsv = bom ? await toText(bom) : "";
} catch (e) { r.bomErr = String(e); }
return r;
