const out = { env: {}, api: {}, errors: {} };
try {
  out.env.client = eda.sys_Environment.isClient();
  out.env.version = eda.sys_Environment.getEditorCurrentVersion();
  out.env.halfOffline = eda.sys_Environment.isHalfOfflineMode();
} catch (e) { out.errors.env = String(e); }

try {
  const pi = await eda.dmt_Project.getCurrentProjectInfo();
  out.api.projectInfo = { name: pi.name, uuid: pi.uuid, friendlyName: pi.friendlyName };
} catch (e) { out.errors.projectInfo = String(e); }

try {
  const boards = await eda.dmt_Board.getAllBoardsInfo();
  out.api.boards = boards.map(b => ({ uuid: b.uuid, name: b.name }));
  if (boards.length) {
    const bi = await eda.dmt_Board.getBoardInfo({ board: boards[0].uuid });
    out.api.boardInfoKeys = Object.keys(bi || {});
    out.api.boardInfo = bi;
  }
} catch (e) { out.errors.boards = String(e); }

try {
  const nets = await eda.sch_Netlist.getNetlist();
  const s = typeof nets === 'string' ? nets : JSON.stringify(nets);
  out.api.netlist = { type: typeof nets, len: s.length, head: s.slice(0, 300) };
} catch (e) { out.errors.netlist = String(e); }

try {
  const drc = await eda.sch_Drc.check();
  out.api.schDrc = drc;
} catch (e) { out.errors.schDrc = String(e); }

try {
  const bom = await eda.sch_ManufactureData.getBomFile();
  out.api.bom = { type: typeof bom, name: bom && bom.name, size: bom && bom.size };
} catch (e) { out.errors.bom = String(e); }

return out;
