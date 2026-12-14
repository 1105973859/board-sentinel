const r = {};
try {
  const pcbs = await eda.dmt_Pcb.getAllPcbsInfo();
  r.pcbs = pcbs.map(p => ({ uuid: p.uuid, name: p.name }));
} catch (e) { r.pcbListErr = String(e); }
try {
  if (r.pcbs && r.pcbs.length) {
    r.tab = await eda.dmt_EditorControl.openDocument(r.pcbs[0].uuid);
    r.ready = await eda.dmt_EditorControl.waitForDocumentReady(r.tab, 25000);
  }
} catch (e) { r.pcbOpenErr = String(e); }
try {
  if (r.ready) {
    const viol = await eda.pcb_Drc.check(true, false, true);
    r.drc = Array.isArray(viol) ? { count: viol.length, sample: viol.slice(0, 3).map(v => (typeof v === "string" ? v.slice(0, 120) : JSON.stringify(v).slice(0, 120))) } : { value: viol };
  }
} catch (e) { r.drcErr = String(e); }
try {
  const boards = await eda.dmt_Board.getAllBoardsInfo();
  r.boards = boards;
} catch (e) { r.boardsErr = String(e); }
return r;
