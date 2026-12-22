const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
const tab = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
const s = await eda.pcb_PrimitiveString.create(3, 87, -504, 'TESTSILK', 'default', 40, 6, 3, 0, false, 0, false, false);
await eda.pcb_Document.save();
return { ready, id: s.getState_PrimitiveId() };
