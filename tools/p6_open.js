const p = await eda.dmt_Schematic.getAllSchematicPagesInfo();
const tab = await eda.dmt_EditorControl.openDocument(p[0].uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 15000);
return { tab, ready };
