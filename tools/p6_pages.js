const p = await eda.dmt_Schematic.getAllSchematicPagesInfo();
return { n: (p||[]).length, names: (p||[]).map(x=>x.name) };
