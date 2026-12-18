(()=>{
const LG=sorted('mercs').filter(([,e])=>e.cat==='傳說將帥'&&(e.from||[]).some(f=>f.k==='傳說')).map(([id])=>id);
const V=(ids,P,start)=>{if(!P)return'null';const L=ids.map(legendNeeds);const done=new Set();const held={};
  if(start&&P.steps[0].n!==start)return'start';
  for(let si=0;si<P.steps.length;si++){const st=P.steps[si];if(si&&st.n===P.steps[si-1].n)return'same nat';
    const W=st.work.map(w=>w[0]);const M=st.made.map(x=>x.id);let prog=true;
    while(prog&&(W.length||M.length)){prog=false;
      for(let i=0;i<M.length;i++){const x=L.find(l=>l.id===M[i]);if(x.mats.every(m=>held[natLine(m)]===m)){x.mats.forEach(m=>delete held[natLine(m)]);done.add(x.id);M.splice(i,1);i--;prog=true;}}
      for(let i=0;i<W.length;i++){const m=W[i],e=get(m),ln=natLine(m);const nat=e.nat||(legendNeeds(ids[0]),null);
        const ok=(get(m).nat===st.n||get(m).nat==='印度');if(!ok)return'wrong nat '+m+' '+get(m).nat+' at '+st.n;
        if(held[ln]===undefined){held[ln]=m;W.splice(i,1);i--;prog=true;}}}
    if(W.length||M.length)return'stuck at step '+si+' W'+W+' M'+M;}
  if(done.size!==ids.length)return'not all';return'ok';};
let seed=11;const rnd=()=>{seed=(seed*1103515245+12345)&0x7fffffff;return seed/0x7fffffff;};
const out=[];let worse=0,better=0,bad=0;
for(let t=0;t<40;t++){const k=2+Math.floor(rnd()*(LG.length-1));const ids=LG.slice().sort(()=>rnd()-.5).slice(0,k);
  const st=rnd()<.3?NATS.filter(n=>n!=='印度')[Math.floor(rnd()*4)]:'';
  const t0=performance.now();const E=natPlanExact(ids,st,[],'');const t1=performance.now();const H=natPlan(ids,st,false,[],'');
  const ve=V(ids,E,st),vh=V(ids,H,st);if(ve!=='ok')bad++;
  if(E&&H){if(E.changes<H.changes)better++;if(E.changes>H.changes)worse++;}
  if(ve!=='ok'||vh!=='ok'||(E&&H&&E.changes!==H.changes))out.push([k,st,E&&E.changes,H&&H.changes,ve,vh,Math.round(t1-t0)]);}
out.push({better,worse,bad,LG:LG.length});return out;})()
