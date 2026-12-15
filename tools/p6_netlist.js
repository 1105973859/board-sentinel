const n = await eda.sch_Netlist.getNetlist();
return { type: typeof n, len: String(n||"").length };
