const r = await eda.pcb_PrimitiveString.delete('09e9048011120b9a');
await eda.pcb_Document.save();
return { deleted: String(r) };
