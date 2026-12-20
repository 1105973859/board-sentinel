const s = await eda.pcb_PrimitiveString.create(3, 87, -504, 'TESTSILK', 'default', 40, 6, 3, 0, false, 0, false, false);
return { id: s.getState_PrimitiveId(), type: s.getState_PrimitiveType() };
