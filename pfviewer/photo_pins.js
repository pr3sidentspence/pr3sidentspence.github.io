// Camera solve + trace-on-photo (loaded by live.js).
// 1. Open a photo (CROPPED to the print itself — the overlay maps the whole image to the camera's frustum).
// 2. 📌 pin: click a feature in the photo, then the same feature in the 3D view (orbit/fly freely in between; the photo hides). Repeat.
// 3. Solve: fits camera position, height, heading, pitch and field of view to the pairs (roll fixed at 0); the per-pin error is listed.
//    Apply camera: moves the 3D camera there, so the overlay should line up.
// 4. ✏ trace: click a building's base corners in the photo; each click is cast onto the terrain through the solved camera.
//    Enter / double-click finishes: the footprint becomes a live building and is sent to Planimetro as a new feature.
export function initPins(env,api){
  const {THREE,camera,renderer,sampleTerrainY,project,unproject,CONFIG}=env;
  const offX=CONFIG.scene?.buildingOffsetX??0, offZ=CONFIG.scene?.buildingOffsetZ??0;
  const D2R=Math.PI/180;
  const ov=()=>document.getElementById('pc-ov'), img=()=>ov()?.querySelector('img');
  const S={mode:'off',pins:[],pending:null,cam:null,poly:[],res:null};   // pins: {nu,nv,p:[x,y,z]|null}; cam: solved model

  // ── UI ──
  const panel=document.createElement('div');
  panel.style.cssText='position:fixed;right:10px;top:56px;width:270px;z-index:41;font:12px Georgia,serif;color:#E8D8B0;background:rgba(9,8,10,.88);border:1px solid #6a4a20;border-radius:6px;padding:8px 10px;display:none';
  const btn='style="cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 7px;margin:2px 2px 0 0;background:#2a1e0e;color:#E8D8B0;font:inherit"';
  panel.innerHTML=`<div style="display:flex;justify-content:space-between"><b>📌 photo camera</b><span id="pp-x" style="cursor:pointer">✕</span></div>
    <canvas id="pp-th" width="250" height="160" style="width:250px;background:#111;margin:4px 0"></canvas>
    <div id="pp-msg" style="min-height:2.6em;color:#F0C060"></div><div id="pp-list" style="max-height:150px;overflow:auto;font-size:11px"></div>
    <div><button id="pp-add" ${btn}>📌 pin</button><button id="pp-solve" ${btn}>solve</button><button id="pp-apply" ${btn}>apply camera</button>
    <button id="pp-trace" ${btn}>✏ trace</button><button id="pp-clear" ${btn}>clear</button></div><div id="pp-cam" style="font-size:11px;margin-top:4px;opacity:.85"></div>`;
  document.body.appendChild(panel);
  const $=id=>panel.querySelector('#'+id);
  const open=document.createElement('span'); open.textContent='📌 pins'; open.style.cssText='cursor:pointer;border:1px solid #6a4a20;border-radius:4px;padding:1px 8px';
  api.hud.appendChild(open);
  const cap=document.createElement('div'); cap.style.cssText='position:fixed;left:0;right:0;top:0;bottom:56px;z-index:27;cursor:crosshair;display:none'; document.body.appendChild(cap);
  const cv=document.createElement('canvas'); cv.style.cssText='position:fixed;inset:0;width:100%;height:100%;z-index:28;pointer-events:none;display:none'; document.body.appendChild(cv); const g=cv.getContext('2d');
  const msg=t=>{ $('pp-msg').textContent=t; };
  const hasPhoto=()=>{ const o=ov(), im=img(); return o&&o.style.display==='flex'&&im&&im.naturalWidth>0; };
  const rectOf=()=>img().getBoundingClientRect();

  // ── world picking ──
  const rc=new THREE.Raycaster();
  function groundHit(o,d,max=6000){
    const h=(t)=>o.y+d.y*t-sampleTerrainY(o.x+d.x*t,o.z+d.z*t); if(h(0)<0) return null;
    let a=0,b=null; for(let t=2;t<=max;t+=2){ if(h(t)<0){ b=t; break; } a=t; } if(b==null) return null;
    for(let i=0;i<24;i++){ const m=(a+b)/2; if(h(m)<0) b=m; else a=m; }
    return {d:b,p:new THREE.Vector3(o.x+d.x*b,o.y+d.y*b,o.z+d.z*b)};
  }
  function pickWorld(cx,cy){
    const r=renderer.domElement.getBoundingClientRect();
    rc.setFromCamera(new THREE.Vector2(((cx-r.left)/r.width)*2-1,-((cy-r.top)/r.height)*2+1),camera);
    const meshes=env.getMeshes().concat(api.liveMeshes()); const hit=rc.intersectObjects(meshes,false)[0];
    let best=hit?{d:hit.distance,p:hit.point.clone()}:null; const gh=groundHit(rc.ray.origin,rc.ray.direction);
    if(gh&&(!best||gh.d<best.d)) best=gh; return best?[best.p.x,best.p.y,best.p.z]:null;
  }

  // ── camera model: x,y,z (world), az, el (rad), fn = focal length / image height ──
  function basis(az,el){ const ce=Math.cos(el); return {f:[Math.sin(az)*ce,Math.sin(el),-Math.cos(az)*ce], r:[Math.cos(az),0,Math.sin(az)],
    u:[-Math.sin(az)*Math.sin(el),Math.cos(el),Math.cos(az)*Math.sin(el)]}; }
  function projectPt(c,P,aspect){   // → normalised image coords (nu,nv), or null if behind the camera
    const B=basis(c.az,c.el), d=[P[0]-c.x,P[1]-c.y,P[2]-c.z], zc=d[0]*B.f[0]+d[1]*B.f[1]+d[2]*B.f[2]; if(zc<=0.01) return null;
    const xc=d[0]*B.r[0]+d[1]*B.r[1]+d[2]*B.r[2], yc=d[0]*B.u[0]+d[1]*B.u[1]+d[2]*B.u[2];
    return [0.5+c.fn*xc/zc/aspect, 0.5-c.fn*yc/zc];
  }
  function rayDir(c,nu,nv,aspect){ const B=basis(c.az,c.el), a=(nu-0.5)*aspect/c.fn, b=(0.5-nv)/c.fn;
    const d=[B.f[0]+B.r[0]*a+B.u[0]*b, B.f[1]+B.r[1]*a+B.u[1]*b, B.f[2]+B.r[2]*a+B.u[2]*b], n=Math.hypot(...d); return new THREE.Vector3(d[0]/n,d[1]/n,d[2]/n); }
  const fromTheta=t=>({x:t[0],y:t[1],z:t[2],az:t[3],el:t[4],fn:Math.exp(t[5])});
  function residuals(t,pins,aspect){
    const c=fromTheta(t), out=[];
    for(const p of pins){ const q=projectPt(c,p.p,aspect); if(!q){ out.push(5000,5000); continue; } out.push((q[0]-p.nu)*1000,(q[1]-p.nv)*1000); }
    return out;
  }
  function lm(t0,pins,aspect){
    let t=t0.slice(), r=residuals(t,pins,aspect), cost=r.reduce((s,v)=>s+v*v,0), lam=1e-2; const sc=[0.05,0.05,0.05,1e-4,1e-4,1e-4], n=t.length;
    for(let it=0;it<60;it++){
      const J=[]; for(let j=0;j<n;j++){ const t2=t.slice(); t2[j]+=sc[j]; const r2=residuals(t2,pins,aspect); J.push(r2.map((v,i)=>(v-r[i])/sc[j])); }   // J[j][i]
      const A=Array.from({length:n},(_,a)=>Array.from({length:n},(_,b)=>J[a].reduce((s,v,i)=>s+v*J[b][i],0))), gv=J.map(row=>row.reduce((s,v,i)=>s+v*r[i],0));
      let improved=false;
      for(let k=0;k<8;k++){
        const M=A.map((row,i)=>row.map((v,j)=>v+(i===j?lam*(A[i][i]+1e-9):0))), dx=solve(M,gv.map(v=>-v)); if(!dx) { lam*=10; continue; }
        const t2=t.map((v,i)=>v+dx[i]); t2[4]=Math.max(-1.2,Math.min(1.2,t2[4])); t2[5]=Math.max(Math.log(0.3),Math.min(Math.log(8),t2[5]));
        const r2=residuals(t2,pins,aspect), c2=r2.reduce((s,v)=>s+v*v,0);
        if(c2<cost){ t=t2; r=r2; const dc=cost-c2; cost=c2; lam=Math.max(lam/3,1e-7); improved=true; if(dc<1e-9) return {t,cost}; break; } lam*=4;
      }
      if(!improved) break;
    }
    return {t,cost};
  }
  function solve(M,b){ const n=b.length, A=M.map((r,i)=>[...r,b[i]]);
    for(let i=0;i<n;i++){ let p=i; for(let r=i+1;r<n;r++) if(Math.abs(A[r][i])>Math.abs(A[p][i])) p=r; if(Math.abs(A[p][i])<1e-14) return null; [A[i],A[p]]=[A[p],A[i]];
      for(let r=i+1;r<n;r++){ const f=A[r][i]/A[i][i]; for(let c=i;c<=n;c++) A[r][c]-=f*A[i][c]; } }
    const x=new Array(n); for(let i=n-1;i>=0;i--){ let s=A[i][n]; for(let c=i+1;c<n;c++) s-=A[i][c]*x[c]; x[i]=s/A[i][i]; } return x; }
  function solveAll(){
    const pins=S.pins.filter(p=>p.p); if(pins.length<4){ msg('need at least 4 complete pins (6+ is better, and not all on one flat line)'); return; }
    const im=img(), aspect=im.naturalWidth/im.naturalHeight, ctr=[0,1,2].map(k=>pins.reduce((s,p)=>s+p.p[k],0)/pins.length);
    const gy=sampleTerrainY(ctr[0],ctr[2]), starts=[]; const cp=camera.position;
    for(const fv of [25,50,80]){ const fn=0.5/Math.tan(fv*D2R/2); starts.push([cp.x,cp.y,cp.z,0,0,Math.log(fn)]); }
    for(let k=0;k<12;k++){ const az=k*30*D2R; for(const D of [60,150,400]) for(const H of [12,35]) for(const fv of [30,60]){
      starts.push([ctr[0]-Math.sin(az)*D,gy+H,ctr[2]+Math.cos(az)*D,az,-0.05,Math.log(0.5/Math.tan(fv*D2R/2))]); } }
    // a start at the current camera should aim at the pins
    { const dx=ctr[0]-cp.x, dz=ctr[2]-cp.z, az=Math.atan2(dx,-dz); for(const s of starts.slice(0,3)){ s[3]=az; s[4]=Math.atan2(ctr[1]-cp.y,Math.hypot(dx,dz)); } }
    let best=null, results=[];
    for(const s of starts){ const r=lm(s,pins,aspect); results.push(r); if(!best||r.cost<best.cost) best=r; }
    const c=fromTheta(best.t); c.az=((c.az%(2*Math.PI))+2*Math.PI)%(2*Math.PI); S.cam=c; S.aspect=aspect;
    const rms=Math.sqrt(best.cost/(2*pins.length));
    const rival=results.find(r=>r!==best&&r.cost<best.cost*1.5+1&&Math.hypot(r.t[0]-best.t[0],r.t[2]-best.t[2])>25);
    S.res=pins.map(p=>{ const q=projectPt(c,p.p,aspect); p.err=q?Math.hypot((q[0]-p.nu)*aspect,(q[1]-p.nv))*1000:null; p.proj=q; return p.err; });
    S.rms=rms; showCam(); list();
    msg(`solved: RMS error ${rms.toFixed(1)} px (per 1000 px of height)`+(rival?' — warning: a different camera position fits almost as well; add pins at other depths/heights':'')+(pins.length<6?' — few pins: add more to firm it up':''));
  }
  function winFov(){ const im=img(), r=rectOf(), fi=2*Math.atan(0.5/S.cam.fn); return 2*Math.atan(Math.tan(fi/2)*innerHeight/r.height)/D2R; }
  function showCam(){ const c=S.cam; if(!c){ $('pp-cam').textContent=''; return; } const fi=2*Math.atan(0.5/c.fn)/D2R, fh=2*Math.atan(0.5*S.aspect/c.fn)/D2R, [lon,lat]=unproject(c.x-offX,c.z-offZ);
    $('pp-cam').innerHTML=`<b>camera</b> ${lat.toFixed(6)}, ${lon.toFixed(6)}<br>height ${(c.y-sampleTerrainY(c.x,c.z)).toFixed(1)} m above ground (${c.y.toFixed(1)})<br>heading ${(c.az/D2R).toFixed(1)}° · pitch ${(c.el/D2R).toFixed(1)}° · FoV ${fi.toFixed(1)}° vertical, ${fh.toFixed(1)}° horizontal`; }
  function list(){ $('pp-list').innerHTML=S.pins.map((p,i)=>`<div>${i+1}. ${p.p?'':'<i>(no 3D point yet)</i> '}${p.err!=null?`<span style="color:${p.err>25?'#ff7a6a':'#9fe08a'}">${p.err.toFixed(1)} px</span>`:''} <span data-i="${i}" style="cursor:pointer;color:#ff9a80">✕</span></div>`).join('');
    $('pp-list').querySelectorAll('span[data-i]').forEach(e=>e.onclick=()=>{ S.pins.splice(+e.dataset.i,1); S.res=null; S.pins.forEach(p=>{p.err=null;p.proj=null;}); list(); }); }

  // ── modes ──
  function setMode(m){
    S.mode=m; const o=ov(); if(o) o.style.visibility=(m==='world')?'hidden':'';
    cap.style.display=(m==='photo'||m==='trace')?'block':'none';
    if(m==='photo') msg('click a feature in the photo (Esc: stop)');
    else if(m==='world') msg(`pin ${S.pins.length}: now click the SAME spot in the 3D view — orbit/fly first if you need to (Esc cancels this pin)`);
    else if(m==='trace') msg('click the building\'s base corners in the photo · Enter or double-click finishes · Backspace undoes · Esc cancels');
    else msg('');
    draw();
  }
  $('pp-add').onclick=()=>{ if(!hasPhoto()){ msg('open a photo first (drop an image on the window)'); return; } panel.style.display='block'; setMode('photo'); };
  $('pp-solve').onclick=solveAll;
  $('pp-apply').onclick=()=>{ if(!S.cam){ msg('solve first'); return; } const c=S.cam, f=winFov(); env.setPose(c.x,c.y,c.z,c.az/D2R,c.el/D2R,Math.max(15,Math.min(130,f)));
    msg(`camera applied (window FoV ${f.toFixed(1)}°${f<15||f>130?' — outside the slider range, clamped':''})`); };
  $('pp-trace').onclick=()=>{ if(!S.cam){ msg('solve (and apply) the camera first'); return; } if(!hasPhoto()) return; S.poly=[]; setMode('trace'); };
  $('pp-clear').onclick=()=>{ S.pins=[]; S.pending=null; S.cam=null; S.res=null; $('pp-cam').textContent=''; list(); setMode('off'); };
  $('pp-x').onclick=()=>{ panel.style.display='none'; setMode('off'); };
  open.onclick=()=>{ panel.style.display=panel.style.display==='none'?'block':'none'; };

  cap.addEventListener('click',e=>{
    if(!hasPhoto()) return; const r=rectOf(); if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) return;
    const nu=(e.clientX-r.left)/r.width, nv=(e.clientY-r.top)/r.height;
    if(S.mode==='photo'){ S.pins.push({nu,nv,p:null}); S.res=null; setMode('world'); list(); }
    else if(S.mode==='trace'){ if(e.detail>1) return finishTrace(); S.poly.push({nu,nv}); draw(); }
  });
  cap.addEventListener('dblclick',()=>{ if(S.mode==='trace') finishTrace(); });
  const dom=renderer.domElement; let down=null;
  dom.addEventListener('pointerdown',e=>{ down=[e.clientX,e.clientY]; },true);
  dom.addEventListener('click',e=>{
    if(S.mode!=='world'||!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5) return;
    const p=pickWorld(e.clientX,e.clientY); if(!p){ msg('that click hit nothing — try again'); return; }
    S.pins[S.pins.length-1].p=p; e.stopImmediatePropagation(); setMode('photo'); list(); msg(`pin ${S.pins.length} set (${p[1].toFixed(1)} m high). Next pin, or solve.`);
  },true);
  window.addEventListener('keydown',e=>{
    if(S.mode==='off') return;
    if(e.key==='Escape'){ if(S.mode==='world'){ S.pins.pop(); list(); } setMode(S.mode==='world'?'photo':'off'); e.stopPropagation(); }
    else if(S.mode==='trace'&&e.key==='Enter') finishTrace(); else if(S.mode==='trace'&&e.key==='Backspace'){ S.poly.pop(); draw(); }
  },true);

  function finishTrace(){
    if(S.poly.length<3){ msg('need at least 3 corners'); return; }
    const pts=[]; for(const q of S.poly){ const d=rayDir(S.cam,q.nu,q.nv,S.aspect), o=new THREE.Vector3(S.cam.x,S.cam.y,S.cam.z), h=groundHit(o,d,8000);
      if(!h){ msg('a corner points at the sky or past the terrain — redo the trace'); return; } pts.push(h.p); }
    const ring=pts.map(p=>{ const [lon,lat]=unproject(p.x-offX,p.z-offZ); return [+lon.toFixed(7),+lat.toFixed(7)]; }); ring.push(ring[0]);
    const key=(crypto.randomUUID?crypto.randomUUID():'tr-'+Date.now().toString(36)), d=env.getDate(), iso=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;
    api.addFeature({key,geometry:{type:'Polygon',coordinates:[ring]},properties:{pf_uid:key,uid:key,name:'Traced from photo',floors:2,material:'wood',born:iso,footprint_source:'traced on a historic photo (pfviewer photo_pins)',source_file:img().getAttribute('src')?.slice(0,60)||'photo'}});
    S.poly=[]; setMode('off'); msg('footprint added (born '+iso+') and sent to Planimetro — set its dates/height there');
  }

  // ── drawing (over the photo) ──
  function draw(){
    const show=hasPhoto()&&panel.style.display!=='none'&&S.mode!=='world'&&(S.pins.length||S.poly.length);
    if(!show){ cv.style.display='none'; } else {
      const dpr=devicePixelRatio||1, W=innerWidth, H=innerHeight; if(cv.width!==Math.round(W*dpr)||cv.height!==Math.round(H*dpr)){ cv.width=Math.round(W*dpr); cv.height=Math.round(H*dpr); }
      cv.style.display='block'; g.setTransform(dpr,0,0,dpr,0,0); g.clearRect(0,0,W,H); const r=rectOf(), X=n=>r.left+n*r.width, Y=n=>r.top+n*r.height;
      g.font='bold 12px sans-serif'; g.lineWidth=2;
      S.pins.forEach((p,i)=>{
        if(p.proj){ g.strokeStyle='#5CFF7A'; g.beginPath(); g.moveTo(X(p.nu),Y(p.nv)); g.lineTo(X(p.proj[0]),Y(p.proj[1])); g.stroke(); g.beginPath(); g.moveTo(X(p.proj[0])-6,Y(p.proj[1])-6); g.lineTo(X(p.proj[0])+6,Y(p.proj[1])+6); g.moveTo(X(p.proj[0])+6,Y(p.proj[1])-6); g.lineTo(X(p.proj[0])-6,Y(p.proj[1])+6); g.stroke(); }
        g.strokeStyle=p.p?'#FF3C3C':'#FFA040'; g.fillStyle='rgba(0,0,0,.6)'; g.beginPath(); g.arc(X(p.nu),Y(p.nv),8,0,7); g.fill(); g.stroke(); g.fillStyle='#fff'; g.fillText(i+1,X(p.nu)+10,Y(p.nv)-8); });
      if(S.poly.length){ g.strokeStyle='#FFB020'; g.lineWidth=2.5; g.beginPath(); S.poly.forEach((q,i)=>i?g.lineTo(X(q.nu),Y(q.nv)):g.moveTo(X(q.nu),Y(q.nv))); g.stroke(); S.poly.forEach(q=>{ g.fillStyle='#FFB020'; g.beginPath(); g.arc(X(q.nu),Y(q.nv),4,0,7); g.fill(); }); }
    }
    // thumbnail (also shown while the photo is hidden for the 3D click)
    const th=$('pp-th'), t=th.getContext('2d'), im=img(); t.clearRect(0,0,th.width,th.height);
    if(im&&im.naturalWidth){ const k=Math.min(th.width/im.naturalWidth,th.height/im.naturalHeight), w=im.naturalWidth*k, h=im.naturalHeight*k; t.drawImage(im,0,0,w,h);
      S.pins.forEach((p,i)=>{ t.strokeStyle=p.p?'#FF3C3C':'#FFA040'; t.lineWidth=2; t.beginPath(); t.arc(p.nu*w,p.nv*h,6,0,7); t.stroke(); t.fillStyle='#fff'; t.font='bold 11px sans-serif'; t.fillText(i+1,p.nu*w+8,p.nv*h-6); }); }
  }
  (function loop(){ try{ draw(); }catch(e){} requestAnimationFrame(loop); })();
  console.log('[live] photo pins ready (📌 pins button, bottom-left)');
}
