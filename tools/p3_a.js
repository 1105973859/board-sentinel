const r = {};
try {
  const pages = await eda.dmt_Schematic.getAllSchematicPagesInfo();
  r.pages = pages.map(p => ({ uuid: p.uuid, name: p.name }));
} catch (e) { r.pagesErr = String(e); }
try {
  if (r.pages && r.pages.length) {
    r.tab = await eda.dmt_EditorControl.openDocument(r.pages[0].uuid);
    r.ready = await eda.dmt_EditorControl.waitForDocumentReady(r.tab, 20000);
  }
} catch (e) { r.openErr = String(e); }
return r;
