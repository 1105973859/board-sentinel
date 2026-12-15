try { const c = await eda.dmt_Pcb.getAllPcbsInfo(); return { pcbs: (c||[]).length }; } catch (e) { return { err: String(e) }; }
