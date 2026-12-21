const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
const tab = await eda.dmt_EditorControl.openDocument(pcbs[0].uuid);
const ready = await eda.dmt_EditorControl.waitForDocumentReady(tab, 20000);
const strs = await eda.pcb_PrimitiveString.getAll();
const target = (strs || []).find(s => (s.text || '').includes('TESTSILK'));
if (!target) return { ready, note: 'no TESTSILK found', count: (strs||[]).length };
const r = await eda.pcb_PrimitiveString.delete(target.primitiveId);
await eda.pcb_Document.save();
return { ready, deletedId: target.primitiveId, result: String(r) };
