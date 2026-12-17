const r = await eda.lib_Device.batchSearchDevices({ queries: [{ wd: "0402 resistor", limit: 2 }] });
const flat = JSON.stringify(r);
return { len: flat.length, head: flat.slice(0, 1200) };
