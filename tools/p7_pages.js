try { const p = await eda.dmt_Schematic.getAllSchematicPagesInfo(); return { pages: (p||[]).length, names: (p||[]).slice(0,3).map(x=>x.name) }; } catch (e) { return { err: String(e) }; }
