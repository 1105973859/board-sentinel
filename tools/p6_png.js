const f = await eda.sch_ManufactureData.getPngFile("probe_png", { width: 1000 });
return { type: typeof f, name: f && f.name, size: f && f.size };
