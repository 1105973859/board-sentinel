const b = await eda.sch_ManufactureData.getBomFile("probe_bom","csv");
return { type: typeof b, name: b && b.name, size: b && b.size };
