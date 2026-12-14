// Live link between Planimetro and pfviewer (open pfviewer with ?live, Planimetro with ?live).
// Same-origin tabs talk over a BroadcastChannel — no server. Messages (see Planimetro's live.js for the other end):
//   Planimetro → pfviewer   {t:'upd', f:{key,geometry,properties}}  a feature changed (sent on every drag frame)
//                           {t:'del', key}                            deleted in Planimetro
//                           {t:'revert', key}                         back to what pfviewer already has
//                           {t:'sel', keys:[…], feats:[{key,geometry,properties}…]}  current selection (geometry included so unedited
//                                                                     buildings that don't exist at the viewer's date can still be shown)
//                           {t:'ping'} / {t:'hello'}
//   pfviewer → Planimetro   {t:'pick', key, id}                       a building was clicked
//                           {t:'hello'}                               asks Planimetro to re-send everything
// Edited features hide their baked copy (by blanking its row in the lifespan table) and are drawn as simple extrusions instead:
// solid when alive at the viewer's date, otherwise a wireframe + faint fill ghost. Selected-only features are outlined (yellow).

export function init(env){
  const {THREE,scene,camera,renderer,CONFIG,project,sampleTerrainY,buildingYearUniform,floorH,parseDateFrac,NO_BORN,NO_DIED}=env;
  const offX=CONFIG.scene?.buildingOffsetX??0, offZ=CONFIG.scene?.buildingOffsetZ??0;
  const ch=new BroadcastChannel('pf-planimetro-live');
  const edits=new Map(), selRecs=new Map(), objs=new Map();   // key → rec / key → {group,solid,fill,edges,alive,sel}
  let selKeys=new Set(), lastPing=0, hideDirty=false, ghosts=false;
  const saved=new Map();   // row index → [born, died] before we hid it

  // ── HUD ──
  const hud=document.createElement('div');
  hud.style.cssText='position:fixed;left:10px;bottom:10px;z-index:40;font:12px Georgia,serif;color:#E8D8B0;background:rgba(9,8,10,.8);border:1px solid #6a4a20;border-radius:6px;padding:4px 10px;display:flex;gap:10px;align-items:center';
  hud.innerHTML='<span id="lv-st">🔗 Planimetro: waiting…</span><span id="lv-last" style="cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 8px" title="bring the photo back: re-shows the last photo you opened (also after a reload)">🖼 photo</span><label style="cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 8px">📷 image…<input id="lv-file" type="file" accept="image/*" style="display:none"></label><span id="lv-em" style="cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 8px" title="outlines drawn over the photo: all buildings / only the selected one / none">outlines: all</span><span id="lv-ev" style="cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 8px" title="draw the vertical edges too (full box) or just the footprint and eave lines">box</span><input id="lv-ea" type="range" min="0.25" max="1" step="0.05" value="0.8" style="width:70px;accent-color:#C8A05A" title="outline opacity"><label style="cursor:pointer" title="also show unselected edited buildings that do not exist at this date, as wireframes"><input id="lv-gh" type="checkbox"> ghosts</label>';
  document.body.appendChild(hud);
  const st=hud.querySelector('#lv-st');
  const EM=['all','selected','off']; let em=0, vert=true, ea=0.8;
  try{ const q=JSON.parse(localStorage.getItem('pfviewer.liveEdges')||'{}'); if(EM.includes(q.m)) em=EM.indexOf(q.m); if(q.v===false) vert=false; if(q.a>0) ea=q.a; }catch(e){}
  const saveEdges=()=>{ try{ localStorage.setItem('pfviewer.liveEdges',JSON.stringify({m:EM[em],v:vert,a:ea})); }catch(e){} };
  const syncEdgeUI=()=>{ hud.querySelector('#lv-em').textContent='outlines: '+EM[em]; hud.querySelector('#lv-ev').textContent=vert?'box':'footprint'; hud.querySelector('#lv-ea').value=ea; };
  hud.querySelector('#lv-em').onclick=()=>{ em=(em+1)%3; syncEdgeUI(); saveEdges(); };
  hud.querySelector('#lv-ev').onclick=()=>{ vert=!vert; syncEdgeUI(); saveEdges(); };
  hud.querySelector('#lv-ea').oninput=e=>{ ea=+e.target.value; saveEdges(); };
  syncEdgeUI();
  hud.querySelector('#lv-gh').addEventListener('change',e=>{ ghosts=e.target.checked; for(const [k,o] of objs){ o.alive=null; style(o,edits.has(k)); } });
  const setStatus=()=>{ const on=performance.now()-lastPing<6000; st.textContent=(on?'🔗 Planimetro connected':'🔗 Planimetro: waiting…')+` · ${edits.size} edited · ${selKeys.size} selected`; st.style.opacity=on?1:.6; };
  setInterval(setStatus,1000);

  // ── geometry ──
  const ringsOf=g=>!g?[]:g.type==='Polygon'?[g.coordinates[0]]:g.type==='MultiPolygon'?g.coordinates.map(p=>p[0]):[];
  const MATC=m=>CONFIG.materials?.[m]?.color??0xB0A090;
  function build(rec){
    const p=rec.properties||{}, H=+p.height_m||Math.max(1,(+p.floors||2))*floorH(p), pos=[], idx=[];
    const fillPos=[];
    for(const ring of ringsOf(rec.geometry)){
      let pts=ring.map(c=>{ const [sx,sy]=project(c[0],c[1]); return [sx+offX,-sy+offZ]; });
      if(pts.length>1&&pts[0][0]===pts[pts.length-1][0]&&pts[0][1]===pts[pts.length-1][1]) pts.pop();
      if(pts.length<3) continue;
      let lo=1e9,hi=-1e9; for(const [x,z] of pts){ const y=sampleTerrainY(x,z); if(y<lo) lo=y; if(y>hi) hi=y; }
      const y0=lo-0.3, y1=hi+H;
      const v2=pts.map(q=>new THREE.Vector2(q[0],q[1]));
      const tri=THREE.ShapeUtils.triangulateShape(v2,[]);
      for(const t of tri){ for(const k of t){ fillPos.push(pts[k][0],y1,pts[k][1]); } }
      for(let i=0;i<pts.length;i++){ const a=pts[i], b=pts[(i+1)%pts.length];
        fillPos.push(a[0],y0,a[1], b[0],y0,b[1], b[0],y1,b[1],  a[0],y0,a[1], b[0],y1,b[1], a[0],y1,a[1]); }
    }
    return fillPos;
  }
  const edgeMatBase=new THREE.LineBasicMaterial({color:0x66E0FF}), edgeMatSel=new THREE.LineBasicMaterial({color:0xFFE040});
  function makeObj(key,rec){
    const fp=build(rec); if(!fp.length) return null;
    const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.Float32BufferAttribute(fp,3)); geo.computeVertexNormals();
    const group=new THREE.Group(); group.name='live:'+key;
    const solid=new THREE.Mesh(geo,new THREE.MeshLambertMaterial({color:MATC(rec.properties?.material),side:THREE.DoubleSide,emissive:0x221810}));
    const fill=new THREE.Mesh(geo,new THREE.MeshBasicMaterial({color:0x66E0FF,transparent:true,opacity:0.15,depthWrite:false,side:THREE.DoubleSide}));
    const edges=new THREE.LineSegments(new THREE.EdgesGeometry(geo,20),edgeMatBase);
    solid.castShadow=true; solid.receiveShadow=true; fill.renderOrder=5; edges.renderOrder=6;
    group.add(solid,fill,edges); scene.add(group);
    return {group,solid,fill,edges,geo,alive:null,sel:null,rec};
  }
  function dropObj(key){ const o=objs.get(key); if(!o) return; scene.remove(o.group); o.geo.dispose(); o.edges.geometry.dispose(); o.solid.material.dispose(); o.fill.material.dispose(); objs.delete(key); }
  function aliveAt(p,y){ const b=parseDateFrac(p?.born,NO_BORN), d=parseDateFrac(p?.died,NO_DIED); return b>NO_BORN&&y>=b&&y<d; }
  function style(o,edited){
    const y=buildingYearUniform.value, alive=aliveAt(o.rec.properties,y), sel=selKeys.has(o.key);
    if(o.alive===alive&&o.sel===sel) return; o.alive=alive; o.sel=sel;
    // edited + alive: solid. edited + not alive: ghost. selected only + alive: just the yellow outline (baked building is still there)
    // not alive at this date: it simply isn't there (born/died edits in Planimetro make it appear/vanish) — unless it is selected in
    // Planimetro, or the HUD's "ghosts" box is ticked, when it shows as a wireframe ghost
    const ghost=!alive&&(sel||ghosts);
    o.solid.visible=edited&&alive; o.fill.visible=ghost; o.edges.visible=ghost||sel;
    o.edges.material=sel?edgeMatSel:edgeMatBase;
  }
  function refresh(key){
    const edited=edits.has(key), rec=edited?edits.get(key):selRecs.get(key), want=rec&&(edited||selKeys.has(key));
    const o=objs.get(key);
    if(!want){ if(o) dropObj(key); return; }
    if(!o||o.rec!==rec){ if(o) dropObj(key); const n=makeObj(key,rec); if(!n) return; n.key=key; objs.set(key,n); }
    style(objs.get(key),edited);
  }
  setInterval(()=>{ const y=buildingYearUniform.value; if(y===setInterval._y) return; setInterval._y=y; for(const [k,o] of objs){ o.alive=null; style(o,edits.has(k)); } },200);

  // ── wireframe over the photo ──
  // The photo overlay is an HTML layer above the WebGL canvas, so a 100% opaque photo hides the 3D wireframes. While it is open the
  // edges of every live/selected building are redrawn on a 2D canvas above it (dark halo + colour, so any photo shows them).
  const cv=document.createElement('canvas'); cv.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:26;pointer-events:none;display:none';
  document.body.appendChild(cv); const g2=cv.getContext('2d'), V=new THREE.Vector3(), A=new THREE.Vector3(), B=new THREE.Vector3(), NEAR=0.1;
  function overlayEdges(){
    const ov=document.getElementById('pc-ov'), open=ov&&ov.style.display==='flex'&&ov.style.visibility!=='hidden'&&objs.size>0;
    if(!open){ if(cv.style.display!=='none'){ cv.style.display='none'; } return; }
    const dpr=devicePixelRatio||1, W=innerWidth, H=innerHeight;
    if(cv.width!==Math.round(W*dpr)||cv.height!==Math.round(H*dpr)){ cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr); }
    cv.style.display='block'; g2.setTransform(dpr,0,0,dpr,0,0); g2.clearRect(0,0,W,H); g2.lineJoin='round'; g2.lineCap='round';
    camera.updateMatrixWorld(); const mv=camera.matrixWorldInverse.copy(camera.matrixWorld).invert(), pm=camera.projectionMatrix;
    // each building in its own colour (stable per key) so neighbours can be told apart; the selected one is yellow and heavier
    const hue=k=>{ let h=0; for(let i=0;i<k.length;i++) h=(h*31+k.charCodeAt(i))>>>0; return h%360; };
    if(EM[em]==='off'){ cv.style.display='none'; return; }
    const many=objs.size>12; g2.globalAlpha=ea;
    const trace=(o)=>{ const pa=o.edges.geometry.attributes.position; if(!pa) return;
      for(let i=0;i<pa.count;i+=2){
        A.fromBufferAttribute(pa,i).applyMatrix4(mv); B.fromBufferAttribute(pa,i+1).applyMatrix4(mv);
        if(!vert){ const ax=pa.getX(i),ay=pa.getY(i),az=pa.getZ(i),bx=pa.getX(i+1),by=pa.getY(i+1),bz=pa.getZ(i+1); if(Math.abs(by-ay)>Math.hypot(bx-ax,bz-az)) continue; }
        if(A.z>-NEAR&&B.z>-NEAR) continue;
        if(A.z>-NEAR) A.lerp(B,(-NEAR-A.z)/(B.z-A.z)); else if(B.z>-NEAR) B.lerp(A,(-NEAR-B.z)/(A.z-B.z));
        V.copy(A).applyMatrix4(pm); g2.moveTo((V.x+1)/2*W,(1-V.y)/2*H);
        V.copy(B).applyMatrix4(pm); g2.lineTo((V.x+1)/2*W,(1-V.y)/2*H);
      } };
    const list=[...objs.entries()].filter(([k,o])=>EM[em]==='all'||o.sel).sort((a,b)=>(a[1].sel?1:0)-(b[1].sel?1:0));   // selected drawn last, on top
    for(const [k,o] of list){
      const sel=!!o.sel, col=sel?'#FFE040':`hsl(${hue(k)},95%,62%)`;
      g2.beginPath(); trace(o); g2.lineWidth=(sel?6:many?3.2:4.5); g2.strokeStyle='rgba(0,0,0,.7)'; g2.stroke();
      g2.beginPath(); trace(o); g2.lineWidth=(sel?3:many?1.4:2); g2.strokeStyle=col; g2.stroke();
    }
    g2.globalAlpha=1;
  }
  (function loop(){ try{ overlayEdges(); }catch(e){ console.warn('[live] overlay edges',e); } requestAnimationFrame(loop); })();

  // ── hiding the baked copy ──
  function hide(key){ env.hiddenUids.add(key); const rows=env.rowsOf(key)||[]; for(const i of rows){ if(!saved.has(i)){ saved.set(i,[...env.getRow(i)]); env.setRowLife(i,NO_DIED-1,NO_DIED); hideDirty=true; } } }
  function unhide(key){ env.hiddenUids.delete(key); for(const i of env.rowsOf(key)||[]){ const s=saved.get(i); if(s){ env.setRowLife(i,s[0],s[1]); saved.delete(i); hideDirty=true; } } }
  (function flush(){ if(hideDirty){ hideDirty=false; env.refreshTable(); } requestAnimationFrame(flush); })();
  setInterval(()=>{ for(const k of env.hiddenUids) hide(k); },1500);   // rows that were not built yet when the edit arrived

  // traced buildings wait here (and in localStorage) until Planimetro confirms it has them — nothing is lost if its tab is closed/old
  const PEND_KEY='pfviewer.liveTraces', pend=new Map(); let lastResend=0;
  try{ for(const r of JSON.parse(localStorage.getItem(PEND_KEY)||'[]')) pend.set(r.key,r); }catch(e){}
  const savePend=()=>{ try{ localStorage.setItem(PEND_KEY,JSON.stringify([...pend.values()])); }catch(e){} };
  const resendPend=()=>{ for(const r of pend.values()) ch.postMessage({t:'add',f:r}); lastResend=performance.now(); };

  // ── messages ──
  const R=rec=>({key:String(rec.key),geometry:rec.geometry,properties:rec.properties||{}});
  ch.onmessage=ev=>{
    const m=ev.data||{}; lastPing=performance.now();
    if(m.t==='added'){ pend.delete(m.key); savePend(); }
    else if(m.t==='ping'||m.t==='hello'){ if(pend.size&&performance.now()-lastResend>4000) resendPend(); }
    if(m.t==='upd'){ const r=R(m.f), k=r.key; edits.set(k,r); selRecs.delete(k); hide(k); refresh(k); }
    else if(m.t==='del'){ edits.delete(m.key); hide(m.key); refresh(m.key); }
    else if(m.t==='revert'){ edits.delete(m.key); unhide(m.key); refresh(m.key); }
    else if(m.t==='sel'){
      const old=selKeys; selKeys=new Set(m.keys||[]); selRecs.clear();
      for(const f of m.feats||[]) selRecs.set(String(f.key),R(f));
      for(const k of new Set([...old,...selKeys])) { const o=objs.get(k); if(o) o.sel=null; refresh(k); }
    }
    setStatus();
  };
  ch.postMessage({t:'hello',who:'pf'});
  for(const r of pend.values()){ edits.set(r.key,r); refresh(r.key); }   // traces from an earlier session
  if(pend.size) resendPend();

  // ── clicking a building selects it in Planimetro ──
  const rc=new THREE.Raycaster(); let down=null;
  const dom=renderer.domElement;
  dom.addEventListener('pointerdown',e=>{ down=[e.clientX,e.clientY]; },true);
  dom.addEventListener('click',e=>{
    if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5) return;
    const r=dom.getBoundingClientRect(); rc.setFromCamera(new THREE.Vector2(((e.clientX-r.left)/r.width)*2-1,-((e.clientY-r.top)/r.height)*2+1),camera);
    const meshes=[]; for(const o of objs.values()) if(o.solid.visible||o.fill.visible) meshes.push(o.fill.visible?o.fill:o.solid);
    const hit=rc.intersectObjects(meshes,false)[0];
    let key=null;
    if(hit){ key=hit.object.parent.name.slice(5); }
    else { const info=env.firstVisibleHitInfo(); const p=info?.feat?.properties; if(p) key=String(p.pf_uid??p.uid??p.id??''); }
    if(key){ ch.postMessage({t:'pick',key}); }
  });

  // ── any image, any time: drop a file / URL on the window, paste, or use the 📷 button ──
  // the last photo is kept in IndexedDB so 🖼 photo can bring it back (after Esc / ✕ / a reload)
  const idb=()=>new Promise((res,rej)=>{ const r=indexedDB.open('pfviewer.live',1); r.onupgradeneeded=()=>r.result.createObjectStore('kv'); r.onsuccess=()=>res(r.result); r.onerror=()=>rej(r.error); });
  const kvSet=async(k,v)=>{ try{ const d=await idb(); d.transaction('kv','readwrite').objectStore('kv').put(v,k); }catch(e){} };
  const kvGet=async k=>{ try{ const d=await idb(); return await new Promise(r=>{ const q=d.transaction('kv').objectStore('kv').get(k); q.onsuccess=()=>r(q.result); q.onerror=()=>r(null); }); }catch(e){ return null; } };
  let lastImg=null;   // {src,title}
  const show=(src,title)=>{ lastImg={src,title}; env.pcOpenImage(src,title); const o=document.getElementById('pc-ov'); if(o) o.style.visibility=''; };
  const openFile=f=>{ if(f&&f.type.startsWith('image/')){ show(URL.createObjectURL(f),f.name); kvSet('last',{blob:f,name:f.name}); return true; } return false; };
  hud.querySelector('#lv-last').addEventListener('click',async()=>{
    const o=document.getElementById('pc-ov'), im=o&&o.querySelector('img');
    if(o&&o.style.display==='flex'&&im&&im.naturalWidth>0){ o.style.visibility=''; o.style.opacity=Math.max(+o.style.opacity||0,0.5); const sl=document.getElementById('pc-op'); if(sl) sl.value=o.style.opacity; env.showToast?.('photo is showing — opacity raised to at least 50%'); return; }
    if(lastImg){ show(lastImg.src,lastImg.title); return; }
    const r=await kvGet('last'); if(r?.blob){ show(URL.createObjectURL(r.blob),r.name); } else env.showToast?.('no photo yet — drop an image on the window');
  });
  const openUrl=u=>{ u=(u||'').trim(); if(/^https?:\/\/\S+$/.test(u)||/^data:image\//.test(u)){ show(u,u.split('/').pop().slice(0,40)); return true; } return false; };
  window.addEventListener('dragover',e=>{ if([...(e.dataTransfer?.types||[])].some(t=>t==='Files'||t==='text/uri-list')) e.preventDefault(); });
  window.addEventListener('drop',e=>{ const dt=e.dataTransfer; if(!dt) return; if(openFile(dt.files?.[0])||openUrl(dt.getData('text/uri-list').split('\n')[0])||openUrl(dt.getData('text/plain'))) e.preventDefault(); });
  window.addEventListener('paste',e=>{ if(/input|textarea/i.test(e.target.tagName)) return; const dt=e.clipboardData; if(!dt) return;
    for(const it of dt.items||[]) if(it.kind==='file'&&openFile(it.getAsFile())) return; openUrl(dt.getData('text')); });
  hud.querySelector('#lv-file').addEventListener('change',e=>{ openFile(e.target.files[0]); e.target.value=''; });
  import('./photo_pins.js?'+Date.now()).then(m=>m.initPins(env,{
    hud, addFeature:rec=>{ edits.set(rec.key,rec); selRecs.delete(rec.key); refresh(rec.key); pend.set(rec.key,rec); savePend(); ch.postMessage({t:'add',f:rec}); },
    liveMeshes:()=>[...objs.values()].filter(o=>o.solid.visible||o.fill.visible).map(o=>o.solid.visible?o.solid:o.fill) })).catch(e=>console.error('[live] photo pins',e));
  console.log('[live] pfviewer ↔ Planimetro link ready (BroadcastChannel pf-planimetro-live). Drop/paste an image to overlay it.');
}
