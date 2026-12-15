try { return { drc: await eda.sch_Drc.check() }; } catch (e) { return { err: String(e) }; }
