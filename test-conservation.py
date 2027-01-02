"""Vérifie qu'une nouvelle version garde toutes les saisies. À lancer avant chaque mise en ligne.
Remplit l'app actuellement en ligne (origin/main), ouvre index.html avec les mêmes données, puis compare. Données fictives, aucun accès au réseau."""
import http.server,json,os,subprocess,sys,tempfile,threading,time
OLD=subprocess.run(["git","show",(sys.argv[1] if len(sys.argv)>1 else "origin/main")+":index.html"],capture_output=True,check=True).stdout
NEW=open("index.html","rb").read()
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HARNESS=r"""<!doctype html><meta charset=utf-8><body><script>
const R=[],ok=(n,c,x)=>R.push([!!c,n,c?undefined:x]),J=JSON.stringify,ls=k=>localStorage.getItem(k);
const wait=t=>new Promise(r=>setTimeout(r,t));
async function app(u){document.querySelector("iframe")?.remove();const f=document.createElement("iframe");f.style="width:412px;height:900px";f.src=u+"?"+Math.random();document.body.append(f);await new Promise(r=>f.onload=r);await wait(50);const w=f.contentWindow;w.alert=m=>R.push([false,"alerte : "+m]);return c=>w.eval(c)}
const KEYS=["mods-v1","teletravail-v1","echanges-v1","faites-v1","poids-v1"].map(k=>"prepa74-"+k);
const sorted=v=>v&&typeof v==="object"&&!Array.isArray(v)?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sorted(v[k])])):v;
const has=(a,b)=>b&&typeof b==="object"&&!Array.isArray(b)?Object.keys(b).every(k=>a&&k in a&&has(a[k],b[k])):J(a)===J(b);
(async()=>{try{
  localStorage.clear();
  let o=await app("old.html");
  // 27 semaines : télétravail, échanges, durées, validations, puis 60 poids
  o(`for(let i=0;i<W.length;i++){vw=i;if(i%3)tt[i]=SITES.filter((d,k)=>(i%15+1)>>k&1);
    const l=layout(i);if(i%2){const a=l.findIndex(x=>x&&!slotInfo(W[i],x).fixed),b=l.indexOf(null);if(a>=0&&b>=0)swapDays(a,b)}
    if(i%4===1)setMod("thu",50+i);
    layout(i).forEach((s,k)=>{if(s&&!slotInfo(W[i],s).rest&&(k+i)%3)setDone(s,k%2?1:[60+i,10.5,20])})}
    if(typeof weights!=="undefined"){for(let k=0;k<60;k++)weights[new Date(Date.UTC(2026,10,1+k)).toISOString().slice(0,10)]=70+k/10}
    commit()`);
  const before=Object.fromEntries(KEYS.map(k=>[k,ls(k)])),lay=o("J=JSON.stringify,J(W.map((w,i)=>swaps[i]?layout(i):0))");
  ok("jeu de données rempli",KEYS.slice(0,4).every(k=>Object.keys(JSON.parse(before[k])).length>3),before);
  let n=await app("new.html");
  n("commit()");
  KEYS.forEach(k=>ok("mise à jour : "+k,before[k]==null||J(sorted(JSON.parse(ls(k))))===J(sorted(JSON.parse(before[k]))),[before[k],ls(k)]));
  ok("mise à jour : jours choisis affichés",n("JSON.stringify(W.map((w,i)=>swaps[i]?layout(i):0))")===lay);
  ok("copie de secours créée",Object.keys(localStorage).some(k=>k.startsWith("prepa74-sauvegarde-")));

  // Le plan change : ordre des jours, puis séances supprimées
  n("vw=2;swaps={};done={};tt={};commit();setDone('thu',[80,12,30])");
  const d0=n("JSON.stringify(layout(2))");
  n("LAY.load.fri=['tue','mon','wed',null,'thu']");
  ok("semaine entamée : jours conservés",n("JSON.stringify(layout(2))")===d0,n("JSON.stringify(layout(2))"));
  ok("semaine libre : suit le nouveau plan",n("JSON.stringify(layout(4))")===J(["tue","mon","wed",null,"thu","sat","sun"]));
  n("swaps[2]=['sun','thu','wed','tue','mon','sat',null];commit();LAY.load.fri=[null,'thu','wed','tue',null];renderWeek();renderDone();commit()");
  ok("séance retirée du plan : choix toujours enregistré",J(JSON.parse(ls("prepa74-echanges-v1"))[2])===J(["sun","thu","wed","tue","mon","sat",null]));
  ok("séance retirée du plan : autres jours gardés",n("layout(2)[1]+layout(2)[3]")==="thutue",n("JSON.stringify(layout(2))"));
  ok("aucune séance perdue ou doublée, tous cas",n(`(()=>{const keep={tt,swaps};let bad=0;for(let m=0;m<16;m++)for(let i=0;i<W.length;i++)for(let r=0;r<7;r++){tt={[i]:SITES.filter((d,k)=>m>>k&1)};const b=baseLayout(i);const s=[...DAYS.slice(0,4),"sat","sun",null];swaps={[i]:s.slice(r).concat(s.slice(0,r))};
    if(String([...layout(i)].filter(Boolean).sort())!==String([...new Set([...b.filter(Boolean),...DAYS.filter(d=>done[i]?.[d]&&s.includes(d))])].sort())||layout(i).length!==7)bad++;b.forEach((x,k)=>{if(x&&slotInfo(W[i],x).race&&layout(i)[k]!==x)bad++})}({tt,swaps}=keep);return bad})()`)===0);

  // Donnée illisible ou absente
  const w0=ls("prepa74-faites-v1");n("weights={'2026-12-28':71.5};commit()");
  Object.keys(localStorage).filter(k=>k.startsWith("prepa74-sauvegarde-")).forEach(k=>localStorage.removeItem(k));
  n=await app("new.html");
  localStorage.setItem("prepa74-poids-v1",'{"2026-12-2');localStorage.removeItem("prepa74-faites-v1");localStorage.removeItem("prepa74-plan");
  n=await app("new.html");
  ok("donnée abîmée : reprise de la copie de secours",n("weights['2026-12-28']")===71.5&&n("JSON.stringify(done)")===w0,[n("JSON.stringify(weights)"),n("JSON.stringify(done)")]);
  ok("donnée abîmée : texte mis de côté",ls("prepa74-poids-v1-illisible")==='{"2026-12-2');

  // Synchro : faux GitHub
  n=await app("vide.html");localStorage.clear();localStorage.setItem("prepa74-github","faux");
  n=await app("new.html");
  window.gist=null;
  // Faux GitHub : gist = contenu du fichier, ver = version ; refuse une écriture faite sur une version dépassée
  window.ver=1;window.puts=0;window.mode="";window.race=null;
  const FAKE=`fetch=async(u,o={})=>{const P=parent,R=(s,j)=>({ok:s<300,status:s,json:async()=>j});
    if(P.mode==="net")throw new TypeError("x");if(P.mode==="401")return R(401);
    if(o.method==="PUT"){const b=JSON.parse(o.body);if(P.mode==="403")return R(403);if(b.branch!=="donnees")return R(500);
      if(P.race){P.gist=P.race;P.race=null;P.ver++}
      if((b.sha||0)!==(P.gist==null?0:P.ver))return R(409);P.gist=atob(b.content);P.ver++;P.puts++;return R(200,{})}
    return P.gist==null?R(404):R(200,{sha:P.ver,content:btoa(P.gist).replace(/(.{60})/g,"$1\\n")})}`;n(FAKE);
  var T=Date.now();
  // Ce téléphone a saisi le 29 hors connexion ; l'autre appareil a enregistré le 30 plus tard, et une ancienne version sans dates
  n("weights={'2026-12-28':71.5,'2026-12-29':71.2};done={1:{thu:1}};commit()");
  gist=J({app:"prepa74",plan:5,updatedAt:T+9e6,mods:{3:{thu:70}},tt:{},swaps:{},done:{0:{wed:1}},weights:{"2026-12-30":71},stamps:{"weights/2026-12-30":T+9e6}});
  await n("sync.run()");let g=JSON.parse(gist);
  ok("synchro : les deux appareils se complètent",[n("weights"),g.weights].every(w=>Object.keys(w).length===3)&&g.done[1].thu===1&&g.done[0].wed===1&&g.mods[3].thu===70,g);
  gist=J({app:"prepa74",plan:5,updatedAt:T+99e6,mods:{},tt:{},done:{}});
  await n("sync.run()");g=JSON.parse(gist);
  ok("synchro : une version ancienne n'efface rien",Object.keys(g.weights).length===3&&g.done[1].thu===1&&g.mods[3].thu===70,g);
  await wait(5);n("wDay=dn(new Date(2026,11,29));delete weights['2026-12-29'];commit()");await n("sync.run()");g=JSON.parse(gist);
  ok("synchro : une suppression voulue est respectée",!("2026-12-29" in g.weights)&&"2026-12-28" in g.weights,g.weights);
  const far=J({app:"prepa74",plan:99,updatedAt:T+1e9,mods:{x:1}});gist=far;await n("sync.run()");
  ok("synchro : données d'une version plus récente intactes",gist===far&&Object.keys(n("weights")).length===2);

  // Conflit, erreurs, premier envoi, nouveau téléphone
  const p5=(w,s)=>J({app:"prepa74",plan:5,updatedAt:T,weights:w,stamps:s||{}});
  gist=p5({"2026-12-01":75});race=p5({"2026-12-01":75,"2026-12-02":74.9});await n("sync.run()");g=JSON.parse(gist);
  ok("GitHub : écriture simultanée, tout est gardé",g.weights["2026-12-02"]===74.9&&g.weights["2026-12-01"]===75&&g.weights["2026-12-28"]===71.5,g.weights);
  const c0=puts;await n("sync.run()");ok("GitHub : pas d'envoi inutile",puts===c0,puts-c0);
  gist="abîmé";await n("sync.run()");ok("GitHub : fichier illisible jamais écrasé",gist==="abîmé"&&n("$('sy-tag').textContent")==="Erreur");
  gist=null;await n("sync.run()");ok("GitHub : premier envoi",gist&&JSON.parse(gist).weights["2026-12-28"]===71.5);
  for(const [m,x] of [["401","Erreur"],["net","Hors ligne"]]){mode=m;n("weights['2027-02-0"+m.length+"']=70;commit()");await n("sync.run()");ok("GitHub : "+m+" signalé, saisie gardée",n("$('sy-tag').textContent")===x&&JSON.parse(ls("prepa74-poids-v1"))["2027-02-0"+m.length]===70)}
  mode="403";await n("sync.connect('lecture-seule')");ok("GitHub : jeton sans droit d'écriture refusé",!n("$('sy-err').hidden")&&!n("$('sy-off').hidden"));
  mode="";await n("sync.connect('bon')");ok("GitHub : reconnexion, tout part",n("$('sy-tag').textContent")==="À jour"&&JSON.parse(gist).weights["2027-02-03"]===70);
  ok("GitHub : jeton jamais envoyé dans les données",!gist.includes("bon")&&!n("JSON.stringify(state())").includes("bon"));
  const full=n("JSON.stringify(Object.entries(flat(state())).sort())");
  n("mods={};done={};weights={};tt={};swaps={};stamps={};updatedAt=0;seen=flat(state());store()");await n("sync.run()");
  ok("GitHub : nouveau téléphone, tout revient",n("JSON.stringify(Object.entries(flat(state())).sort())")===full&&full.length>100,full);

  // Plusieurs réalisations : démarrer, saisir, revenir, reprendre
  mode="";gist=null;n("location.hash='';swaps={};tt={0:['mon','tue','thu']};mods={3:{thu:70}};vw=1;setDone('thu',[80,12,30]);commit()");
  const base=n("JSON.stringify([done,tt,mods,swaps])"),wBase=n("JSON.stringify(weights)");
  n("startRun('trail-74','2028-01-03','sat')");ok("un seul plan à la fois : démarrage refusé",n("vr")==="base"&&n("runIds().length")===1&&n("JSON.stringify([done,tt,mods,swaps])")===base);
  {const vis=()=>n("[...document.querySelectorAll('.view')].filter(x=>!x.hidden).map(x=>x.id).join()"),all0=n("JSON.stringify([done,tt,mods,swaps,weights])");
  n("show('plans');document.querySelector('[data-drop]').click()");ok("abandon : confirmation demandée, rien d'arrêté",n("$('dsheet').open")&&n("$('ds-t').textContent")==="Abandonner Trail 74 km ?"&&n("running()")==="base");
  n("$('ds-no').click()");ok("abandon : annulé, rien ne change",!n("$('dsheet').open")&&n("running()")==="base"&&!n("LOCK")&&n("JSON.stringify(runs)")==="{}");
  n("document.querySelector('[data-drop]').click();$('ds-form').requestSubmit()");ok("abandon : arrêté, saisies gardées",n("running()")===""&&n("LOCK")&&n("dropped('base')")&&n("JSON.stringify([done,tt,mods,swaps,weights])")===all0,n("JSON.stringify(runs)").slice(0,80));
  ok("abandon : plus en cours, sans badge",!/En cours|×|Abandonner/.test(n("$('plans-in').innerText")));
  n("show('week')");const e1=vis();n("show('plan')");const e2=vis();ok("abandon : Ma semaine et Suivi disent qu'aucun plan n'est en cours",e1==="v-none"&&e2==="v-none"&&n("$('run-bar').hidden"),[e1,e2]);
  ok("abandon : rien à envoyer, pas de rappel d'entraînement",n("icuWant().length+teleDays().length")===0&&n("renfoTarget()")===null);
  n("$('none-go').click()");ok("abandon : Choisir un plan",vis()==="v-plans");n("openPlan('trail-74')");ok("abandon : à revoir, badge Abandonné, démarrage possible",/Abandonné/.test(n("document.querySelector('.p-rv').innerText"))&&n("!!$('p-start')")&&!n("!!document.querySelector('[data-drop]')"));
  n("document.querySelector('.p-rv [data-run]').click()");ok("abandon : revoir le Suivi, non modifiable, reprise proposée",vis()==="v-plan"&&n("LOCK")&&!n("$('run-bar').hidden")&&!n("$('rb-re').hidden")&&n("$('rb-go').hidden")&&/abandonné/.test(n("$('rb-t').textContent")),[vis(),n("$('rb-t').textContent")]);
  n("goWeek(1)");ok("abandon : une semaine, sans rien à modifier",vis()==="v-week"&&!n("document.querySelector('.check,.day-b,.edit')"));n("goBack()");await wait(120);ok("abandon : retour au Suivi revu",vis()==="v-plan");
  n=await app("new.html");n(FAKE);ok("abandon : gardé à la réouverture, écran sans plan",vis()==="v-none"&&n("running()")==="");
  n("show('plans');openPlan('trail-74');document.querySelector('.p-rv [data-run]').click();$('rb-re').click()");ok("reprise : plan de nouveau en cours, saisies intactes",n("running()")==="base"&&!n("LOCK")&&vis()==="v-week"&&n("JSON.stringify([done,tt,mods,swaps,weights])")===all0,[vis(),n("vr")]);
  n("show('plans');dropRun()")}
  n("startRun('trail-74','2028-01-03','sat')");
  ok("nouvelle réalisation : vide et modifiable",n("JSON.stringify([done,tt,mods,swaps])")==="[{},{},{},{}]"&&!n("LOCK"));
  ok("nouvelle réalisation : dates et jour de course",n("dkey(dn(monday(26)))+W[26].raceDay+baseLayout(26)[5]")==="2028-07-03satsat",n("dkey(dn(monday(26)))+W[26].raceDay+baseLayout(26)"));
  n("vw=0;setDone('thu',[60,9,0])");
  ok("nouvelle réalisation : l'ancienne est intacte",J(["faites","teletravail","mods","echanges"].map(k=>JSON.parse(ls("prepa74-"+k+"-v1"))))===base,base);
  ok("poids communs à toutes les réalisations",n("JSON.stringify(weights)")===wBase);
  const run=n("vr");n("openRun('base','week')");
  ok("ancienne réalisation : consultée, non modifiable",n("JSON.stringify([done,tt,mods,swaps])")===base&&n("LOCK")&&!n("document.querySelector('.check,.day-b,.edit')")&&n("$('site-b').hidden"));
  ok("ancienne réalisation : plan figé",n("!!runs.base.snap&&!!runs.base.closed"));
  await n("sync.run()");g=JSON.parse(gist);
  ok("GitHub : les deux réalisations sont envoyées",J([g.done,g.tt,g.mods,g.swaps])===base&&g.data[run].done[0].thu[1]===9&&g.runs[run].start==="2028-01-03",g);
  const all=n("JSON.stringify(Object.entries(flat(state())).sort())"),tok=ls("prepa74-github");
  localStorage.clear();localStorage.setItem("prepa74-github",tok);
  n=await app("new.html");n(FAKE);
  await n("sync.run()");
  ok("nouveau téléphone : toutes les réalisations reviennent",n("JSON.stringify(Object.entries(flat(state())).sort())")===all&&n("vr")===run,[n("vr"),run]);
  n=await app("new.html");
  ok("réouverture : réalisation en cours affichée",n("vr")===run&&n("done[0].thu[1]")===9);
  n("openRun('plan:trail-74','plan')");n("weights['2027-03-01']=69;commit()");
  ok("aperçu d'un plan : rien n'est ajouté ni perdu",n("LOCK&&PREVIEW")&&JSON.parse(ls("prepa74-realisations-v1")).data[run].done[0].thu[1]===9&&J(JSON.parse(ls("prepa74-faites-v1")))===J(JSON.parse(base)[0]));
  n("resumeRun('base')");ok("reprise refusée tant qu'un plan est en cours",n("activeId()")===run);n("dropRun()");n("resumeRun('base')");
  ok("reprise de l'ancienne réalisation",n("JSON.stringify([done,tt,mods,swaps])")===base&&!n("LOCK")&&n("activeId()")==="base"&&JSON.parse(ls("prepa74-realisations-v1")).data[run].done[0].thu[1]===9);

  const an=new Date().getFullYear(),dt=(y,m,d)=>`new Date(${y},${m},${d})`;
  ok("année affichée hors année en cours",n(`[fmtR(${dt(an,2,1)},${dt(an,2,7)}),fmtR(${dt(an-1,2,1)},${dt(an-1,2,7)}),fmtR(${dt(an,11,28)},${dt(an+1,0,3)}),fmtY(${dt(an-1,11,29)})].join("|")`)===`1 mars → 7 mars|1 mars → 7 mars ${an-1}|28 déc. ${an} → 3 janv. ${an+1}|29 déc. ${an-1}`);
  // Menu Plans au doigt, avec le bouton retour
  const at=()=>n("[view,vp,vr].join()"),back=async()=>{n("goBack()");await wait(120)};
  {n("show('week');show('plans')");const card=()=>n("document.querySelector('[data-plan]').innerText.replace(/\\s+/g,' ')"),c0=card(),b0=n("!!document.querySelector('#plans-in .done-bar')");n("document.querySelector('[data-plan]').click()");const p1=at(),lk=n("LOCK");
  ok("menu Plans : en cours, dates seulement, un abandon n'est pas compté",/^Trail 74 km En cours 28 déc\. 2026 → 4 juil\.( 2027)?$/.test(c0)&&!b0,c0);
  await back();ok("menu Plans : en cours, ouvre le Suivi, retour à la liste",J([p1,at()])===J(["plan,,base","plans,,base"])&&!lk,[p1,at()]);
  n("openPlan('trail-74')");const p0=at(),tx=n("$('plans-in').innerText");ok("menu Plans : plus de « Réalisations », liste à revoir",!/Réalisation|%|séance/.test(tx)&&/Revoir/.test(tx)&&n("document.querySelectorAll('.p-rv [data-run]').length")===1,tx);
  n(`document.querySelector('[data-run="${run}"]').click()`);const p2=at(),bar1=!n("$('run-bar').hidden")&&n("LOCK")&&!n("$('v-plan').hidden");
  await back();const p3=at();await back();const p4=at();
  ok("menu Plans : revoir un plan passé, sans le modifier, et retour",J([p0,p2,p3,p4])===J(["plans,trail-74,base","plan,,"+run,"plans,trail-74,base","plans,,base"])&&bar1&&n("$('run-bar').hidden"),[p0,p2,p3,p4,bar1]);
  const five=n(`(()=>{const k=JSON.stringify(runs),q=D,v=vp;vp=null;const g=()=>{renderPlans();return document.querySelector('[data-plan]').innerText.replace(/\\s+/g,' ')};
    runs=Object.fromEntries([...Array(5)].map((_,i)=>[i?"z"+i:"base",{plan:"trail-74",start:"20"+(20+i)+"-01-06",closed:i===4?Date.parse("2024-02-01"):Date.now(),at:i}]));runs.base.start=dkey(Date.parse("2019-01-07")/DAY);D={...D};for(let i=1;i<5;i++)D["z"+i]={mods:{},tt:{},swaps:{},done:{0:{thu:1}}};
    const a=g();vp="trail-74";renderPlans();const r=[...document.querySelectorAll('.p-rv small')].map(x=>x.textContent).join(),s=$('p-start').textContent;runs=JSON.parse(k);D=q;vp=v;renderPlans();return [a,r,s].join("|")})()`);ok("menu Plans : quatre terminés comptés, un abandon non",/^Trail 74 km ?×4 › Trail · 27 semaines\|Abandonné,Terminé,Terminé,Terminé,Terminé\|Démarrer à nouveau$/.test(five),five);}
  n("show('week');show('plans');openPlan('trail-74')");ok("menu Plans : ouvert avec un plan en cours, pas de démarrage",!n("!!$('p-start')")&&/est en cours/.test(n("$('plans-in').innerText"))&&n("!!document.querySelector('[data-drop]')"));
  n("dropRun();$('p-start').click()");
  const d=v=>{n("$('ps-d').value='"+v+"';calcStart()");return n("$('ps-ok').disabled+'|'+$('ps-s').textContent+'|'+$('ps-w').textContent")};
  const ds=[d("2028-07-02"),d("2028-07-05"),d("2020-01-05"),d("")];
  ok("démarrage : dates vérifiées",/^false\|Lun. 27 décembre 2027\|$/.test(ds[0])&&ds.slice(1).every(x=>x.startsWith("true")),ds);
  await back();ok("démarrage : retour ferme sans rien démarrer",!n("$('psheet').open")&&n("vr")==="base");n("resumeRun('base')");

  // Renfo : création au doigt, brouillon, sauvegarde, envoi, autre téléphone
  n("show('renfo');$('r-new').click()");const sid=n("vs");
  n("$('r-name').value='Lundi <b>';$('r-name').dispatchEvent(new Event('input',{bubbles:true}));document.querySelector('[data-t=\"-1\"]').click()");
  const addEx=async(nom,d,p)=>{n("$('r-addx').click();$('xs-n').value='"+nom+"'");await wait(60);n(`$('x-d').scrollTop=${(d/5-1)*52};$('x-r').scrollTop=${p/5*52};$('xs-form').requestSubmit()`)};
  await addEx("Planche",45,15);await addEx("Fentes",30,10);await addEx("Chaise",40,30);
  n("moveEx(2,0)");
  n=await app("new.html");n(FAKE);n("show('renfo');$('r-new').click()");
  ok("renfo : brouillon repris après fermeture",n("vs")===sid&&n("ed.name")==="Lundi <b>"&&n("ed.ex.length")===3&&n("$('r-go').textContent").startsWith("Enregistrer"),n("JSON.stringify(ed)"));
  n("$('r-go').click()");const want=J({name:"Lundi <b>",tours:2,ex:[["Chaise",40,30],["Planche",45,15],["Fentes",30,10]]});
  ok("renfo : série enregistrée",J(JSON.parse(ls("prepa74-series-v1"))[sid])===want&&n("$('r-go').textContent")==="Lancer · 5 min",[ls("prepa74-series-v1"),n("$('r-go').textContent")]);
  gist=null;await n("sync.run()");ok("renfo : série envoyée",J(JSON.parse(gist).series[sid])===want);
  localStorage.clear();localStorage.setItem("prepa74-github",tok);n=await app("new.html");n(FAKE);await n("sync.run()");
  ok("renfo : série retrouvée sur un nouveau téléphone",n("JSON.stringify(series['"+sid+"'])")===want&&!n("!!document.querySelector('#r-in b b')"));
  n("show('renfo')");ok("renfo : nom affiché tel quel",n("document.querySelector('[data-serie="+sid+"] b').textContent")==="Lundi <b>");
  // Lien vidéo d'un exercice
  const G="gainage-quotidien",gq=()=>n("series['"+G+"']&&series['"+G+"'].ex.map(e=>e.join('~')).join('|')");
  ok("gainage : série prête, dans l'ordre",gq()==="Planche ventrale~30~15|Planche côté gauche~30~15|Planche côté droit~30~15|Planche ventrale~30~15|Planche côté gauche~30~15|Planche côté droit~30~15|Crunch~30~15~https://youtube.com/shorts/GV6BrFXHz9U|Twist~30~15~https://youtube.com/shorts/kpSTBt4VZKo|Talon~30~15~https://youtube.com/shorts/mbJLPu2v3Ic|Vélo~30~15~https://youtube.com/shorts/cFDS2S6Vqis",gq());
  n("openSerie('"+G+"')");ok("gainage : 7 min, un tour, quatre vidéos",n("$('r-go').textContent")==="Lancer · 7 min"&&n("document.querySelectorAll('.r-v').length")===4);
  const vid=async v=>{n("openEx(0);$('xs-v').value="+J(v));await wait(60);n("$('xs-form').requestSubmit()");const o=n("$('xsheet').open");n("$('xsheet').close()");return [o,n("ed.ex[0][3]")]};
  ok("vidéo : texte partagé accepté, identifiant retiré",J(await vid("Regarde https://youtube.com/shorts/abc?si=XYZ&t=5"))===J([false,"https://youtube.com/shorts/abc?t=5"]));
  ok("vidéo : lien dangereux ou faux refusé",(await vid("javascript:alert(1)"))[0]&&(await vid("pas un lien"))[0]);
  ok("vidéo : lien retiré",J(await vid(""))===J([false,null])||n("ed.ex[0].length")===3);
  n("moveEx(6,0)");ok("vidéo : suit l'exercice déplacé",n("ed.ex[0].join()")==="Crunch,30,15,https://youtube.com/shorts/GV6BrFXHz9U");
  n("$('r-go').click()");await n("sync.run()");ok("vidéo : envoyée",J(JSON.parse(gist).series[G].ex[0])===J(["Crunch",30,15,"https://youtube.com/shorts/GV6BrFXHz9U"]));
  n("openPlayer(series['"+G+"']);goStep(1)");ok("vidéo : proposée pendant l'exercice",n("document.querySelector('.pl-vid').href")==="https://youtube.com/shorts/GV6BrFXHz9U"&&n("document.querySelector('.pl-vid').target")==="_blank");
  n("document.querySelector('.pl-vid').addEventListener('click',e=>e.preventDefault());document.querySelector('.pl-vid').click()");await wait(40);ok("vidéo : met la série en pause",n("P.paused")===true);
  n("goStep(2)");ok("vidéo : rien sans lien",!n("!!document.querySelector('.pl-vid')"));n("closePlayer()");
  n("delete series['"+G+"'];commit()");await n("sync.run()");n=await app("new.html");n(FAKE);await n("sync.run()");ok("gainage : supprimée, ne revient pas",!n("'"+G+"' in series"));
  const memo={...localStorage};localStorage.clear();localStorage.setItem("prepa74-github",tok);n=await app("new.html");n(FAKE);await n("sync.run()");
  ok("gainage : supprimée aussi sur un nouveau téléphone",!n("'"+G+"' in series")&&n("!!series['"+sid+"']"));
  // Version précédente avec une série déjà créée : la nouvelle s'ajoute, l'autre ne change pas
  localStorage.setItem("prepa74-plan","7");const old_=JSON.parse(ls("prepa74-dates-v1"));delete old_["series/"+G];localStorage.setItem("prepa74-dates-v1",J(old_));localStorage.removeItem("prepa74-github");
  n=await app("new.html");ok("gainage : ajoutée à la mise à jour, série existante intacte",n("'"+G+"' in series")&&n("JSON.stringify(series['"+sid+"'])")===want&&ls("prepa74-plan")==="12");
  // Série déjà installée sans repos : mise à jour si elle n'a jamais été modifiée, sinon laissée telle quelle
  const pose=async st=>{const a=JSON.parse(ls("prepa74-series-v1")),b=JSON.parse(ls("prepa74-dates-v1"));a[G]={name:"Gainage quotidien",tours:1,ex:[["Crunch",30,0]]};b["series/"+G]=st;localStorage.setItem("prepa74-series-v1",J(a));localStorage.setItem("prepa74-dates-v1",J(b));n=await app("new.html");return JSON.parse(ls("prepa74-series-v1"))[G].ex};
  const neuf=await pose(1);ok("gainage : 15 s de repos sur la série déjà installée",neuf.length===10&&neuf.every(e=>e[2]===15)&&n("stamps['series/"+G+"']")===2&&n("JSON.stringify(series['"+sid+"'])")===want,neuf);
  ok("gainage : série modifiée par toi, intacte",J(await pose(1798379000000))===J([["Crunch",30,0]]));
  localStorage.clear();for(const q in memo)localStorage.setItem(q,memo[q]);n=await app("new.html");n(FAKE);n("show('renfo')");
  // Renfo complet : ajouté une fois, supprimé pour de bon
  for(const C of ["renfo-complet","renfo-complet-2"]){const ce=n("series['"+C+"'].ex"),jb=[...ce].slice(0,8);
  ok(C+" : 3 passages de jambes puis le gainage",ce.length===34&&[0,8,16].every(o=>J([...ce].slice(o,o+8))===J(jb))&&jb.every((e,i)=>e[1]===40&&e[2]===(i===7?45:20)&&/v=[A-Za-z0-9_-]{11}$/.test(e[3]))&&J([...ce].slice(24))===n("JSON.stringify(GAINAGE.ex)"),ce.length);
  n("show('renfo');openSerie('"+C+"')");ok(C+" : durée",/^Lancer · 3[23] min$/.test(n("$('r-go').textContent")),n("$('r-go').textContent"));
  n("openSerie(null);delete series['"+C+"'];commit()");await n("sync.run()");n=await app("new.html");n(FAKE);await n("sync.run()");
  ok(C+" : supprimé, ne revient pas",!n("'"+C+"' in series")&&n("JSON.stringify(series['"+sid+"'])")===want);
  {const b=JSON.parse(ls("prepa74-dates-v1"));delete b["series/"+C];localStorage.setItem("prepa74-dates-v1",J(b));localStorage.removeItem("prepa74-github");const sv=ls("prepa74-poids-v1")+ls("prepa74-faites-v1");
  n=await app("new.html");ok(C+" : ajouté à la mise à jour, saisies intactes",n("'"+C+"' in series")&&n("JSON.stringify(series['"+sid+"'])")===want&&ls("prepa74-poids-v1")+ls("prepa74-faites-v1")===sv&&C in JSON.parse(ls("prepa74-series-v1")));localStorage.setItem("prepa74-github",tok);n=await app("new.html");n(FAKE);n("show('renfo')")}}
  // Déroulé avec une horloge simulée
  n("var said=[];say=t=>said.push(t);var T0=Date.now();Date.now=()=>T0;setInterval=()=>0;openPlayer(series['"+sid+"'])");
  const run_=ms=>n(`for(let z=0;z<${ms};z+=100){T0+=100;tick()}`),ph=()=>n("P.q[P.k]?P.q[P.k].t+P.q[P.k].tour+P.q[P.k].x:'fin'");
  const seq=[ph()];run_(5000);seq.push(ph());run_(40000);seq.push(ph());run_(30000);seq.push(ph());run_(45000+15000+30000);seq.push(ph());
  ok("renfo : exercices et repos s'enchaînent",J(seq)===J(["prep10","work10","rest11","work11","stop10"]),seq);
  ok("renfo : voix dans l'ordre",n("said.join('|')")==="Tour 1. Prépare-toi. Chaise|Chaise, 40 secondes|3|2|1|Repos. Ensuite, Planche|3|2|1|Planche, 45 secondes|3|2|1|Repos. Ensuite, Fentes|3|2|1|Fentes, 30 secondes|3|2|1|Tour 1 terminé.",n("said.join('|')"));
  run_(300000);ok("renfo : attend le bouton entre deux tours",ph()==="stop10"&&n("$('pl-go').textContent")==="Démarrer le tour 2"&&n("$('pl-b').textContent")==="5:00",n("$('pl-b').textContent"));
  n("$('pl-go').click()");run_(5000+10000);n("pausePlayer()");run_(60000);const pz=n("P.left");n("resumePlayer()");run_(29000);const w1=ph();run_(1000);
  ok("renfo : la pause arrête le chrono",pz===30000&&w1==="work20"&&ph()==="rest21",[pz,w1,ph()]);
  n("$('pl-p').click()");ok("renfo : retour à l'exercice précédent",ph()==="work20");
  n("$('pl-f').click();$('pl-f').click()");run_(45000+15000+30000);
  ok("renfo : fin, sans bouton après le dernier tour",n("P.over")&&!n("!!$('pl-go')")&&n("said.at(-1)")==="Série terminée. Bravo !");
  ok("renfo : durée sans les arrêts",n("P.min")===5,n("P.act/1000"));
  // Validation dans le plan : semaine 3, avant puis après la course
  n("closePlayer();runs={};D={base:none()};use('base',true);cur=2;commit()");const rs=n("renfoSrc(2)");
  const st0=n("JSON.stringify(stats(2).run)");n("var RT=renfoTarget;renfoTarget=()=>({i:2,src:'"+rs+"'});addRenfo(13)");
  ok("renfo : compté sans valider la course",n("stats(2).renfo.done")===1&&n("stats(2).renfo.min")===13&&n("JSON.stringify(stats(2).run)")===st0&&!n("isDone(2,'"+rs+"')")&&n("document.querySelector('[data-src=renfo] .res').textContent")==="13'",n("JSON.stringify([stats(2),done])"));
  n("openSheet('"+rs+"')");await wait(60);n("$('sh-form').requestSubmit()");
  ok("renfo : gardé quand la séance est validée",n("!done[2]['"+rs+"'][2]&&rfMin(2)")===13&&n("stats(2).renfo.min")===13&&n("stats(2).renfo.done")===1,n("JSON.stringify(done)"));
  n("addRenfo(5)");ok("renfo : deuxième série ajoutée",n("stats(2).renfo.min")===18&&n("stats(2).renfo.done")===1);
  // La vraie détection du jour, semaine 3 décalée pour que chaque jour soit tour à tour aujourd'hui
  const jours=n("(()=>{const m=START;const r=[0,1,2,3,4,5,6].map(k=>{START=dnDate(TD-k-14);return RT().today});START=m;return [r.indexOf(true),r.filter(Boolean).length,layout(2).indexOf('"+rs+"')]})()");
  ok("renfo : jour prévu reconnu, et lui seul",jours[0]===jours[2]&&jours[1]===1,jours);
  // Fin de série : validation automatique le jour prévu seulement
  const fin=(today,cut,act=840000)=>n(`renfoTarget=()=>({i:2,src:'${rs}',today:${today},label:'x'});openPlayer(series['${sid}']);P.act=${act};P.since=null;endPlayer(${cut})`),D2=()=>n("JSON.stringify(done[2]||null)");
  n("done={};commit()");fin(true,false);
  ok("renfo : validé tout seul le jour prévu",n("rfMin(2)")===14&&!n("isDone(2,'"+rs+"')")&&JSON.parse(ls("prepa74-faites-v1")||"{}")[2]?.renfo?.[0]===14&&!!n("!!$('pl-undo')&&!$('pl-add')"),D2()+n("K.done"));
  n("$('pl-undo').click()");ok("renfo : validation annulée",D2()==="null"&&!n("$('player').open"),D2());
  n("done={2:{'"+rs+"':[60,9]}};commit()");const b4=D2();fin(true,false);ok("renfo : ajouté à la course déjà validée",n("done[2]['"+rs+"'].join()+'|'+rfMin(2)")==="60,9|14",D2());
  n("$('pl-undo').click()");ok("renfo : annulation, course gardée",D2()===b4,D2());
  fin(true,false);n("$('pl-end').click()");ok("renfo : Fermer ouvre la semaine",n("view")==="week"&&!n("$('player').open"));
  const once=D2();fin(true,false);ok("renfo : jamais compté deux fois sans accord",D2()===once&&n("!!$('pl-add')"));n("closePlayer();done={};commit()");
  for(const [l,a] of [["autre jour",[false,false]],["série arrêtée avant la fin",[true,true]],["série passée sans la faire",[true,false,5000]]]){fin(...a);ok("renfo : "+l+", bouton gardé",D2()==="null"&&n("!!$('pl-add')"));n("closePlayer()")}

  {
  // Gainage quotidien : un jour compte une fois, série terminée ou renfo validé
  n("done={};core={};commit()");const Y=n("today.getFullYear()"),CD=(y=Y)=>n("coreDays("+y+")"),TK=n("dkey(TD)");
  fin(false,false);ok("gainage : série terminée comptée",CD()===1&&n("core['"+TK+"']")===1&&JSON.parse(ls("prepa74-gainage-v1"))[TK]===1,n("JSON.stringify(core)"));
  n("closePlayer()");fin(false,false);n("closePlayer()");ok("gainage : deux séries le même jour comptent une fois",CD()===1);
  n("core={};commit()");fin(true,true);n("closePlayer()");fin(true,false,5000);n("closePlayer()");ok("gainage : série arrêtée ou passée non comptée",CD()===0,n("JSON.stringify(core)"));
  // Renfo validé à la main : compté à la date de la séance, dans l'année de cette date
  const dt=n("dkey(dn(monday(2))+layout(2).indexOf('"+rs+"'))"),yr=+dt.slice(0,4);
  n("core={};done={2:{'"+rs+"':[60,9,25]}};commit()");ok("gainage : renfo validé compté dans son année",CD(yr)===1&&CD(yr+1)===0,[dt,CD(yr)]);
  n("done={2:{'"+rs+"':[60,9]}};commit()");ok("gainage : course sans renfo non comptée",CD(yr)===0);
  n("core['"+dt+"']=1;done={2:{'"+rs+"':[60,9,25]}};commit()");ok("gainage : série et renfo le même jour comptent une fois",CD(yr)===1);
  n("core={};done={};commit()");fin(false,false);n("$('pl-add').click()");ok("gainage : série ajoutée à un autre jour comptée une fois",n("rfMin(2)")===14&&CD(Y)+(yr===Y?0:CD(yr))===1,n("JSON.stringify([core,done])"));
  n("done={};core={'2028-02-29':1,'2027-03-01':1};renderDone()");ok("gainage : section dans Suivi",/Gainage quotidien.*sur 36[56] jours en \d{4}/s.test(n("document.querySelector('.done-box.core').textContent")));
  ok("gainage : anciennes années gardées",CD(2028)===1&&CD(2027)===1);

  // Réglages : hydratation, envoi à Android, sauvegarde et synchro
  n("$('tab-set').click()");ok("Réglages : onglet du menu du bas",n("view")==="set"&&n("$('tab-set').getAttribute('aria-selected')")==="true");
  const H=()=>n("eau().h.join()");ok("eau : 4 rappels de 250 ml au départ",H()==="09:00,11:30,14:30,17:00"&&n("eau().ml")===250&&n("document.querySelectorAll('#set-eau input').length")===4);
  n("$('eau-p').click();document.querySelector('#set-eau [data-x=\"1\"]').click();$('eau-add').click();{const i=$('eau-0');i.value='08:15';i.dispatchEvent(new Event('change',{bubbles:true}))}");
  ok("eau : quantité et heures modifiées",H()==="08:15,14:30,17:00,19:00"&&n("eau().ml")===300,H()+n("eau().ml"));
  n("for(let k=0;k<20;k++)$('eau-add')?.click()");ok("eau : 12 heures au plus, sans doublon",n("new Set(eau().h).size")===12&&n("eau().h.every(h=>/^([01]\\d|2[0-3]):[0-5]\\d$/.test(h))"),H());
  n("for(let k=0;k<12;k++)document.querySelector('#set-eau [data-x]').click()");ok("eau : toutes les heures supprimées",H()===""&&n("eau().h.length")===0);
  n("$('eau-add').click();$('eau-on').click()");ok("eau : rappels coupés",n("eau().on")===false&&H()==="09:00");
  const pw=ls("prepa74-reglages-v1"),cw=ls("prepa74-gainage-v1");n("commit()");await n("sync.run()");
  ok("réglages et gainage envoyés",(()=>{const s=JSON.stringify(gist);return s.includes("2028-02-29")||(typeof gist==="string"&&atob(gist).includes("2028-02-29"))})(),String(JSON.stringify(gist)).slice(0,200));
  n=await app("new.html");n(FAKE);ok("réglages et gainage gardés à l'ouverture",ls("prepa74-reglages-v1")===pw&&ls("prepa74-gainage-v1")===cw&&n("eau().on")===false&&n("coreDays(2028)")===1);
  {const m=n("(()=>{const l=state(),r=JSON.parse(JSON.stringify(l));delete r.core;delete r.prefs;const a=merge(l,r),b=merge(r,l);return [a,b].every(x=>x.core['2028-02-29']===1&&x.prefs.eau.on===false)})()");ok("synchro avec une ancienne version : réglages et gainage gardés",m)}
  n("show('set')");n("$('set-sync').click()");ok("Connexion ouverte depuis Réglages",n("view")==="sync"&&n("$('tab-set').getAttribute('aria-selected')")==="true");
  }

  // Suivi : accordéons, liste des semaines sans graphique
  {
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");n("show('plan')");
  ok("suivi : ordre des accordéons, tous fermés",n("[...document.querySelectorAll('#v-plan .fold')].map(f=>f.id+f.open).join()")==="f-donefalse,f-weeksfalse,f-goalsfalse,f-chartfalse");
  n("[0,1,9].forEach(i=>{const s=layout(i).find(x=>x&&!slotInfo(W[i],x).rest&&!isBike(i,x));done[i]={[s]:[70+i,10.4+i]}});commit();redraw();$('f-weeks').open=true");await wait(80);
  ok("suivi : aucun graphique par semaine",n("!$('f-weeks').querySelector('figure,.w-rg')&&document.querySelectorAll('#plan-list .pw').length")===27);
  ok("suivi : bilan complet",n("$('done-sec').querySelectorAll('.done-box').length")===4);
  }

  // Garmin : faux pont Android, activités fictives le jour des séances
  {
  const rep=(etat,corps,code=200)=>{window.GR=J({etat,code,corps:typeof corps==="string"?corps:J(corps)})};window.GC=true;window.GK_="";window.GN=0;
  window.NATIF={lire:()=>"",ecrire:()=>true,rappel:()=>"1|07:00",reglerRappel(){},reglerEau(){},dire(){},ecranAllume(){},garminConnecte:()=>GC,garminCle(c){GK_=c;GC=!!c},garmin(){GN++;const w=document.querySelector("iframe").contentWindow;setTimeout(()=>w.garminRecu(GR),5)}};
  localStorage.clear();rep("ok",[]);n=await app("gar.html");n("sync.run=()=>{}");await wait(40);
  const L=n("[...layout(1)]"),runs_=n("layout(1).filter(x=>x&&!slotInfo(W[1],x).rest&&!isBike(1,x))"),bk=n("layout(1).find(x=>x&&isBike(1,x))"),jour=s=>n("dkey(dn(monday(1))+layout(1).indexOf('"+s+"'))"),[a1,a2]=runs_;
  const act=(id,s,t,sec,m,h="07:12:09")=>({activityId:id,startTimeLocal:jour(s)+" "+h,distance:m,duration:sec,activityType:{typeKey:t}});
  rep("ok",[act(101,a1,"running",3722.5,9412.3),act(102,a1,"cycling",2700,15200,"18:05:00"),act(103,a2,"trail_running",5400,14000),act(104,bk,"road_biking",3600,25040)]);
  n("gaLoad(true)");await wait(40);ok("garmin : activités lues",n("ga.acts.length")===4&&n("JSON.stringify(ga.acts.find(a=>a.id===101))")===J({id:101,t:"running",d:jour(a1),h:"7:12",min:62,km:9.4}),n("JSON.stringify([ga,gaErr])"));
  const wh=()=>n("[colGet($('w-h')),colGet($('w-m')),colGet($('w-k')),colGet($('w-d'))].join()"),op=async s=>{n("vw=1;openSheet('"+s+"')");await wait(120)},sub=()=>n("$('sh-form').requestSubmit()");
  await op(a1);ok("garmin : activité du jour choisie, temps et distance remplis",n("gaPick")===101&&wh()==="1,2,9,4",[n("gaPick"),wh()]);
  sub();ok("garmin : numéro enregistré avec la séance",n("done[1]['"+a1+"'].join()")==="62,9.4,0,101",n("JSON.stringify(done)"));
  ok("garmin : lien sur la séance",n("(renderWeek(),$('days').querySelector('.go').href)")==="https://connect.garmin.com/modern/activity/101");
  ok("garmin : km de la semaine justes",n("stats(1).run.km")===9.4);
  await op(bk);ok("garmin : vélo associé au vélo",n("gaPick")===104&&wh()==="1,0,25,0",[n("gaPick"),wh()]);n("$('sheet').close()");
  await op(a1);ok("garmin : association retrouvée",n("gaPick")===101);n("$('sh-ga').querySelector('[data-a]').click()");sub();ok("garmin : association retirée, saisie gardée",n("done[1]['"+a1+"'].join()")==="62,9.4",n("JSON.stringify(done)"));
  await op(a1);ok("garmin : séance validée à la main, rien n'est choisi d'office",n("gaPick")===0&&wh()==="1,2,9,4");n("pickAct(true);$('sh-acts').querySelector('[data-a=\"103\"]').click()");await wait(60);ok("garmin : autre activité choisie dans la liste",n("gaPick")===103&&wh()==="1,30,14,0",wh());sub();
  await op(a2);ok("garmin : activité déjà associée non proposée",n("gaPick")===0);n("pickAct(true)");ok("garmin : marquée Associée",n("$('sh-acts').querySelector('[data-a=\"103\"]').disabled")===true);
  ok("garmin : retour ferme la liste, pas la fiche",n("goBack()")&&n("$('sheet').open")&&n("$('sh-acts').hidden"));sub();
  ok("garmin : sans activité, validation à la main",Array.isArray(n("done[1]['"+a2+"']"))&&n("done[1]['"+a2+"'].length")<4);
  // La saisie de l'utilisateur n'est pas remplacée par une réponse tardive
  n("delete done[1]['"+a1+"'];commit();ga.acts=[]");await op(a1);n("document.querySelector('#sh-form .wheels').dispatchEvent(new Event('pointerdown'));colSet($('w-m'),33)");await wait(60);n("gaLoad(true)");await wait(80);
  ok("garmin : réponse tardive, saisie en cours gardée",n("gaPick")===0&&wh().split(",")[1]==="33"&&n("$('sh-ga').querySelectorAll('[data-a]').length")>0,wh());n("$('sheet').close()");
  // Renfo ajouté après coup
  n("done[1]={'"+a1+"':[62,9.4,0,101]};commit()");n("(()=>{const r=renfoTarget;renfoTarget=()=>({i:1,src:'"+a1+"',today:false});addRenfo(12);renfoTarget=r})()");ok("garmin : renfo ajouté, association gardée",n("done[1]['"+a1+"'].join()+'|'+rfMin(1)")==="62,9.4,0,101|12");
  const dd=ls("prepa74-faites-v1");
  for(const [l,e,c,x,m] of [["clé refusée","cle","",401,/refusée/],["hors ligne","reseau","",0,/injoignable/],["trop de demandes","http","",429,/Trop/],["erreur","http","",500,/500/],["format inconnu","ok","{\"x\":1}",200,/non reconnue/],["champs inconnus","ok",[{a:1}],200,/non reconnue/],["texte illisible","ok","<html>",200,/non reconnue/]]){
    rep(e,c,x);n("gaLoad(true)");await wait(30);ok("garmin : "+l+", signalé, rien de perdu",m.test(n("$('ga-err').textContent"))&&n("ga.acts.length")===4&&ls("prepa74-faites-v1")===dd,n("gaErr+ga.acts.length"))}
  rep("ok","",204);n("ga.acts=[];gaLoad(true)");await wait(30);ok("garmin : aucune activité",n("ga.acts.length+gaErr")==="0");
  const g0=GN;n("gaLoad()");ok("garmin : pas de demande répétée",GN===g0);
  n("show('garmin');$('ga-stop').click();$('ga-k').value=' secret ';$('ga-form').requestSubmit()");await wait(30);
  ok("garmin : clé transmise à Android, jamais gardée dans la page",GK_==="secret"&&!J({...localStorage}).includes("secret")&&!n("JSON.stringify(state())").includes("secret")&&n("$('ga-k').value")==="");
  n("$('ga-stop').click()");ok("garmin : déconnexion, associations gardées",GC===false&&ls("prepa74-faites-v1")===dd&&n("$('ga-form').hidden")===false);
  ok("garmin : activités absentes des saisies envoyées",!n("JSON.stringify(state())").includes("startTime")&&!n("JSON.stringify(state())").includes("running"));
  const st_=dd;n=await app("new.html");n("sync.run=()=>{}");ok("garmin : lien gardé sans l'application",ls("prepa74-faites-v1")===st_&&n("(vw=1,renderWeek(),!!document.querySelector('#days .go'))"));
  n("show('set')");ok("garmin : application à installer proposée ailleurs",/1\.10/.test(n("$('set-gtag').textContent")));
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");
  }

  // Forme : faux Garmin, FC au repos et VO2 max. MODE : resume (résumés avec FC), jour (résumés sans FC), sinon une erreur
  {
  let MODE="resume",vus=[],slow=0;window.GC=true;
  const day=k=>new Date(k*864e5).toISOString().slice(0,10),num=x=>Date.parse(x)/864e5,rr=(etat,corps,code=200)=>J({etat,code,corps:corps===""?"":J(corps)});
  window.NATIF={...window.NATIF,garminConnecte:()=>GC,garminCle(c){GC=!!c},garmin(){},garminLire(id,ch){if(ch.startsWith("/activity-service")){const w=document.querySelector("iframe").contentWindow;setTimeout(()=>w.garminLu(id,J({etat:"http",code:404,corps:""})),1);return}vus.push(ch);const w=document.querySelector("iframe").contentWindow,TD_=w.eval("TD");let r;
    const m=ch.match(/\d{4}-\d\d-\d\d/g),a=num(m[0]),b=num(m[1]||m[0]),l=[];for(let k=a;k<=b;k++)if(k<=TD_)l.push(k);
    const hr=k=>50+(TD_-k)%4;
    if(ch.includes("maxmet"))r=rr("ok",l.filter(k=>k%9===0).map(k=>({userId:7,generic:{calendarDate:day(k),vo2MaxPreciseValue:50.6,vo2MaxValue:51},cycling:{calendarDate:day(k),vo2MaxValue:44},heatAltitudeAcclimation:{calendarDate:day(k),heatAcclimationPercentage:20}})));
    else if(ch.includes("dailysummaries"))r=MODE==="refus"?rr("http","",400):rr("ok",l.map(k=>({calendarDate:day(k),totalSteps:9000,...(MODE==="resume"?{restingHeartRate:hr(k)}:{})})));
    else r=rr("ok",{calendarDate:day(a),maxHeartRate:150,restingHeartRate:hr(a),lastSevenDaysAvgRestingHeartRate:99});
    if(["cle","reseau","http"].includes(MODE))r=rr(MODE,"",MODE==="http"?429:0);
    setTimeout(()=>w.garminLu(id,r),slow)}};
  const go=async()=>{n("sync.run=()=>{}");n("show('weight')");n("foLoad(true)");for(let i=0;i<200&&n("foBusy");i++)await wait(10)},txt=k=>n("$('fo-in').querySelector('[data-k="+k+"]')?.innerText.replace(/\\s+/g,' ')")||"";
  localStorage.clear();n=await app("gar.html");n("weights[dkey(TD)]=70.1;weights[dkey(TD-40)]=71.6;commit()");const pw=ls("prepa74-poids-v1");await go();
  ok("forme : trois mesures, dans l'ordre",n("[...$('fo-in').querySelectorAll('[data-k]')].map(x=>x.dataset.k+x.querySelectorAll('.w-line').length).join()")==="kg1,ta0,hr1,vo1",n("$('fo-in').innerHTML").slice(0,300));
  n("delete weights[dkey(TD-40)];renderWeight()");ok("forme : une pesée récente n'est pas écrasée par l'historique de FC",n("(()=>{const s=$('fo-in').querySelector('[data-k=kg] .w-plot svg');return s.getAttribute('aria-label').includes(fmtY(dnDate(TD-6)))})()"));n("weights[dkey(TD-40)]=71.6;renderWeight()");
  ok("forme : FC au repos, moyenne de la période",txt("hr").includes(n("(()=>{const l=Object.keys(fo.hr).filter(d=>Date.parse(d)/DAY>TD-wRange).map(d=>fo.hr[d]);return Math.round(l.reduce((a,b)=>a+b,0)/l.length)})()")+"bpm")&&n("fo.hr[dkey(TD)]")===50&&n("fo.hr[dkey(TD-1)]")===51,txt("hr"));
  ok("forme : VO2 max de la course, pas du vélo",/51/.test(txt("vo"))&&n("Object.values(fo.vo).every(v=>v===51)"),n("JSON.stringify(fo.vo)"));
  ok("forme : un an lu, jamais le futur",n("fo.from.hr<=TD-365&&fo.from.vo<=TD-365&&Object.keys(fo.hr).every(d=>Date.parse(d)/DAY<=TD)&&Object.keys(fo.hr).length>=365"),n("JSON.stringify([fo.from,Object.keys(fo.hr).length])"));
  vus=[];await go();ok("forme : ensuite, seuls les derniers jours sont relus",vus.length===2,vus);
  vus=[];n("foLoad()");ok("forme : pas de demande répétée",vus.length===0);
  {const att=async()=>{for(let i=0;i<200&&n("foBusy");i++)await wait(10)},D0="dkey(TD)",sauve=n("JSON.stringify([fo,ga.acts])");
    n("fo.hr["+D0+"]=50;fo.at=Date.now()-6e5");vus=[];n("foLoad()");await att();ok("forme : FC du jour connue, pas de relecture avant 30 min",vus.length===0,vus.join());
    n("delete fo.hr["+D0+"]");n("foLoad()");await att();ok("forme : FC du jour absente, relue après 5 min",vus.length>0);
    n("fo.hr["+D0+"]=50;fo.at=Date.now();ga.acts=[{id:991,t:'running',d:"+D0+",h:'7:00',min:60,km:10},...ga.acts]");vus=[];n("foLoad()");await att();await wait(30);
    ok("forme : nouvelle activité, seule la VO2 max est relue",vus.length>0&&vus.every(x=>x.includes("maxmet")),vus.join());
    vus=[];n("foLoad()");await att();ok("forme : une seule fois par activité",vus.length===0,vus.join());
    for(const [k,re] of [["hr",/dailysummaries|dailyHeartRate/],["vo",/maxmet/]]){vus=[];n("show('weight');$('fo-in').querySelector('[data-re="+k+"]').click()");await att();await wait(30);ok("forme : bouton actualiser "+k,vus.length>0&&vus.every(x=>re.test(x)),vus.join())}
    n("delete fo.hr["+D0+"];fo.hr[dkey(TD-1)]=49;renderWeight()");ok("forme : sans FC du jour, moyenne des autres jours",txt("hr").includes(n("(()=>{const l=Object.keys(fo.hr).filter(d=>Date.parse(d)/DAY>TD-wRange).map(d=>fo.hr[d]);return Math.round(l.reduce((a,b)=>a+b,0)/l.length)})()")+"bpm"),txt("hr"));
    n("[fo,ga.acts]="+sauve+";foSave();gaSave()")}
  ok("forme : mesures Garmin hors des saisies envoyées",!/"hr"|"vo"|restingHeart/.test(n("JSON.stringify(state())")),"");
  n("$('w-rg').querySelector('[data-r=\"30\"]').click()");ok("forme : la période change les graphiques",n("[...$('fo-in').querySelectorAll('.w-plot svg')].every(s=>s.pts.every(q=>(q.at??q.n)>=TD-30))"));
  n("$('fo-in').querySelector('[data-l=hr]').click()");ok("forme : toucher la courbe ouvre la liste de la période",n("$('lsheet').open&&$('lv').children.length===Object.keys(fo.hr).filter(d=>Date.parse(d)/DAY>TD-wRange&&Date.parse(d)/DAY<=TD).length&&$('lv').firstElementChild.querySelector('time').dateTime===dkey(TD)")&&/50\s*bpm/.test(n("$('lv').innerText")),n("$('lv').innerText").slice(0,200));n("$('lsheet').close()");
  for(const [m,re] of [["cle",/x/],["reseau",/x/],["http",/x/]]){MODE=m;const a=n("Object.keys(fo.hr).length");await go();ok("forme : "+m+", mesures et poids gardés",n("Object.keys(fo.hr).length")===a&&ls("prepa74-poids-v1")===pw&&!n("foBusy"))}
  n("ga.ko=false;foClear()");MODE="reseau";await go();ok("forme : hors ligne sans mesure, signalé",/injoignable/.test(txt("hr"))&&/70,1/.test(txt("kg")),txt("hr"));
  for(const m of ["jour","refus"]){MODE=m;n("foClear()");await go();ok("forme : FC lue jour par jour ("+m+")",n("fo.day&&fo.hr[dkey(TD-1)]===51&&Object.keys(fo.hr).length>=28"),n("JSON.stringify([fo.day,foErr,Object.keys(fo.hr).length])"))}
  MODE="resume";slow=60;n("foClear();foLoad(true)");await wait(20);n("show('garmin');$('ga-stop').click()");slow=0;await wait(200);ok("forme : déconnexion pendant la lecture, rien ne revient",n("Object.keys(fo.hr).length+Object.keys(fo.vo).length")===0&&!n("foBusy"));
  n("show('weight')");ok("forme : sans Garmin, le poids et la connexion",n("$('fo-in').querySelectorAll('[data-k]').length")===2&&/Connecter Garmin/.test(n("$('fo-in').innerText"))&&ls("prepa74-poids-v1")===pw);
  n("$('fo-in').querySelector('[data-go]').click()");ok("forme : ouvre la connexion Garmin",n("view")==="garmin");
  n("show('weight');$('fo-in').querySelector('[data-in=kg]').click()");ok("forme : saisie du poids",n("$('wsheet').open"));n("$('ws-form').requestSubmit()");ok("forme : poids gardé",ls("prepa74-poids-v1")===pw);
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");
  }

  // Suivi : semaine en cours, prochain objectif et repère du profil, avant, pendant et après le plan
  {
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{};show('plan')");
  ok("suivi : accordéon Progression du plan",n("$('f-done').querySelector('summary').textContent")==="Progression du plan");
  ok("suivi : accordéon Progression par semaine",n("$('f-weeks').querySelector('summary').textContent")==="Progression par semaine");
  {const av=n("JSON.stringify(done)");
  const R=n(`(()=>{const sv=JSON.stringify(done),vw0=vw,o={};try{
    for(const k in done)delete done[k];
    const i=5,l=layout(i).filter(x=>x&&!slotInfo(W[i],x).rest),b=l.find(x=>isBike(i,x)),rs=renfoSrc(i),e=l.filter(x=>!isBike(i,x)&&x!==rs);
    const txt=()=>[...document.querySelectorAll('#wk-sum .wc')].map(r=>['.sr','.wc-t','.wc-k','b'].map(c=>(r.querySelector(c)?.textContent||'').replace('–','').replace(/\\s/g,' ')).join('|'));
    vw=i;renderWeek();o.vide=txt();o.nr=l.filter(x=>!isBike(i,x)).length;
    done[i]={[b]:[45,20.5],[e[0]]:[62,10.2],[e[1]]:[70,11]};
    if(rs!==b)done[i][rs]=[60,10,30];else done[i][b]=[45,20.5,30];
    renderWeek();o.plein=txt();o.rsb=rs===b;
    renderPlan();o.suivi=[...document.querySelectorAll('.pw[data-i="'+i+'"] .wc')].length;o.futur=document.querySelectorAll('.pw[data-i="20"] .wc').length;o.pareil=document.querySelector('.pw[data-i="'+i+'"] .wcs').innerHTML===$('wk-sum').innerHTML;
  }finally{for(const k in done)delete done[k];Object.assign(done,JSON.parse(sv));vw=vw0;redraw()}return JSON.stringify(o)})()`),r=JSON.parse(R);
  ok("semaine : trois activités, rien de fait "+R,r.vide.length===3&&r.vide[0]===`Course|||0/${r.nr}`&&r.vide[1]==="Vélo|||0/1"&&r.vide[2]==="Renfo|||0/1");
  ok("semaine : durée, km et séances de course",r.plein[0]===(r.rsb?`Course|2 h 12|21.2 km|2/${r.nr}`:`Course|3 h 12|31.2 km|3/${r.nr}`));
  ok("semaine : vélo et renfo comptés à part",r.plein[1]==="Vélo|45 min|20.5 km|1/1"&&r.plein[2]==="Renfo|30 min||1/1");
  ok("suivi : même détail par semaine, rien sur une semaine à venir",r.suivi===3&&r.futur===0&&r.pareil===true);
  ok("semaine : phase et type, sept jours puis totaux dans la carte, hors de l'en-tête",n("[...document.querySelectorAll('.wk-c>#site-b button')].map(b=>b.textContent).join()+!!document.querySelector('header :is(#wk-sum,#wk-type,#wk-phase,#site-b)')+!!document.querySelector('.wk-c>.wk-t:has(>#wk-phase+#wk-send+#wk-type)+#site-b+#wk-sum')")==="L,M,Me,J,V,S,Dfalsetrue");
  ok("séance : jour à changer à gauche, plus de carré à droite",n("(()=>{const v=vw;vw=5;renderWeek();const l=[...document.querySelectorAll('#days .day')],r=l.length>4&&l.every(x=>x.dataset.src==='renfo'?!x.querySelector('.day-b')&&!!x.querySelector('.check'):x.querySelector('.d-top>button.day-b')?.textContent===WEEK[x.dataset.k][0]&&x.querySelector(':scope>.check'));vw=v;renderWeek();return r})()"));
  ok("semaine : saisies intactes",n("JSON.stringify(done)")===av)}
  const at=c=>{n("START=addD(dnDate(TD),-(new Date(TD*864e5).getUTCDay()+6)%7-7*("+c+"));cur="+c+";renderPlan();drawChart();renderDone()");return [n("[...document.querySelectorAll('.pw.now')].map(x=>x.dataset.i).join()"),n("[...document.querySelectorAll('.race-row.now')].map(x=>x.querySelector('.km').textContent).join()"),n("document.querySelectorAll('#chart .c-now').length")]};
  let z=at(-1);ok("suivi : avant le départ, premier objectif seul",z.join("|")==="|3 h|0",z);
  z=at(14);ok("suivi : semaine 15 en cours, objectif suivant, repère du profil",z.join("|")==="14|6 h|1",z);
  n("$('f-chart').open=true");await wait(80);ok("suivi : profil ouvert sur la semaine en cours",n("(()=>{const b=$('chart').parentNode.getBoundingClientRect(),r=$('chart').querySelector('.c-now').getBoundingClientRect();return r.left>=b.left&&r.right<=b.right})()"));
  z=at(26);ok("suivi : dernière semaine",z.join("|")==="26|74 km|1",z);
  z=at(27);ok("suivi : plan terminé, plus rien en cours",z.join("|")==="||0",z);
  n("use('plan:trail-74');renderPlan();drawChart();renderDone()");ok("suivi : aperçu d'un plan sans repère",n("document.querySelectorAll('.pw.now,.race-row.now,#chart .c-now').length")===0);localStorage.clear();
  }

  // Ma semaine : la semaine en cours seulement. Les autres s'ouvrent depuis Suivi.
  {
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");const at=()=>n("view+vw+[...document.querySelectorAll('.tab')].find(t=>t.getAttribute('aria-selected')==='true').dataset.v"),bk=async()=>{n("goBack()");await wait(120)},H=n("home");
  ok("ma semaine : flèches en haut, rien en bas",at()==="week"+H+"week"&&n("getComputedStyle($('next')).display")!=="none"&&n("$('prev').disabled")===(H===0)&&!n("document.getElementById('wk-next')"),at());
  n("$('next').click()");const a1=at(),h1=n("$('wk-send').hidden");n("$('prev').click()");const a2=at(),h2=n("$('wk-send').hidden||!!LOCK||!icuWant().length");n("goBack()");await wait(120);ok("ma semaine : flèche, montre absente puis de retour, bouton retour",a1==="one"+(H+1)+"week"&&h1&&a2==="one"+H+"week"&&h2===n("$('wk-send').hidden")&&at()==="week"+H+"week",[a1,h1,a2,h2,at()]);
  n("$('next').click()");ok("ma semaine : ouvre la semaine suivante",at()==="one"+(H+1)+"week",at());
  n("$('next').click()");const s2=at();n("$('prev').click()");ok("flèches : avance puis recule",s2==="one"+(H+2)+"week"&&at()==="one"+(H+1)+"week",[s2,at()]);
  await bk();ok("ma semaine : retour",at()==="week"+H+"week",at());
  n("show('plan');$('plan-list').querySelector('[data-i=\"9\"]').click()");ok("suivi : une semaine s'ouvre, onglet Suivi gardé",at()==="one9plan"&&n("getComputedStyle($('prev')).display")!=="none",at());
  n("$('next').click();$('next').click();$('prev').click()");ok("suivi : flèches avant et arrière",at()==="one10plan"&&n("$('wk-name').textContent")==="Semaine 11",at());
  n("tt[vw]=['tue'];commit();renderWeek()");await bk();ok("suivi : retour à la liste en une fois, saisie gardée",at().startsWith("plan")&&n("tt[10].join()")==="tue",at());
  n("goWeek(12);show('week')");ok("ma semaine : l'onglet ramène à la semaine en cours",at()==="week"+H+"week"&&n("$('wk-name').textContent")==="Semaine "+(H+1),at());
  n("history.back()");await wait(120);ok("retour : semaine d'où l'on vient",at()==="one12plan"&&n("$('wk-name').textContent")==="Semaine 13",at());localStorage.clear();
  }

  // Allures, noms et envoi vers un faux Intervals.icu
  {
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");
  const Q=n("JSON.stringify([...new Set(W.map((w,i)=>cells(w).tue).filter(x=>x&&x!=='Repos'))])");
  ok("noms : toutes les séances de qualité sont comprises",JSON.parse(Q).length>15&&n(Q+".filter(q=>!effortsOf(q)).length")===0,n(Q+".filter(q=>!effortsOf(q))"));
  ok("noms : plus de mètres ni de 21k",!/\d m\b|21k|VMA|tempo/.test(Q),Q);
  n("show('set');$('f-al').open=true");const tap=(p,d)=>n(`$('set-al').querySelector('[data-p="${p}"][data-d="${d}"]').click()`);
  ok("allures : vides au départ",n("$('al-5k').textContent+$('al-Tempo').textContent")==="–:–––:––"&&/- \(All\. 21k\) 12m intensity/.test(n("workouts(0,'tue')[0].text")));
  tap("Semi",1);ok("tempo : attend les deux allures",n("$('al-Semi').textContent+$('al-Tempo').textContent")==="5:00–:––");
  tap("Marathon",1);ok("tempo : milieu entre semi et marathon",n("$('al-Tempo').textContent")==="5:10"&&!n("!!$('set-al').querySelector('[data-p=Tempo]')"));
  for(let k=0;k<4;k++)tap("Marathon",1);ok("tempo : recalculé",n("$('al-Marathon').textContent+$('al-Tempo').textContent")==="5:245:12");
  n("var b=$('set-al').querySelector('[data-p=\"10k\"][data-d=\"1\"]');b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}))");await wait(800);n("b.dispatchEvent(new PointerEvent('pointerup',{bubbles:true}));b.click()");
  const v10=n("paceOf('10k')");ok("allures : appui long en continu",v10>285&&v10<300&&n("$('al-10k').textContent===fmtPace(paceOf('10k'))"),v10);
  n("prefs.pace={...prefs.pace,'10k':285};commit()");tap("gap",1);ok("intervalle : ± 6 s",n("paceRange('10k','-')")==="4:39-4:51");tap("gap",-1);
  ok("allures : gardées et synchronisées",JSON.parse(ls("prepa74-reglages-v1")).pace["10k"]===285&&n("state().prefs.pace.Semi")===300&&n("migrate(JSON.parse(JSON.stringify(state()))).prefs.gap")===5);
  const T=q=>n(`(()=>{const o=W[0].q;W[0].q=${J(q)};try{return workouts(0,'tue')[0].text}finally{W[0].q=o}})()`);
  ok("étapes : 1000",T("5×1000 All. 10k r1'30")==="- Échauffement 15m press lap intensity=warmup\n\n5x\n- (All. 10k) 4’45 min/km 1km 4:40-4:50/km Pace intensity=interval\n- Récup 1m30s intensity=recovery\n\n- Récupération 10m press lap intensity=cooldown",T("5×1000 All. 10k r1'30"));
  const v=T("2×(8×30\"/30\") r3'");ok("étapes : 30/30 sans allure",(v.match(/\n8x\n- Effort 30s intensity=interval\n- Récup 30s intensity=recovery\n/g)||[]).length===2&&/\n\n- Récup 3m intensity=recovery\n\n8x/.test(v)&&!/Pace|\n\n\n/.test(v),v);
  const c=T("5×Côte");ok("étapes : côtes tout en Lap",(c.match(/press lap/g)||[]).length===4&&!/Pace|km/.test(c)&&/\n5x\n/.test(c),c);
  ok("étapes : semi et tempo",/12m 4:55-5:05\/km Pace/.test(T("2×12' All. Semi r3'"))&&/- \(All\. Tempo\) 5’12 min\/km 1km 5:07-5:17\/km Pace/.test(T("4×1000 All. Tempo r1'30"))&&/\n4x\n- \(All\. 21k\) 5’00 min\/km 3m /.test(T("40' dont 4×3' All. Semi r2'")));
  ok("étapes : EF et vélo",n("workouts(0,'thu')[0].text")==="- EF 1h15m intensity=active"&&n("JSON.stringify([workouts(0,'mon')[0].type,workouts(0,'mon')[0].indoor,workouts(0,'mon')[0].name,workouts(0,'mon')[0].text])")===J(["Ride",true,"Vélo 45 min","- Vélo 45m intensity=active"]),n("workouts(0,'thu')[0].text+workouts(0,'mon')[0].text"));
  ok("envoi : toutes les séances des 27 semaines",n("W.every((w,i)=>{tt={};return ['mon','tue','wed','thu','sat','sun'].every(x=>{const s=effSlot(w,i,x);return !!s.rest===!workouts(i,x).length&&workouts(i,x).every(o=>/ \\d+(h|m|km)/.test(o.text)&&!/undefined|NaN|null/.test(o.name+o.text))})})"),n("JSON.stringify(W.map((w,i)=>['mon','tue','wed','thu','sat','sun'].filter(x=>!!effSlot(w,i,x).rest!==!workouts(i,x).length)))"));
  ok("envoi : noms",n("[workouts(0,'sat'),workouts(10,'sat'),workouts(10,'sun'),workouts(21,'sat'),workouts(21,'sun'),workouts(11,'sat'),workouts(26,'sun'),workouts(26,'sat')].map(l=>l.map(o=>o.name).join('+')).join('|')")==="Sortie longue 2 h 30|Footing 45 min matin+Footing 45 min soir|Sortie longue 5 h|Fartlek 1 h matin+Footing 45 min après-midi|Verneuil 30 km|Sortie 1 h 15|74 km|15' décrassage + 4 lignes droites",n("[workouts(0,'sat'),workouts(10,'sat'),workouts(10,'sun'),workouts(21,'sat'),workouts(21,'sun'),workouts(11,'sat'),workouts(26,'sun'),workouts(26,'sat')].map(l=>l.map(o=>o.name).join('+')).join('|')"));
  ok("envoi : renfo à part, une fois par semaine hors week-end choc",n("W.every((w,i)=>['mon','tue','wed','thu','sat','sun'].flatMap(x=>workouts(i,x)).filter(o=>o.type==='WeightTraining').length===(w.choc?0:1))"));
  ok("envoi : identifiants tous différents",n("(()=>{const l=W.flatMap((w,i)=>['mon','tue','wed','thu','sat','sun'].flatMap(x=>workouts(i,x).map(o=>i+x+o.part)));return new Set(l).size===l.length})()"));
  n("show('week');vw=0;open.add('0-tue');renderWeek()");ok("séance ouverte : seulement la durée à changer",n("!!$('days').querySelector('.edit')")&&!/Échauffement|Lap/.test(n("$('days').textContent")));
  {const kd=n("JSON.stringify([done,mods,swaps])");n("mods={0:{thu:70}};done={};open.clear()");for(const x of ["tue","wed","thu","sat"]){const q=s=>n("$('days').querySelector('[data-src="+x+"] "+s+"')?1:0");
    n("open.add('0-"+x+"');renderWeek()");const av=q(".edit");n("setDone('"+x+"',[60,9]);renderWeek()");const ap=q(".edit")+q(".d-head:not(:disabled)"),co=q(".check");n("setDone('"+x+"',null);renderWeek()");
    ok("séance validée ("+x+") : durée non modifiable, de nouveau après annulation",av===1&&ap===0&&co===1&&q(".edit")===0&&q(".d-head:not(:disabled)")===1,[av,ap,co])}
  // Jour figé : pas de bouton, pas d'échange, et télétravail ou « Rétablir l'ordre » ne la déplacent pas
  n("mods={};done={};swaps={};tt={};vw=1;renderWeek()");n("setDone('wed',[60,9]);renderWeek()");const q2=s=>n("!!$('days').querySelector('"+s+"')"),l1=n("String(layout(1))");
  ok("séance validée : jour non modifiable",!q2("[data-src=wed] .day-b")&&q2("[data-src=tue] .day-b"));n("$('days').querySelector('[data-src=tue] .day-b').click()");
  ok("séance validée : jour refusé pour un échange",n("$('days').querySelector('.day-pick .lock').disabled")===true&&n("$('days').querySelectorAll('.day-pick .lock').length")===1);
  n("swapDays(layout(1).indexOf('tue'),layout(1).indexOf('wed'))");ok("séance validée : échange sans effet",n("String(layout(1))")===l1);n("moving=null");
  const bad=n(`(()=>{const e=[];const T=m=>m?encDays(DAYS.filter((d,k)=>m>>k&1)):[];for(let i=0;i<W.length;i++)for(let m=0;m<128;m+=3)for(const x0 of ["mon","tue","wed","thu","sat"])for(let m2=0;m2<128;m2+=11){
    vw=i;done={};swaps={};tt={[i]:T(m)};const l=layout(i),k=l.indexOf(x0);if(k<0||slotInfo(W[i],x0).fixed)continue;
    done[i]={[x0]:[60,9]};swaps[i]=l;tt[i]=T(m2);resetDays(i,l);const a=layout(i),b=baseLayout(i),w=[...new Set([...b.filter(Boolean),x0])].sort();
    if(a[k]!==x0||a.length!==7||String(a.filter(Boolean).sort())!==String(w)||customDays(i)||b.some((x,z)=>x&&slotInfo(W[i],x).race&&a[z]!==x))e.push([i,m,x0,m2,a,b])}
    done={};swaps={};tt={};vw=0;return JSON.stringify([e.length,e[0]])})()`);ok("séance validée : jour gardé pour tous les jours cochés, aucune séance perdue",JSON.parse(bad)[0]===0,bad);
  n("vw=1;setDone('wed',[60,9]);renderWeek();swapDays(layout(1).indexOf('mon'),layout(1).indexOf('tue'))");const kw=n("layout(1).indexOf('wed')");ok("jours modifiés : rétablir proposé",n("!$('wk-swap').hidden"));n("$('swap-undo').click()");
  ok("jours modifiés : rétablis, séance validée au même jour",n("$('wk-swap').hidden")&&n("layout(1).indexOf('wed')")===kw&&n("String(layout(1))")===l1);
  n("setDone('wed',null);renderWeek()");ok("séance dévalidée : jour de nouveau modifiable",q2("[data-src=wed] .day-b"));n("vw=0;mods={0:{thu:70}}");
  ok("séance validée : durée déjà changée gardée",n("mods[0].thu")===70);n("[done,mods,swaps]="+kd+";keep();commit();open.clear();renderWeek()")}

  // Faux Intervals.icu : ev = calendrier ; une séance de l'utilisateur ne doit jamais bouger
  window.ev=[{id:1,external_id:null,category:"WORKOUT",start_date_local:n("dkey(TD+1)")+"T00:00:00",name:"perso"}];window.log=[];window.im="";window.thr=4;window.eid=10;
  const FI=`fetch=async(u,o={})=>{const P=parent,R=(s,j)=>({ok:s<300,status:s,json:async()=>JSON.parse(JSON.stringify(j))}),m=o.method,b=o.body&&JSON.parse(o.body);
    if(!u.startsWith("https://intervals.icu/api/v1/athlete/0/"))return R(500);if(P.im==="net")throw new TypeError("x");if(P.im)return R(+P.im);
    if(o.headers.Authorization!=="Basic "+btoa("API_KEY:cle"))return R(401);if(m!=="GET")P.log.push(m+" "+u.slice(40));
    if(/sport-settings/.test(u)){if(m==="PUT")P.thr=b.threshold_pace;return R(200,{threshold_pace:P.thr})}
    if(m==="GET"){const q=new URL(u).searchParams;return R(200,P.ev.filter(e=>e.start_date_local.slice(0,10)>=q.get("oldest")&&e.start_date_local.slice(0,10)<=q.get("newest")))}
    if(m==="POST"){b.forEach(x=>P.ev.push({...x,id:++P.eid}));return R(200)}
    if(/bulk-delete/.test(u)){P.ev=P.ev.filter(e=>!b.some(x=>x.id===e.id));return R(200)}
    Object.assign(P.ev.find(e=>e.id==u.split("/").pop()),b);return R(200)}`;n(FI);
  const run=async()=>{log=[];await n("icuRun(true)")},mine=()=>ev.filter(e=>e.external_id),W7=()=>n("JSON.stringify(icuWant().map(x=>[x.id,x.day,x.name]).sort())"),E7=()=>J(mine().map(e=>[e.external_id,e.start_date_local.slice(0,10),e.name]).sort()),btn=()=>n("$('wk-send').disabled?'envoi':$('wk-send').classList.contains('ok')?'vert':'rouge'"),press=async()=>{log=[];n("$('wk-send').click()");await wait(250)};
  await run();ok("intervals : rien sans clé",!log.length&&!mine().length);
  n("prefs.pace={'10k':285,Semi:300,Marathon:320};runs.base={...runOf('base'),start:dkey(TD+7-(new Date(TD*864e5).getUTCDay()+6)%7)};use('base');vw=home;commit();show('plan');show('week')"); // plan qui commence lundi prochain : toute la semaine est à venir
  ok("bouton : à gauche du type de la semaine en cours",btn()==="rouge"&&!n("$('wk-send').hidden")&&n("$('wk-send').nextElementSibling===$('wk-type')&&$('wk-send').getBoundingClientRect().right<=$('wk-type').getBoundingClientRect().left"));
  n("goWeek(3)");ok("bouton : absent des autres semaines",n("$('wk-send').hidden"));n("show('week')");
  await press();ok("bouton : sans clé, ouvre la connexion",n("view")==="icu"&&!log.length);
  n("$('ic-k').value=' cle ';$('ic-form').requestSubmit()");await wait(200);
  ok("intervals : clé vérifiée, rien n'est envoyé",!log.length&&!mine().length&&n("$('ic-tag').textContent")==="Connecté",log);
  n("show('week')");await press();
  ok("bouton : toute la semaine est envoyée, au bon jour",mine().length>=6&&E7()===W7()&&btn()==="vert",[E7(),W7(),n("icuErr")]);
  ok("intervals : clé jamais dans les saisies ni la page",!/"cle"|prepa74-intervals/.test(n("JSON.stringify(state())"))&&n("$('ic-k').value")===""&&!Object.values(n("K")).includes("prepa74-intervals"));
  ok("bouton : vert et toujours cliquable",btn()==="vert"&&!n("$('wk-send').disabled"),btn());
  const n0=mine().length;await press();ok("bouton : chaque clic renvoie tout, sans doublon",log.filter(x=>/^POST/.test(x)).length===1&&mine().length===n0&&E7()===W7()&&btn()==="vert",log);
  n("vw=home;swapDays(layout(vw).indexOf('mon'),layout(vw).indexOf('wed'))");log=[];await wait(3000);
  ok("manuel : un changement n'envoie rien, le bouton passe au rouge",!log.length&&btn()==="rouge",[log,btn()]);
  const n1=mine().length;await press();ok("bouton : séance déplacée au nouveau jour, sans doublon",log.length>0&&E7()===W7()&&mine().length===n1&&btn()==="vert",[log,E7(),W7()]);
  n("prefs.pace={...prefs.pace,Semi:310};commit()");await press();ok("bouton : allure changée, fractionné mis à jour",mine().some(e=>/5:05-5:15\/km Pace/.test(e.description)),log);
  n("prefs.pace={};commit()");await press();ok("intervals : sans allure, le fractionné part sans cible et sans message",mine().some(e=>/All\. Semi/.test(e.name)&&!/Pace/.test(e.description))&&n("icuErr")===""&&n("$('ic-tag').textContent")==="Connecté");
  n("done={0:{thu:1}};mods={0:{thu:33}};commit()");const v0=mine().find(e=>e.name==="EF 1 h 15").id;await press();ok("intervals : séance validée laissée telle quelle",log.length>0&&mine().find(e=>e.name==="EF 1 h 15")?.id===v0,log);
  n("done={};mods={};swaps={};tt={0:['mon']};commit()");await press();ok("bouton : séance retirée du plan, retirée du calendrier",mine().length<n1&&E7()===W7()&&btn()==="vert",[E7(),W7()]);
  ev.push({id:900,external_id:"ontrack-base-1-tue",category:"WORKOUT",start_date_local:n("dkey(dn(monday(0))+8)")+"T00:00:00",name:"suivante"});n("tt={};commit()");await press();ok("intervals : autre semaine non touchée",ev.some(e=>e.id===900)&&mine().length===n1+1);
  n("tt={0:['mon']};commit()");im="net";await press();ok("bouton : hors ligne",btn()==="rouge");
  im="500";await press();ok("bouton : panne signalée",btn()==="rouge"&&/erreur 500/.test(n("$('ic-err').textContent")));
  im="401";await press();ok("bouton : clé refusée",btn()==="rouge");im="";await press();ok("bouton : clé refusée, on peut en coller une autre",n("view")==="icu"&&!n("$('ic-form').hidden"));
  n("$('ic-k').value='cle';$('ic-form').requestSubmit()");await wait(200);n("show('week')");await press();ok("intervals : reprise",btn()==="vert",n("icuErr"));
  // état laissé par l'ancienne version, qui envoyait toute seule
  n("localStorage.setItem('prepa74-intervals',JSON.stringify({key:'cle',at:1,n:6,sent:Object.fromEntries(icuWant().map(x=>[x.id,JSON.stringify(icuBody(x))]))}))");
  log=[];n=await app("new.html");n(FI);n("sync.run=()=>{}");await wait(3000);ok("manuel : ouvrir l'appli n'envoie rien et le bouton attend un clic",!log.length&&btn()==="rouge",[log,btn()]);
  await press();ok("manuel : le clic envoie",log.length>0&&btn()==="vert",[log,btn()]);
  n=await app("new.html");n(FI);n("sync.run=()=>{}");ok("bouton : le vert est gardé à la réouverture",btn()==="vert",btn());
  n("prefs.gap=9;prefs.pace={Semi:300};commit()");ok("bouton : rouge si une allure change",btn()==="rouge");n("prefs.pace={};commit()");ok("bouton : vert si on revient en arrière",btn()==="vert");
  const look=async()=>{log=[];n("show('plan');show('week')");await wait(200)},was=ev.slice(),K0=()=>n("Object.keys(icu.by)[0]");
  await press();await look();ok("vérification : tout est là, vert, sans rien envoyer",btn()==="vert"&&!log.length,[btn(),log]);
  ev=ev.filter(e=>!e.external_id);await look();ok("vérification : tout supprimé dans Intervals.icu, rouge, rien n'est envoyé",btn()==="rouge"&&!log.length,[btn(),log]);
  n=await app("new.html");n(FI);n("sync.run=()=>{}");ok("vérification : le rouge est gardé hors ligne",btn()==="rouge");
  await press();ok("vérification : un clic recrée tout",btn()==="vert"&&E7()===W7(),[E7(),W7()]);
  ev=ev.filter(e=>e.external_id!==K0());await look();ok("vérification : une seule séance supprimée, rouge",btn()==="rouge");await press();
  {const e=ev.find(e=>e.external_id===K0()),d=e.start_date_local;e.start_date_local="2027-12-01T00:00:00";await look();ok("vérification : séance déplacée là-bas, rouge",btn()==="rouge");e.start_date_local=d}
  await look();ok("vérification : remise en place, vert",btn()==="vert");
  im="net";await look();ok("vérification : hors ligne, la couleur ne change pas",btn()==="vert");im="500";await look();ok("vérification : panne là-bas, la couleur ne change pas",btn()==="vert");im="";
  ev=ev.filter(e=>!e.external_id);n("dispatchEvent(new Event('online'))");await wait(200);ok("vérification : au retour du réseau",btn()==="rouge");await press();
  const S=x=>Math.round(1000/x);
  thr=null;n("prefs.pace={'10k':280,Semi:295};commit()");await press();ok("allure seuil : vide, remplie entre 10k et Semi",S(thr)===288&&btn()==="vert",[thr,log]);
  const id0=mine().find(e=>/All\. Semi/.test(e.name)).id;await press();ok("allure seuil : pas réécrite pour rien, séances recréées",!log.some(x=>/sport/.test(x))&&mine().find(e=>/All\. Semi/.test(e.name)).id!==id0&&E7()===W7(),log);
  n("prefs.pace={'10k':270,Semi:285};commit()");await press();ok("allure seuil : suit tes allures",S(thr)===278,thr);
  thr=1000/300;await press();ok("allure seuil : ta valeur dans Intervals.icu est respectée",S(thr)===300);n("prefs.pace={'10k':260,Semi:270};commit()");await press();ok("allure seuil : toujours respectée ensuite",S(thr)===300);
  thr=null;n("prefs.pace={};commit()");await press();ok("allure seuil : sans allure, rien n'est écrit",thr===null&&btn()==="vert");
  // Intervals.icu simulé : lit les étapes, puis se trompe de durée quand le nom contient des chiffres
  const doc=f=>{Object.defineProperty(ev,"push",{configurable:true,value(x){if(/All\. Semi/.test(x.name))x.workout_doc={steps:[{duration:900},{reps:2,steps:[{duration:f(x),pace:{start:290,end:300}},{duration:180}]}]};return Array.prototype.push.call(this,x)}})};
  const semi=()=>mine().find(e=>/All\. Semi/.test(e.name));ev=ev.slice();n("tt={};done={};prefs.gap=5;prefs.pace={Semi:295,'10k':280};commit()");
  const send=async f=>{ev=ev.filter(e=>!e.external_id);doc(f);await press()};
  await send(()=>720);ok("nom des étapes : bien lu, gardé",/- \(All\. 21k\) 4’55 min\/km 12m 4:50-5:00\/km Pace/.test(semi().description)&&!n("icu.plain")&&btn()==="vert",semi().description);
  await send(()=>295);ok("nom des étapes : mal lu, corrigé tout seul",/- All\. Semi 12m 4:50-5:00\/km Pace/.test(semi().description)&&btn()==="vert",[semi().description,log]);
  await press();ok("nom des étapes : le nom simple est retenu",/- All\. Semi 12m/.test(semi().description)&&!log.some(x=>/PUT vents\/\d/.test(x)),log);
  ok("nom des étapes : sans chiffre",n("PACES.concat('Tempo').every(p=>!/\\d/.test(stepName(p)))"));n("delete icu.plain;prefs.pace={};commit()");
  ok("intervals : ta séance personnelle n'a pas bougé",ev.some(e=>e.id===1&&e.name==="perso"&&!e.external_id));
  ok("intervals : plus de message d'allure",!/À compléter|Renseigne ton allure|Règle l'allure/.test(n("document.documentElement.innerHTML")));
  // Série de renfo envoyée pour aujourd'hui
  {const G="gainage-quotidien",kd=n("JSON.stringify(series)"),T=n("dkey(TD)"),sb=k=>{const b=n(`document.querySelector('[data-send="${k}"]')`);return b.disabled?"envoi":b.classList.contains("ok")?"vert":"rouge"},go=async k=>{log=[];n(`document.querySelector('[data-send="${k}"]').click()`);await wait(250)},sev=()=>ev.filter(e=>/^ontrack-serie-/.test(e.external_id||""));
  n(`series["test-2"]={name:"Jambes 2",tours:3,ex:[["Squat 1 jambe 30s",45,15],["- Chaise 50%",90,0],["Pont",30,20]]};commit();show("renfo")`);
  ok("série : rouge tant qu'elle n'est pas envoyée, rien ne part seul",sb(G)==="rouge"&&sb("test-2")==="rouge"&&!sev().length);
  ev.push({id:800,external_id:"ontrack-base-0-mon-renfo",category:"WORKOUT",start_date_local:T+"T00:00:00",name:"Renfo 30 min"},{id:801,external_id:"ontrack-base-0-tue-renfo",category:"WORKOUT",start_date_local:n("dkey(TD+1)")+"T00:00:00",name:"Renfo demain"});
  const wk=ev.filter(e=>e.external_id&&!/-renfo$/.test(e.external_id)).map(e=>e.id).join();
  await go(G);const g=sev()[0];ok("série : envoyée pour aujourd'hui, verte, une seule fois",sev().length===1&&g.start_date_local===T+"T00:00:00"&&g.type==="WeightTraining"&&g.name==="Gainage quotidien"&&sb(G)==="vert"&&sb("test-2")==="rouge",[sev(),n("icuErr")]);
  ok("série : une seule étape, de la durée totale",g.description.split("\n").filter(x=>/^-/.test(x)).join()==="- Gainage quotidien 7m15s intensity=active"&&n("secsOf(series['"+G+"'])")===435,g.description);
  ok("série : exercices en texte, sans repos final",g.description.split("\n").length===12&&g.description.includes("\n\n• Planche ventrale · 30 s · repos 15 s\n• Planche côté gauche")&&g.description.endsWith("• Vélo · 30 s"),g.description);
  ok("série : remplace le renfo prévu du jour, pas celui de demain",!ev.some(e=>e.id===800)&&ev.some(e=>e.id===801));
  ok("série : les autres séances et la tienne ne bougent pas",ev.filter(e=>e.external_id&&!/-renfo$/.test(e.external_id)&&!/-serie-/.test(e.external_id)).map(e=>e.id).join()===wk&&ev.some(e=>e.id===1));
  await go(G);ok("série : renvoyée, pas de double",sev().length===1&&sev()[0].id!==g.id&&sb(G)==="vert");
  await go("test-2");const t2=sev().find(e=>e.name==="Jambes 2")?.description;ok("série : plusieurs tours, nom de l'étape sans chiffre",t2==="- Jambes deux 9m intensity=active\n\n• 3 tours\n• Squat 1 jambe 30s · 45 s · repos 15 s\n• - Chaise 50% · 1 min 30\n• Pont · 30 s"&&sb(G)==="vert",t2);
  n("show('week')");await press();n("show('renfo')");await wait(200);ok("série : l'envoi de la semaine la garde",sev().length===2&&sb(G)==="vert"&&sb("test-2")==="vert",[sev().length,sb(G)]);
  n("series['test-2'].tours=2;commit();renderRenfo()");ok("série : rouge si elle est modifiée",sb("test-2")==="rouge"&&sb(G)==="vert");
  n(`icu.set.d="2020-01-01";renderRenfo()`);ok("série : rouge le lendemain",sb(G)==="rouge");await go(G);
  im="net";await go(G);ok("série : hors ligne, rouge ou inchangée, rien de perdu",sev().length===2&&n("icuErr")==="Hors ligne.");im="";await go(G);ok("série : reprise",sb(G)==="vert"&&n("icuErr")==="");
  ev=ev.filter(e=>!/-serie-/.test(e.external_id||""));n("show('week');show('renfo')");await wait(200);ok("série : supprimée dans Intervals.icu, rouge, rien n'est renvoyé",sb(G)==="rouge"&&!sev().length);await go(G);
  ok("série : jamais dans les saisies",!/ontrack-serie|"set"/.test(n("JSON.stringify(state())")));
  {const r=JSON.parse(n(`(()=>{const a=workouts,T0=dn(monday(home)),t=dkey(T0),want=eval('(TD=>'+icuWant.toString()+')')(T0);icu.set={d:dkey(TD),by:{x:1}};workouts=(i,s)=>[{part:"-renfo",type:"WeightTraining",name:"R",text:""}];const q=()=>want().filter(x=>!x.done).map(x=>x.day),x=q();delete icu.set;const y=q();workouts=a;icu.set={d:dkey(TD),by:{}};return JSON.stringify([x,y,t])})()`));ok("série : le renfo prévu aujourd'hui n'est plus demandé, les autres si",r[1].includes(r[2])&&r[0].join()===r[1].filter(d=>d!==r[2]).join(),r)}
  n(`series=${kd};commit();show("icu")`);ev=ev.filter(e=>e.id!==801)}
  n("$('ic-stop').click()");ok("intervals : déconnexion",ls("prepa74-intervals")===null&&n("$('ic-tag').textContent")==="Non connecté");localStorage.clear();
  }

  // Forme sans aucun poids : la courbe est déjà là, l'historique suit le bouton
  {
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{};show('weight')");const g=q=>n("$('fo-in').querySelectorAll('[data-k=kg] "+q+"').length");
  ok("forme : calendrier retiré, boutons dans les sections",!n("!!($('f-cal')||$('w-add'))")&&n("[...$('fo-in').querySelectorAll('[data-in]')].map(b=>b.textContent).join()")==="Saisir mon poids,Saisir ma tension");
  ok("forme : courbe présente sans poids, sans fausse valeur",g("svg .c-grid")>0&&g("svg .w-line,svg .w-end,svg .w-dot")===0&&g("svg .c-axis")===3&&/Pas de mesure/.test(n("$('fo-in').innerText")));
  n("weights[dkey(TD)]=70.4;commit();renderWeight()");ok("forme : premier poids affiché",g("svg .w-end")===1&&/70,4/.test(n("$('fo-in').innerText")));
  n("weights[dkey(TD-1)]=70.8;commit();renderWeight()");ok("forme : courbe dès le deuxième poids",/L/.test(n("$('fo-in').querySelector('[data-k=kg] .w-line').getAttribute('d')")));localStorage.clear();
  }

  // Tension : saisie, jours passés, conservation, et jamais sur GitHub
  {
  const kt="prepa74-tension-v1",sub="$('ws-form').requestSubmit()";let nat="";
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{};weights[dkey(TD-1)]=70.8;commit();show('weight')");const pw=ls("prepa74-poids-v1"),d0=n("dkey(TD)"),d1=n("dkey(TD-1)"),card=q=>n("$('fo-in').querySelectorAll('[data-k=ta] "+q+"').length");
  n("$('fo-in').querySelector('[data-in=ta]').click()");ok("tension : fenêtre de saisie",n("$('wsheet').open&&!$('ws-ta').hidden&&$('ws-kg').hidden&&$('ws-n').disabled&&$('ws-del').hidden"));
  ok("tension : 120/80 proposé au départ",n("colGet($('w-sy'))+70+'/'+(colGet($('w-di'))+30)")==="120/80");
  n("colSet($('w-sy'),0);colSet($('w-di'),60)");n(sub);ok("tension : valeurs inversées refusées",n("$('wsheet').open&&!!$('ws-err').textContent")&&ls(kt)==="{}",ls(kt));
  n("colSet($('w-sy'),54);colSet($('w-di'),48)");n(sub);ok("tension : enregistrée",!n("$('wsheet').open")&&/^\[\[124,78,"\d\d:\d\d"\]\]$/.test(J(JSON.parse(ls(kt))[d0])),ls(kt));
  ok("tension : affichée",/124\/78/.test(n("$('fo-in').innerText"))&&n("$('fo-in').querySelector('[data-in=ta]').textContent")==="Ajouter une mesure"&&card(".w-end")===2);
  n("openWeight(TD,'ta');$('ws-p').click();colSet($('w-sy'),60);colSet($('w-di'),50)");n(sub);ok("tension : jour passé saisi avec la flèche",J(JSON.parse(ls(kt))[d1])==="[[130,80]]"&&JSON.parse(ls(kt))[d0].length===1,ls(kt));
  ok("tension : deux courbes",card(".w-line")===2&&card(".w-dot")===4);{const g=n("JSON.stringify(flat(state()))");n("$('fo-in').querySelector('[data-l=ta]').click()");ok("tension : liste des valeurs, saisies intactes",n("$('lsheet').open")&&/124\/78\s*mmHg/.test(n("$('lv').innerText"))&&n("$('lv-h').querySelector('p').textContent.startsWith($('fo-in').querySelector('[data-k=ta] .fo-h p').textContent)")&&n("JSON.stringify(flat(state()))")===g,n("$('lv').innerText"));n("$('lsheet').click()");ok("liste : un toucher à côté la ferme",!n("$('lsheet').open"))}
  ok("tension : poids intacts",ls("prepa74-poids-v1")===pw);
  n("openWeight(TD);$('ws-p').click();colSet($('w-kg'),41);colSet($('w-hg'),5)");n(sub);ok("poids : jour passé corrigé avec la flèche",JSON.parse(ls("prepa74-poids-v1"))[d1]===71.5&&JSON.parse(ls(kt))[d0][0][0]===124);
  ok("tension : envoyée sur GitHub, datée",/"tension":\{[^}]*124,78/.test(n("JSON.stringify(state())"))&&n("stamps['tension/'+dkey(TD)]")>0);
  {const loin=n("JSON.stringify(state())"),r=x=>n("JSON.stringify("+x+")");
  ok("tension : téléphone neuf, tout revient de GitHub",r("merge({plan:PLAN,updatedAt:0,stamps:{},...none()},JSON.parse("+J(loin)+")).tension")===ls(kt));
  ok("tension : ancien fichier GitHub sans tension, rien n'est effacé",r("merge(state(),migrate({plan:10,updatedAt:Date.now()+9e6,weights:{},stamps:{}})).tension")===ls(kt));
  ok("tension : version précédente ailleurs, dates sans valeurs, rien n'est effacé",r("(()=>{const o=JSON.parse("+J(loin)+");delete o.tension;o.updatedAt+=9e6;return merge(state(),o).tension})()")===ls(kt));
  ok("tension : suppression faite ailleurs respectée",r("(()=>{const o=JSON.parse("+J(loin)+"),k=dkey(TD);delete o.tension[k];o.stamps['tension/'+k]=Date.now()+9e6;return merge(state(),o).tension})()").indexOf("124,78")<0)}
  const T0=ls(kt);n("apply(merge(state(),{app:'prepa74',plan:PLAN,updatedAt:Date.now()+9e6,weights:{'2026-12-20':70},stamps:{}}));store()");ok("tension : gardée après une synchronisation",ls(kt)===T0&&n("tension[dkey(TD)][0][0]")===124);
  n=await app("new.html");n("sync.run=()=>{}");ok("tension : gardée à la réouverture",n("JSON.stringify(tension)")===T0);
  const f3=document.createElement("iframe");f3.src="new.html";document.body.append(f3);await new Promise(r=>f3.onload=r);f3.contentWindow.eval("sync.run=()=>{};Date.now=()=>"+(Date.now()+3e9)+";tension['2026-12-01']=[118,75];commit()");await wait(300);n("weights['2026-12-02']=70;commit()");ok("tension : deux fenêtres ouvertes, rien d'écrasé",!!JSON.parse(ls(kt))["2026-12-01"]);f3.remove();
  const snap=Object.keys(localStorage).find(k=>k.startsWith("prepa74-sauvegarde-"));localStorage.removeItem(snap);n=await app("new.html");localStorage.setItem(kt,'{"2026');n=await app("new.html");n("sync.run=()=>{}");ok("tension : abîmée, reprise de la copie de secours",n("tension[dkey(TD)]?.[0][1]")===78,n("JSON.stringify(tension)"));
  n("show('weight');openWeight(TD,'ta')");ok("tension : deuxième mesure proposée",n("$('ws-ok').textContent")==="Ajouter"&&n("$('ws-del').hidden")&&n("$('ws-m').children.length")===1);n("colSet($('w-sy'),60);colSet($('w-di'),52)");n(sub);
  {const sv=n("JSON.stringify(tension)"),h=()=>n("$('fo-in').querySelector('[data-k=ta] .fo-h').innerText.replace(/\\s+/g,' ')"),set=x=>n("tension={"+x+"};renderWeight()"),r0=n("wRange");
    n("wRange=365");set("[dkey(TD-60)]:[150,90],[dkey(TD-2)]:[[120,70],[130,80]],[dkey(TD)]:[135,75]");ok("tension : moyenne de l'année, chaque jour compte autant",/137\/80/.test(h())&&/Moyenne/.test(h()),h());
    n("wRange=30");n("renderWeight()");ok("tension : la moyenne suit la période choisie",/130\/75/.test(h()),h());
    set("[dkey(TD-60)]:[150,90]");ok("tension : rien sur la période, pas de chiffre",/Pas de mesure sur la période/.test(h())&&!/150|NaN/.test(h()),h());
    {const w=n("JSON.stringify(weights)"),f=n("JSON.stringify(fo)"),hk=k=>n("$('fo-in').querySelector('[data-k="+k+"] .fo-h').innerText.replace(/\\s+/g,' ')"),pick=r=>n("$('w-rg').querySelector('[data-r=\""+r+"\"]').click()");
      n("weights={[dkey(TD-364)]:90,[dkey(TD-365)]:200,[dkey(TD-29)]:80,[dkey(TD-30)]:80,[dkey(TD-6)]:71,[dkey(TD-7)]:73,[dkey(TD)]:70}");const g=[7,30,365].map(r=>{pick(r);return hk("kg").match(/[\d,]+(?= ?kg)/)?.[0]});
      ok("poids : moyennes 7, 30 et 365 jours",g.join("|")==="70,5|73,5|77,3",g);
      ok("forme : boutons Semaine, Mois, Année",n("[...$('w-rg').children].map(b=>b.textContent+(b.getAttribute('aria-pressed')==='true'?'*':'')).join()")==="Semaine,Mois,Année*");
      if(n("!!$('fo-in').querySelector('[data-k=hr]')")){n("fo.hr={[dkey(TD-40)]:60,[dkey(TD-10)]:54,[dkey(TD-1)]:50,[dkey(TD)]:48};renderWeight()");const q=[7,30,365].map(r=>{pick(r);return hk("hr").match(/\d+(?= ?bpm)/)?.[0]});ok("FC repos : moyennes 7, 30 et 365 jours",q.join()==="49,51,53",q)}else ok("FC repos : moyennes (sans Garmin ici)",n("(()=>{const l=[60,54,50,48];return foCard('hr',l.map((v,i)=>({n:TD-3+i,v,avg:v})),TD-1).includes('<p>49')})()"));
      n("weights="+w+";fo="+f)}
    n("wRange="+r0+";tension="+sv+";renderWeight()")}
  ok("tension : plusieurs mesures le même jour",J(JSON.parse(ls(kt))[d0].map(x=>x.slice(0,2)))==="[[124,78],[130,82]]",ls(kt));ok("tension : moyenne du jour affichée",n("(()=>{const g=tension;tension={[dkey(TD)]:g[dkey(TD)]};renderWeight();const t=$('fo-in').innerText;tension=g;renderWeight();return /127\\/80/.test(t)&&/Moyenne/.test(t)})()")&&card(".w-dot")===n("tensionList().filter(p=>p.n>TD-wRange).reduce((a,p)=>a+2*p.m.length,0)")&&card(".w-dot")>=6,[card(".w-dot"),n("JSON.stringify(tension)")]);
  n("openWeight(TD,'ta');$('ws-m').children[0].click()");ok("tension : mesure reprise pour la corriger",n("colGet($('w-sy'))+70+$('ws-ok').textContent")==="124Enregistrer"&&!n("$('ws-del').hidden"));n("colSet($('w-sy'),52)");n(sub);
  ok("tension : seule la mesure choisie change",J(JSON.parse(ls(kt))[d0].map(x=>x.slice(0,2)))==="[[122,78],[130,82]]"&&JSON.parse(ls(kt))[d0][0].length===3,ls(kt));
  n("openWeight(TD,'ta',1);$('ws-del').click()");ok("tension : seule la mesure choisie est supprimée",J(JSON.parse(ls(kt))[d0].map(x=>x.slice(0,2)))==="[[122,78]]",ls(kt));
  {const g=ls(kt);localStorage.setItem(kt,J({[d0]:[126,81],[d1]:[130,80]}));n=await app("new.html");n("sync.run=()=>{};show('weight')");ok("tension : saisies de la version précédente affichées",/128\/81/.test(n("$('fo-in').innerText"))&&card(".w-dot")===4);
  n("openWeight(TD,'ta');colSet($('w-sy'),60);colSet($('w-di'),52)");n(sub);ok("tension : saisie de la version précédente gardée avec la nouvelle",J(JSON.parse(ls(kt))[d0].map(x=>x.slice(0,2)))==="[[126,81],[130,82]]"&&J(JSON.parse(ls(kt))[d1])==="[130,80]",ls(kt));localStorage.setItem(kt,g);n=await app("new.html");n("sync.run=()=>{};show('weight')")}
  n("openWeight(TD,'ta',0);$('ws-del').click()");ok("tension : suppression",!(d0 in JSON.parse(ls(kt)))&&d1 in JSON.parse(ls(kt)));
  window.NATIF={...window.NATIF,ecrire(x){nat=x;return true},lire:()=>nat};n=await app("gar.html");n("sync.run=()=>{};tension[dkey(TD)]=[125,79];commit()");ok("tension : copiée côté Android",/125,79/.test(nat));localStorage.clear();n=await app("gar.html");n("sync.run=()=>{}");ok("tension : reprise si le navigateur est vidé",n("tension[dkey(TD)]?.[0]")===125);window.NATIF.lire=()=>"";window.NATIF.ecrire=()=>true;localStorage.clear();
  }

  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");{const k=JSON.parse(n("JSON.stringify([...new Set(W.flatMap((w,i)=>layout(i).filter(Boolean).map((x,d)=>{vw=i;renderWeek();return [...document.querySelectorAll('#days .d-kind')].map(e=>e.textContent)}).flat()))])"));
  ok("types de séances : EF, Renfo à part, Fractionné, Côtes",!k.some(x=>/·/.test(x))&&["EF","Renfo","Vélo","Fractionné","Côtes"].every(x=>k.includes(x))&&!k.some(x=>/endurance|Qualité|\+/.test(x)),k)}localStorage.clear();
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");{const o=[];for(const [p,go,q] of [["plan","goWeek(9)","one"],["week","goWeek(home+1)","one"],["set","show('garmin')","garmin"],["set","show('icu')","icu"],["set","show('sync')","sync"],["weight","openParc(71)","parc"],["plans","openPlan(PLANS[0].id)","plans"],["renfo","openSerie(Object.keys(series)[0])","renfo"]]){
    n("show('"+p+"')");n(go);await wait(30);const a=n("view+!!(vp||vs)"),b=n("goBack()");await wait(120);const c=n("view+!!(vp||vs)");if(a!==q+(p==="plans"||p==="renfo")||!b||c!==p+"false")o.push([p,go,a,b,c])}
  ok("retour : chaque page ramène à la précédente, sans lien en haut",!o.length&&n("document.querySelectorAll('.p-back').length")===0,o)}localStorage.clear();
  // Parcours : rempli par les séances validées associées à une activité Garmin. DET : détail des activités ; FIT : numéro dans le fichier de la montre ; NEUF : application 1.9
  {
  const day=k=>new Date(k*864e5).toISOString().slice(0,10),kt="prepa74-parcours-v1";let DET={},FIT={},NEUF=true,FMODE="ok",MODE="ok",vus=[],nat="",ACTS=[];window.GC=true;
  window.NATIF={...window.NATIF,garminConnecte:()=>GC,garminCle(c){GC=!!c},garmin(){const w=document.querySelector("iframe").contentWindow;setTimeout(()=>w.garminRecu(J({etat:"ok",code:200,corps:J(ACTS)})),1)},ecrire(x){nat=x;return true},garminPermis:p=>NEUF&&/^\/download-service\/files\/activity\/\d+$/.test(p),garminLire(id,ch){const w=document.querySelector("iframe").contentWindow;let x={etat:"ok",code:200,corps:"[]"};
    const act=ch.startsWith("/activity-service"),co=ch.startsWith("/download-service");if(act||co||ch.includes("activitylist"))vus.push(ch);
    if(MODE!=="ok")x={etat:MODE,code:MODE==="http"?429:0,corps:""};
    else if(act){const a=DET[ch.split("/").pop()];x=a?{...x,corps:J(a)}:{etat:"http",code:404,corps:""}}
    else if(co){const id=ch.split("/").pop();x=FMODE!=="ok"?{etat:FMODE,code:FMODE==="http"?500:0,corps:""}:id==="902"?{etat:"http",code:404,corps:""}:{...x,corps:id==="903"?"":fit(FIT[id])}}
    setTimeout(()=>w.garminLu(id,J(x)),1)}};
  localStorage.clear();n=await app("gar.html");n("sync.run=()=>{}");const T=n("TD"),A=(id,k,c,sec,m,a,x,nom,json)=>{FIT[id]=c;DET[id]={activityId:id,activityName:nom||"Ville Course",metadataDTO:{fileFormat:{formatId:7},associatedCourseId:json||null},summaryDTO:{startTimeLocal:day(T-k)+"T12:05:09.0",duration:sec,distance:m,averageHR:a,maxHR:x,elevationGain:180.4}}};
  // Fichier FIT : définitions petit et gros boutiste, champ de développeur, horodatage compressé, entraînement puis parcours
  function fit(c){const u4=(v,le)=>{const a=[v>>>24,v>>>16&255,v>>>8&255,v&255];return le?a.reverse():a},b=[0x60,0,0,20,0,1,253,4,134,1,0,2,0,0,...u4(9,true),7,7,0x80,...u4(9,true),7,7,0x41,0,1,0,72,2,3,4,140,0,1,0,1,...u4(1806388073),5];if(c)b.push(1,...u4(c),6);
    return btoa(String.fromCharCode(14,32,0,0,...u4(b.length,true),46,70,73,84,0,0,...b,0,0))}
  const fin=async()=>{await wait(15);for(let i=0;i<300&&n("pcBusy");i++)await wait(10)},rows=()=>{const t0=n("foTab");n("foTab='parc';renderPcs()");const t=n("[...$('pc-in').querySelectorAll('.pc-r')].map(b=>b.innerText.replace(/\\s+/g,' ')).join('|')");n("foTab='"+t0+"';renderPcs()");return t},lk=()=>n("[...$('days').querySelectorAll('.go')].map(x=>(x.dataset.parc?x.dataset.parc+' '+x.getAttribute('aria-label'):x.getAttribute('aria-label'))).join('|')");
  A(900,0,71,4404.4,12400,145,170,"Midi au lac");A(901,1,null,3000,9000,140,160);A(910,30,71,4600,12400,150.4,172);A(911,80,71,4764,12400,153,174);A(912,60,72,2400,8100,null,null);
  n("show('weight')");await fin();ok("parcours : onglet Corps d'abord, Parcours vide sans séance associée, aucune lecture",n("!$('fo-tabs').hidden&&$('f-parc').hidden&&!$('fo-corps').hidden")&&/Aucun parcours dans tes séances/.test(n("$('pc-in').textContent"))&&!vus.length,vus);
  // Vraie validation : l'activité du jour est choisie puis enregistrée
  n("(()=>{const x=layout(home).findIndex((x,k)=>x&&!slotInfo(W[home],x).rest&&!isBike(home,x));window.S_=layout(home)[x];show('week');vw=home;renderWeek()})()");
  ACTS=[{activityId:900,startTimeLocal:n("dkey(dn(monday(home))+layout(home).indexOf(S_))")+" 12:05:09",duration:4404,distance:12400,activityType:{typeKey:"running"}}];n("gaLoad(true)");await wait(30);
  n("openSheet(S_)");ok("parcours : activité du jour choisie",n("gaPick")===900);n("$('sh-form').requestSubmit()");await fin();
  ok("parcours : validation, la sortie rejoint son parcours",J(JSON.parse(ls(kt)))===J({900:{c:71,n:"Midi au lac",d:day(T),h:"12:05",s:4404,m:12400,a:145,x:170,u:180,f:1,z:n("trips[900].z")}})&&n("trips[900].z")>50,ls(kt));
  ok("parcours : seule cette activité est lue, puis le fichier de la montre",vus.join()==="/activity-service/activity/900,/download-service/files/activity/900",vus);
  ok("parcours : lien au numéro du parcours sous Garmin Connect",lk()==="71 Parcours : Parcours 71|Activité Garmin"&&n("(([a,b])=>a.innerHTML!==b.innerHTML)([...document.querySelectorAll('#days .go svg')])"),lk());
  const kn="prepa74-noms-parcours-v1",ren=(c,t)=>{n("openParc("+c+");$('pc-ren').click()");n("$('ns-n').value="+J(t)+";$('ns-form').requestSubmit()")};
  n("openParc(71);$('pc-ren').click()");ok("parcours : renommer, numéro rappelé et champ vide",n("$('nsheet').open+$('ns-id').textContent+$('ns-n').value")==="trueParcours 71");n("$('ns-n').value='x';$('ns-no').click()");ok("parcours : renommage annulé",!n("$('nsheet').open")&&n("$('pc-h').textContent")==="Parcours 71");
  ok("parcours : lien vers sa page chez Garmin",n("$('pc-ga').href")==="https://connect.garmin.com/modern/course/71"&&n("$('pc-ga').textContent.trim()+$('pc-ren').nextElementSibling.id+($('pc-ga').offsetWidth===$('pc-ren').offsetWidth)")==="pc-gatrue");ren(71," Boucle <du> lac ");ok("parcours : nom saisi, lié au numéro",ls(kn)==='{"71":"Boucle <du> lac"}'&&n("$('pc-h').textContent")==="Boucle <du> lac"&&!n("$('nsheet').open"),ls(kn));
  n("show('week')");ok("parcours : lien au nom saisi",lk()==="71 Parcours : Boucle <du> lac|Activité Garmin",lk());
  ok("parcours : copié côté Android, nom saisi envoyé sur GitHub, pas les sorties",/Midi au lac/.test(nat)&&/Boucle <du> lac/.test(nat)&&/"pnames":\{"71":"Boucle <du> lac"\}/.test(n("JSON.stringify(state())"))&&n("stamps['pnames/71']")>0&&n("merge({plan:PLAN,updatedAt:0,stamps:{},...none()},state()).pnames[71]")==="Boucle <du> lac"&&!/Midi au lac|12400|"x":170/.test(n("JSON.stringify([state(),stamps])")));
  // Séances déjà associées avant cette version, dont une dans une ancienne semaine
  n("done[3]={mon:[77,12.4,0,910],wed:[79,12.4,0,911],fri:[40,8.1,0,912]};done[4]={mon:[50,9,0,901],wed:[50,9,0,999],tue:1};commit()");vus=[];n("show('weight');document.querySelector('[data-fo=parc]').click()");await fin();ok("forme : onglet Parcours seul affiché",n("!$('f-parc').hidden&&$('fo-corps').hidden&&document.querySelector('[data-fo=parc]').getAttribute('aria-selected')")==="true");
  ok("parcours : séances déjà associées ajoutées",/^Boucle <du> lac 3 sorties ›\|Parcours 72 1 sortie ›$/.test(rows()),rows());
  ok("parcours : activité sans parcours ou supprimée, pas dans la liste",n("pcTrips().length")===4&&n("trips[901].c+trips[999].c")===0);
  vus=[];n("show('week');show('weight')");await fin();ok("parcours : rien n'est relu ensuite",!vus.length,vus);
  n("foTab='parc';renderWeight();$('pc-in').querySelector('[data-c=\"71\"]').click()");const tb=()=>n("[...document.querySelectorAll('.pc-t tbody tr')].map(r=>[...r.cells].slice(1,5).map(c=>c.innerText).join(' ')).join('|')"),tx=()=>n("$('pc-c').innerText.replace(/\\s+/g,' ')");
  ok("parcours : allure, temps, FC moyenne et FC max, la plus récente d'abord",tb()==="5’55 1:13:24 145 170|6’11 1:16:40 150 172|6’24 1:19:24 153 174",tb());
  ok("parcours : moyenne simple de l'allure et de la FC, courbes",/6’10 ?\/km/.test(tx())&&/149 ?bpm/.test(tx())&&!/depuis/.test(tx())&&!n("$('pc-c').querySelectorAll('.fo-h span').length")&&n("$('pc-c').querySelectorAll('.w-plot .w-end').length")===6,tx());
  n("goBack()");await wait(120);ok("parcours : retour dans Forme, onglet Parcours gardé",n("view==='weight'&&!$('f-parc').hidden"));
  {const f0=n("JSON.stringify(flat(state()))");n("show('weight')");ok("forme : le menu ramène à Corps, courbes dessinées",n("$('f-parc').hidden&&!$('fo-corps').hidden")&&n("[...$('fo-in').querySelectorAll('.w-plot svg')].every(x=>x.innerHTML)")&&n("$('fo-in').innerText.length")>0);
  n("show('week');show('weight');document.querySelector('[data-fo=parc]').click();document.querySelector('[data-fo=corps]').click()");ok("forme : retour à Corps, courbes redessinées, saisies intactes",n("$('f-parc').hidden&&[...$('fo-in').querySelectorAll('.w-plot svg')].every(x=>x.innerHTML)")&&n("JSON.stringify(flat(state()))")===f0);
  const gl=(x,y,X,Y,k=1,q="#v-weight")=>{n(`(()=>{const v=document.querySelector("${q}"),T=(t,l,c)=>{const e=new Event(t,{bubbles:true});e.touches=l;e.changedTouches=c;v.dispatchEvent(e)},p=(x,y)=>({clientX:x,clientY:y}),a=p(${x},${y}),b=p(${X},${Y});T("touchstart",Array(${k}).fill(a),[a]);T("touchend",[],[b])})()`);return n("foTab")},w=n("innerWidth"),m=Math.round(w/2);
  const g=[gl(m+60,300,m-60,310),gl(m+60,300,m-60,310),gl(m-60,300,m+60,290),gl(m,300,m-30,300),gl(m+60,300,m-60,400),gl(w-5,300,m,300),gl(m+60,300,m-60,300,2),gl(m+60,300,m-60,300,1,"#fo-in .w-plot svg")].join();
  ok("forme : glisser change d'onglet, pas le défilement, ni les bords, ni deux doigts ; une courbe aussi",g==="parc,parc,corps,corps,corps,corps,corps,parc"&&n("JSON.stringify(flat(state()))")===f0,g);n("foTab='parc';renderWeight()");const dh=n("document.documentElement.scrollHeight+'/'+innerHeight");ok("forme : Parcours tient dans l'écran, sans défilement inutile",n("document.documentElement.scrollHeight<=innerHeight"),dh);n("foTab='corps';renderWeight()")}
  n("openParc(72)");ok("parcours : une seule sortie sans FC, allure seule, sans résumé sous le titre",tb()==="4’56 0:40:00 – –"&&n("$('pc-c').querySelectorAll('.w-plot .w-end').length")===1&&!/depuis|FC moyenne|NaN/.test(n("$('pc-c').querySelector('.w-box').innerText"))&&!/D\+|sortie/.test(n("document.querySelector('.pc-top').innerText")),[tb(),tx()]);
  n("show('week');$('days').querySelector('[data-parc]').click()");ok("parcours : le lien ouvre le parcours",n("view+pcCur+pcFrom")==="parc71Ma semaine");n("goBack()");await wait(120);ok("parcours : retour à la semaine",n("view")==="week");
  // Association retirée puis remise : la sortie suit la séance
  const d0=n("JSON.stringify(done[3])");n("done[3].mon=[77,12.4];commit();show('weight')");ok("parcours : association retirée, sortie retirée",/2 sorties/.test(rows()));n("done[3]=JSON.parse('"+d0+"');commit();renderWeight()");ok("parcours : association remise, sortie retrouvée sans relecture",/3 sorties/.test(rows()));
  n("apply(merge(state(),{app:'prepa74',plan:PLAN,updatedAt:Date.now()+9e6,weights:{},stamps:{}}));store()");const T0=ls(kt);ok("parcours : gardé après une synchronisation",Object.keys(JSON.parse(T0)).length===6);
  n("done[home][S_]=[50,9,0,901];trips[901].c=73;renderWeek()");ok("parcours : lien avec le numéro sans nom",lk()==="73 Parcours : Parcours 73|Activité Garmin",lk());n("done[home][S_]=[73,12.4,0,900];trips[901].c=0;renderWeek()");
  // Erreurs : rien de perdu, nouvel essai ensuite
  n("show('weight')");A(920,5,72,2300,8100,141,165);n("done[5]={mon:[38,8.1,0,920]};commit()");for(const [m,re] of [["reseau",/injoignable/],["http",/Trop de demandes/],["cle",/refusée/]]){MODE=m;n("pcLoad()");await fin();ok("parcours : "+m+", signalé, sorties gardées",re.test(n("$('pc-in').textContent"))&&ls(kt)===T0&&/3 sorties/.test(rows()))}
  MODE="ok";n("ga.ko=false;pcLoad()");await fin();ok("parcours : lu au nouvel essai",/Parcours 72 2 sorties/.test(rows())&&!n("pcErr"),rows());
  // Parcours ajouté après coup chez Garmin, noms refusés, application 1.7
  A(901,1,0,3000,9000,140,160,"Sortie d'essai",73);n("trips[901].d=day_".replace("day_","dkey(TD-1)"));n("pcLoad(true)");await fin();ok("parcours : ajouté depuis chez Garmin, numéro affiché sans nom",/Parcours 73 1 sortie/.test(rows())&&!n("pcErr"),rows());
  // Application 1.8 : pas de fichier, puis 1.9 : seul le fichier est lu
  NEUF=false;A(930,3,74,3600,10000,140,160);n("done[6]={mon:[60,10,0,930]};commit()");vus=[];n("pcLoad()");await fin();ok("parcours : application 1.8, mise à jour proposée",vus.join()==="/activity-service/activity/930"&&!/Parcours 74/.test(rows())&&!!n("$('pc-in').querySelector('.pc-up')"),vus);
  NEUF=true;FMODE="http";vus=[];n("pcLoad()");await fin();ok("parcours : fichier en erreur, signalé, à relire",/Erreur de Garmin \(500\)/.test(n("$('pc-in').textContent"))&&!n("trips[930].f"));
  FMODE="ok";vus=[];n("pcLoad()");await fin();ok("parcours : après la mise à jour, seul le fichier est lu",vus.join()==="/download-service/files/activity/930"&&/Parcours 74 1 sortie/.test(rows())&&!n("$('pc-in').querySelector('.pc-up')"),[vus,rows()]);
  A(902,4,0,3600,10000,140,160);A(903,4,0,3600,10000,140,160);n("done[6].wed=[60,10,0,902];done[6].fri=[60,10,0,903];commit();pcLoad()");await fin();vus=[];n("pcLoad()");await fin();ok("parcours : fichier absent ou illisible, pas relu sans cesse",!vus.length&&n("trips[902].f+trips[903].f+trips[902].c+trips[903].c")===2&&!n("pcErr"),vus);
  n("delete trips[930].z;trips[930].c=0");vus=[];n("pcLoad()");await fin();ok("parcours : fichier déjà lu par la version précédente, relu une fois",vus.join()==="/download-service/files/activity/930"&&n("trips[930].c")===74,vus);
  ren(74,"Essai");ren(74," ");ok("parcours : nom vidé, retour au numéro",n("$('pc-h').textContent")==="Parcours 74"&&ls(kn)==='{"71":"Boucle <du> lac"}',ls(kn));n("show('weight')");
  // Toucher une sortie ouvre sa semaine, même dans un plan terminé
  {const w0=async()=>wait(120),tap=g=>n("openParc(71);$('pc-c').querySelector('[data-g=\"'+"+g+"+'\"] button').click()"),st0=n("JSON.stringify(flat(state()))");
  tap(910);ok("sortie : ouvre sa semaine, sa séance visible, onglet Forme",n("view+vw+vr+from")==="one3baseweight"&&n("(r=>r.top>=0&&r.bottom<=innerHeight)($('days').querySelector('[data-src=mon]').getBoundingClientRect())"),n("view+vw+vr+from"));
  n("goBack()");await w0();ok("sortie : retour au parcours",n("view+pcCur")==="parc71",n("view+pcCur"));ok("sortie : regarder ne change aucune saisie",n("JSON.stringify(flat(state()))")===st0);
  n("show('weight');dropRun();startRun('trail-74','2028-01-03','sat')");const r2=n("vr"),f0=n("JSON.stringify(flat(state()))");
  n("show('weight')");ok("sortie : plan terminé, parcours toujours listé",/3 sorties/.test(rows()),rows());
  tap(910);ok("sortie : ouverte dans l'ancien plan, non modifiable",r2!=="base"&&n("view+vw+vr")==="one3base"&&n("LOCK")&&!n("$('run-bar').hidden")&&!n("document.querySelector('#days .check,#days .day-b')")&&n("!!$('days').querySelector('[data-src=mon] .go')"),n("view+vw+vr"));
  n("goBack()");await w0();ok("sortie : retour au parcours et au plan en cours",n("view+pcCur+vr")==="parc71"+r2&&!n("LOCK")&&n("$('run-bar').hidden"),n("view+pcCur+vr"));
  ok("sortie : aucun plan modifié",n("JSON.stringify(flat(state()))")===f0)}
  const T1=ls(kt),f1=ls("prepa74-faites-v1");n("show('garmin');$('ga-stop').click();show('weight')");ok("parcours : déconnexion, rien de perdu",n("$('f-parc').hidden&&$('fo-tabs').hidden&&!$('fo-corps').hidden")&&ls(kt)===T1&&ls("prepa74-faites-v1")===f1);
  window.GC=true;n=await app("gar.html");n("sync.run=()=>{}");ok("parcours : gardé à la réouverture",n("JSON.stringify(trips)")===T1&&n("pnames[71]")==="Boucle <du> lac");
  localStorage.setItem("prepa74-parcours",'{"l":[],"q":[]}');n=await app("gar.html");n("sync.run=()=>{}");ok("parcours : copie de la première version effacée",ls("prepa74-parcours")===null&&ls(kt)===T1);
  window.NATIF.ecrire=()=>true;delete window.NATIF.garminPermis;window.NATIF.garminLire=()=>{};localStorage.clear();
  }

  // Réglages : deux accordéons, rappel du poids déplacé avec son réglage
  {
  let rm=[];window.NATIF={...window.NATIF,rappel:()=>"1|06:40",reglerRappel(a,h){rm.push(a+h)}};n=await app("gar.html");n("sync.run=()=>{}");n("show('set')");
  ok("réglages : Entraînement, Notifications et Connexion, fermés",n("[...document.querySelectorAll('#v-set .fold')].map(f=>f.querySelector('summary').textContent+f.open).join()")==="Entraînementfalse,Notificationsfalse,Connexionfalse");
  ok("réglages : rappel du poids déjà réglé, gardé",n("$('rem-h').value+$('rem-on').getAttribute('aria-checked')+$('set-kg').hidden")==="06:40truefalse"&&!rm.length&&!n("$('v-weight').querySelector('input[type=time]')"),rm);
  n("$('rem-h').value='07:15';$('rem-h').dispatchEvent(new Event('change'));$('rem-on').click()");ok("réglages : heure changée puis rappel coupé",rm.join()==="true07:15,false07:15",rm);
  ok("applications d'avant : mise à jour proposée",n("$('set-apk').hidden")===false);
  ok("rappel : avec la 1.5, une seule heure",n("$('rem-t').hidden&&getComputedStyle($('rem-t')).display==='none'"));
  let jr=null,r2=[];localStorage.clear();window.NATIF={...window.NATIF,rappelTele:()=>"06:40",reglerRappels(...a){r2.push(a.join())},joursTele(x){jr=x}};n=await app("gar.html");n("sync.run=()=>{}");
  ok("rappel : l'heure réglée sert aux deux au départ",n("$('rem-ht').value+$('rem-h').value")==="06:4006:40"&&!r2.length&&jr===n("W.flatMap((w,i)=>[0,1,2,3,4,5,...weFixed(i)?[6]:[]].map(k=>dn(monday(i))+k)).filter(x=>x>=TD).map(dkey).join()"),[jr,r2]);
  n("$('rem-ht').value='07:45';$('rem-ht').dispatchEvent(new Event('change'))");ok("rappel : deux heures enregistrées",r2.join("|")==="true,06:40,07:45",r2);
  const D2=n("[1,3].map(k=>dkey(dn(monday(2))+k)).join()");n("vw=2;renderWeek();['mon','wed','fri','sat'].forEach(d=>$('site-b').querySelector('[data-site='+d+']').click())");const [sa,sb]=n("[2,3].map(i=>dkey(dn(monday(i)))).join()").split(","),S2=()=>{const a=sa,b=sb;return jr.split(",").filter(d=>d>=a&&d<b).join()};
  ok("rappel : jours d'entraînement transmis dès le choix",S2()===D2,[jr,D2]);
  n("$('site-b').querySelector('[data-site=tue]').click()");ok("rappel : jour retiré",S2()===D2.split(",")[1],jr);
  n("tt[0]=['mon'];tt[1]=[];commit()");ok("rappel : jours passés ignorés",jr.split(",").every(d=>d>=n("dkey(TD)")),jr);
  n("delete tt[0];delete tt[1];commit()");jr=null;n=await app("gar.html");n("sync.run=()=>{}");ok("rappel : jours retransmis à l'ouverture",S2()===D2.split(",")[1],jr);
  n("PREVIEW||use('plan:trail-74');sendTele()");ok("rappel : consulter un autre plan ne change rien",S2()===D2.split(",")[1],jr);localStorage.clear();
  n=await app("new.html");n("sync.run=()=>{};show('set')");ok("réglages : sans l'application, hydratation seule",n("$('set-kg').hidden")===true&&n("!!$('set-eau').innerHTML"));
  }

  // Application 1.10 : plusieurs rappels de forme, comme pour l'eau
  {let FO="1|06:45,07:50",fr=[];localStorage.clear();const N0=window.NATIF;window.NATIF={...N0,forme:()=>FO,reglerForme(a,h){fr.push(a+" "+h);FO=(a?1:0)+"|"+h}};n=await app("gar.html");n("sync.run=()=>{};show('set')");
  const hs=()=>n("[...$('set-fo').querySelectorAll('input')].map(x=>x.value).join()"),ea=n("[...$('set-eau').querySelectorAll('input')].map(x=>x.value).join()");
  ok("forme : les deux heures déjà réglées reprises",hs()==="06:45,07:50"&&!fr.length&&n("$('rem-old').hidden&&!$('set-kg').hidden"),[hs(),fr]);
  n("$('fo-add').click()");ok("forme : heure ajoutée",hs()==="06:45,07:50,09:50"&&fr.at(-1)==="true 06:45,07:50,09:50",[hs(),fr]);
  n("$('fo-2').value='05:30';$('fo-2').dispatchEvent(new Event('change',{bubbles:true}))");ok("forme : heure changée, remise dans l'ordre",hs()==="05:30,06:45,07:50",hs());
  n("$('set-fo').querySelector('[data-x=\"1\"]').click()");ok("forme : heure retirée",hs()==="05:30,07:50",hs());
  n("$('fo-on').click()");ok("forme : rappels coupés, heures gardées",fr.at(-1)==="false 05:30,07:50"&&n("$('fo-on').getAttribute('aria-checked')")==="false"&&hs()==="05:30,07:50",fr);
  ok("forme : les rappels d'eau ne bougent pas",n("[...$('set-eau').querySelectorAll('input')].map(x=>x.value).join()")===ea&&ea.split(",").length===4,ea);
  n("$('eau-add').click()");ok("eau : heure ajoutée, forme inchangée",n("eau().h.length")===5&&hs()==="05:30,07:50");
  n("tt[3]=['tue'];commit()");ok("forme : indépendant des jours d'entraînement",FO==="0|05:30,07:50");
  ok("application 1.10 : pas de mise à jour proposée",n("$('set-apk').hidden")===true&&n("APK").endsWith("/android-1.10/on-track.apk"));
  FO="1|";n("renderSet();$('fo-add').click()");ok("forme : première heure ajoutée à une liste vide",hs()==="09:00",hs());window.NATIF=N0}

  // Jours d'entraînement
  {  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");
  const J5="mon,tue,wed,thu,fri,sat",ps=id=>n("[...$('"+id+"').querySelectorAll('[aria-pressed=true]')].map(b=>b.dataset.site).join()"),cl=(id,d)=>n("$('"+id+"').querySelector('[data-site="+d+"]').click()");
  n("tt={0:['mon','tue','fri','thu'],1:['mon','tue','fri'],2:[]};vw=1;renderWeek()");ok("jours : anciens choix repris, mercredi coché",ps("site-b")==="mon,tue,wed,fri,sat"&&n("daysOf(0).join()")===J5&&n("daysOf(2).join()")===J5,ps("site-b"));
  ok("jours : EF 1 h le mercredi dès qu'il est coché",n(`(()=>{let b=0;for(let i=0;i<W.length;i++)for(let m=0;m<32;m++){const a=WD.filter((d,k)=>m>>k&1);if(!a.includes("wed"))continue;tt={[i]:a};if(baseLayout(i)[2]!=="wed")b++}return b})()`)===0);
  const ch=n(`(()=>{const e=[],seen={};for(let i=0;i<W.length;i++)for(let m=1;m<128;m++){const a=DAYS.filter((d,k)=>m>>k&1);tt={[i]:encDays(a)};swaps={};
    const fx=weFixed(i),D=daysOf(i),l=baseLayout(i),f=l.filter(Boolean),run=x=>x&&x!=="mon"&&!effSlot(W[i],i,x).rest;
    if(!fx&&D.join()!==a.join())e.push(["relu",i,a.join(),D]);
    if(fx&&(l[5]!=="sat"||l[6]!=="sun"))e.push(["week-end fixe",i,a.join(),l]);
    const only=a.join()==="wed";
    if(l.length!==7||new Set(f).size!==f.length||!f.includes(longSrc(W[i]))&&!only||rday(W[i])&&!f.includes(rday(W[i])))e.push(["perdue",i,a.join(),l]);
    if(a.includes("wed")&&l[2]!=="wed")e.push(["mercredi",i,a.join(),l]);
    DAYS.forEach((d,k)=>{if(l[k]&&!D.includes(d)&&!slotInfo(W[i],l[k]).rest)e.push(["jour non coché",i,a.join(),l])});
    if(!fx&&a.includes("sun")&&!a.includes("sat")&&!only&&l[6]!=="sat")e.push(["longue pas dimanche",i,a.join(),l]);
    if(!fx&&(!a.includes("wed")||!a.includes("sat")))for(let k=0;k<5;k++)if(run(l[k])&&run(l[k+1])&&run(l[k+2]))e.push(["3 courses",i,a.join(),l]);
    vw=i;renderWeek();if(/undefined|NaN|null/.test($("days").textContent+$("site-tip").textContent))e.push(["texte",i,a.join()])}
    tt={};vw=0;return JSON.stringify([e.length,e.slice(0,6)])})()`);ok("jours : les 127 choix sur 27 semaines, sans séance hors des jours cochés",JSON.parse(ch)[0]===0,ch);
  n("tt={};swaps={};done={};mods={};vw=4;renderWeek()");cl("site-b","sat");cl("site-b","sun");ok("jours : samedi décoché, sortie longue le dimanche",n("layout(4)[6]")==="sat"&&n("layout(4)[5]")===null&&n("$('days').textContent").includes("DIM"));
  n("vw=10;renderWeek()");ok("jours : week-end choc non modifiable",n("$('site-b').querySelectorAll(':disabled').length")===2&&ps("site-b").endsWith("sat,sun"));
  n("tt={};swaps={};done={};mods={};vw=2;commit();renderWeek()");cl("site-b","wed");ok("jours : mercredi décoché, séances déplacées",ps("site-b")==="mon,tue,thu,fri,sat"&&n("layout(2)[2]")===null&&n("layout(2).includes('wed')"),n("String(layout(2))"));
  n=await app("new.html");n("sync.run=()=>{};vw=2;renderWeek()");ok("jours : mercredi décoché gardé après fermeture",ps("site-b")==="mon,tue,thu,fri,sat");
  ok("jours : mercredi décoché gardé sur GitHub",n("merge(JSON.parse(JSON.stringify(state())),{plan:PLAN}).tt[2].includes('-wed')"));
  cl("site-b","wed");ok("jours : mercredi recoché",n("layout(2)[2]")==="wed"&&ps("site-b")===J5);
  n("tt[2]=['mon','-wed','-sat','-sun'];vw=2;renderWeek()");cl("site-b","mon");ok("jours : au moins un jour reste coché",ps("site-b")==="mon");
  // Par défaut : semaines à venir seulement
  n("tt={3:['tue','thu']};swaps={};commit();show('set')");ok("réglages : cinq jours cochés au départ",ps("set-days")===J5);
  const av=n("JSON.stringify(W.map((w,i)=>layout(i)))"),c0=n("cur");cl("set-days","fri");cl("set-days","wed");
  const ap=n("JSON.stringify(W.map((w,i)=>daysOf(i).join()))");ok("réglages : repris par chaque nouvelle semaine",ps("set-days")==="mon,tue,thu,sat"&&JSON.parse(ap).every((d,i)=>d.replace(/,sun$/,"")===(i===3?"tue,wed,thu,sat":i<=c0?J5:"mon,tue,thu,sat")),ap);
  ok("réglages : semaines commencées inchangées",JSON.parse(av).slice(0,c0+1).join("|")===JSON.parse(n("JSON.stringify(W.map((w,i)=>layout(i)))")).slice(0,c0+1).join("|"));
  n=await app("new.html");n("sync.run=()=>{};show('set')");ok("réglages : jours par défaut gardés après fermeture",ps("set-days")==="mon,tue,thu,sat"&&n("daysOf(20).join()")==="mon,tue,thu,sat");
  ok("réglages : jours par défaut envoyés sur GitHub",n("Object.keys(state().prefs.days).length")===1&&n("!!stamps['prefs/days']"));
  n("prefs.days={...prefs.days,[dkey(dn(monday(12)))]:['fri','-wed','-sun']};commit()");ok("réglages : un changement plus tard laisse les semaines d'avant",n("daysOf(9).join()+'|'+daysOf(12).join()")==="mon,tue,thu,sat|fri,sat");
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");}

  ok("vélo : 45 min toutes les semaines",n("W.every(w=>/^Vélo 45'/.test(cells(w).mon))&&workouts(4,'mon')[0].name")==="Vélo 45 min",n("workouts(4,'mon')[0].name"));
  // 27 semaines : même affichage que la version en ligne, pour chaque ancien choix de jours
  const dump=`(()=>{const out=[];for(let m=0;m<16;m++){tt={};swaps={};done={};mods={};for(let i=0;i<W.length;i++)tt[i]=SITES.filter((d,k)=>m>>k&1);for(vw=0;vw<W.length;vw++){renderWeek();out.push(["wk-phase","wk-name","wk-dates","wk-type","site-tip","days"].map(x=>$(x).innerText||$(x).textContent).join("|"))}}renderPlan();document.querySelectorAll('#plan-list .pw-c,#plan-list .ws,#plan-list .wcs').forEach(e=>e.remove());drawChart();out.push($("plan-list").textContent,$("chart").textContent,[...$("chart").querySelectorAll("rect")].map(e=>e.getAttribute("height")+e.getAttribute("class")).join(),[...document.querySelectorAll(".race-row")].map(e=>e.textContent.replace(/\s+/g," ").trim()).join("|"));return JSON.stringify(out)})()`;
  localStorage.clear();o=await app("old.html");const Y=x=>x.replace(/\s(L|M|Me|J|V|S|D)(?=\s(LUN|MAR|MER|JEU|VEN|SAM|DIM)\s|$)/g,"").replace(/Vélo 1.h/g,"Vélo 45'").replace(/FRACTIONNÉ(?=( · RENFO)?\s+\d+×Côte)/gi,"CÔTES").replace(/QUALITÉ · CÔTES/gi,"CÔTES").replace(/EF · ENDURANCE/gi,"EF").replace(/QUALITÉ · (CÔTES|VMA|FARTLEK|FRACTIONNÉ)/gi,"FRACTIONNÉ").replace(/(EF|VÉLO|FRACTIONNÉ|ACTIVATION) \+ RENFO(?! \d)/g,"$1 · RENFO").replace(/VMA : /g,"").replace(/1.000 m/g,"1000").replace(/All\. 21k/g,"All. Semi").replace(/All\. tempo/g,"All. Tempo").replace(/Côtes (\d+)×500 m/g,"$1×Côte").replace(/(dont \d×3' All\. Semi)(?! r)/g,"$1 r2'").replace(/ 202\d/g,"").replace(/Prochain|En cours/g,"").replace(/ · RENFO\n(.*) \+ RENFO (\d+')/gi,"\nRenfo\n$2@$1").replace(/\nRenfo\n(\d+')@(.*)/g,"\n$2\nRenfo\n$1").replace(/\nVélo (?=\d+')/gi,"\n"),A=JSON.parse(o(dump)).map(Y);localStorage.clear();n=await app("new.html");const B=JSON.parse(n(dump)).map(Y);
  const df=A.findIndex((x,i)=>String(x).toLowerCase()!==String(B[i]).toLowerCase());ok("27 semaines, profil et objectifs identiques à la version en ligne",df<0&&A.length===B.length&&A.length>400,df<0?[A.length,B.length]:[df,A[df],B[df]]);
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");

  // Course et renfo séparés ; séances ajoutées à la volée
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");{
  const S=i=>n("JSON.stringify(stats("+i+"))"),it=i=>n("dayItems("+i+").map(x=>x.join('+')).join()"),q=s=>n("document.querySelector(\""+s+"\")"),go=async s=>{n("openSheet('"+s+"')");await wait(60);n("$('sh-form').requestSubmit()")};
  // Renfo enregistré avec la course par une version précédente
  n("done={0:{thu:[79,12.9,47,900],mon:[45,15.5,0,901]}};swaps={0:['thu','mon','wed','tue',null,'sat','sun']};commit();vw=0;renderWeek()");
  const a0=n("JSON.stringify(done)");
  ok("séparation : ancien renfo affiché à part, avec sa durée",it(0).startsWith("thu+renfo,mon")&&q("#days [data-src=renfo] .res").textContent==="47'"&&q("#days [data-src=renfo] .check").getAttribute("aria-pressed")==="true"&&q("#days [data-src=thu] .res").textContent==="1 h 1912.9 km",it(0));
  ok("séparation : afficher ne modifie rien",n("JSON.stringify(done)")===a0);
  ok("séparation : mêmes totaux",(t=>t.run.min===79&&t.renfo.min===47&&t.renfo.done===1&&t.renfo.total===1&&t.bike.min===45)(JSON.parse(S(0))),S(0));
  n("setDone('thu',null)");ok("séparation : annuler la course garde le renfo",n("rfMin(0)")===47&&!n("isDone(0,'thu')")&&n("rfDay(0)")===0,n("JSON.stringify(done)"));
  n("done="+a0+";commit();setDone('renfo',null)");ok("séparation : annuler le renfo garde la course et son activité",n("JSON.stringify(done[0].thu)")==="[79,12.9,0,900]"&&!n("rfMin(0)"),n("JSON.stringify(done)"));
  n("done={};swaps={};commit();vw=1;renderWeek()");await go("renfo");ok("renfo : validé seul, sans distance",n("rfMin(1)")===30&&!n("isDone(1,renfoSrc(1))")&&n("document.querySelector('#sh-form .wheels').children[1].hidden"),n("JSON.stringify(done)"));
  await go(n("renfoSrc(1)"));ok("course : validée à part, la distance revient",n("rfMin(1)")===30&&n("isDone(1,renfoSrc(1))")&&!n("document.querySelector('#sh-form .wheels').children[1].hidden"));
  n("closePlayer?.()");
  // Changer le jour de la course emmène le renfo
  n("done={};swaps={};commit();vw=1;renderWeek()");const j0=n("rfDay(1)");n("swapDays("+j0+",(layout(1).indexOf(null)+7)%7)");ok("séparation : le renfo suit la course déplacée",n("rfDay(1)")!==j0&&n("rfDay(1)===layout(1).indexOf(renfoSrc(1))"));n("swaps={};commit();renderWeek()");
  // Ajout
  const cx=s=>{const b=q("#xa-in "+s);b.click()},send=async()=>{n("$('xa-form').requestSubmit()");await wait(20)},st0=S(1),l0=n("String(layout(1))");
  n("$('x-add').click()");ok("ajout : trois activités, quatre types, sept jours",n("$('xasheet').open&&document.querySelectorAll('#xa-in .xa-k button').length+''+document.querySelectorAll('#xa-in .xa-r button').length+document.querySelectorAll('#xa-in .xa-d button').length")==="347");
  cx("[data-t=frac]");cx("[data-d='2']");ok("ajout : pas de repos avec une seule série",!q("#xa-in [data-s=R]"));cx("[data-u=s]");cx("[data-s=S][data-by='1']");cx("[data-s=p][data-by='1']");
  ok("ajout : résumé 2×(6×5')",q("#xa-in .xa-n").textContent==="2×(6×5') All. Semi r1'30 R4'",q("#xa-in .xa-n").textContent);await send();
  const id=n("xList(1)[0]");ok("ajout : dans la semaine, le reste ne bouge pas",n("dayItems(1)[2].includes('"+id+"')")&&n("String(layout(1))")===l0&&JSON.parse(S(1)).run.total===JSON.parse(st0).run.total+1);
  const wo=n("workouts(1,'"+id+"')[0].text");ok("ajout : séries envoyées à la montre",(wo.match(/^5x$/gm)||[]).length===2&&(wo.match(/Repos 4m/g)||[]).length===1&&(wo.match(/ 5m.* intensity=interval/g)||[]).length===4&&(wo.match(/Récup 1m30s/g)||[]).length===2,wo);
  q("[data-src="+id+"] .d-head").click();ok("ajout : réouverte avec ses réglages",n("$('xa-t').textContent")==="Modifier la séance"&&q("#xa-in .xa-n").textContent.startsWith("2×(6×5')"));cx("[data-d='4']");await send();ok("ajout : jour modifié, une seule séance",n("xList(1).length")===1&&n("dayItems(1)[4].includes('"+id+"')"));
  await go(id);ok("ajout : validée, ni supprimable ni modifiable",n("isDone(1,'"+id+"')")&&!q("[data-src="+id+"] .x-del")&&q("[data-src="+id+"] .d-head").disabled&&JSON.parse(S(1)).run.done===1);
  for(const [g,box] of [["bike","bike"],["renfo","renfo"]]){const b=JSON.parse(S(1))[box];n("$('x-add').click()");cx("[data-g="+g+"]");await send();const z=n("xList(1).find(x=>xOf(1,x).t==='"+g+"')");await go(z);const c=JSON.parse(S(1))[box];ok("ajout : "+g+" compté",c.total===b.total+1&&c.done===b.done+1&&c.min>b.min,[b,c])}
  n("$('x-add').click()");cx("[data-t=cote]");await send();const co=n("xList(1).find(x=>xOf(1,x).t==='cote')");ok("ajout : côtes à la montre",/^6x$/m.test(n("workouts(1,'"+co+"')[0].text")));
  const d1=ls("prepa74-mods-v1"),d2=ls("prepa74-faites-v1"),all=n("JSON.stringify(state())");n=await app("new.html");n("sync.run=()=>{}");ok("ajout : gardé après fermeture",ls("prepa74-mods-v1")===d1&&ls("prepa74-faites-v1")===d2&&n("xList(1).length")===4);
  ok("ajout : retrouvé sur un téléphone neuf",n("JSON.stringify(merge({plan:PLAN,updatedAt:0,stamps:{},...none()},"+all+").mods[1])")===J(JSON.parse(all).mods[1]));
  n("vw=1;renderWeek()");q("[data-src="+co+"] .x-del").click();ok("ajout : supprimée, et pas rétablie par l'autre téléphone",n("xList(1).length")===3&&!n("'"+co+"' in merge(state(),"+all+").mods[1]")&&n("xList(1).every(x=>isDone(1,x))"));
  n("$('site-b').querySelector('[data-site=tue]').click()");ok("ajout : gardé quand les jours changent",n("xList(1).length")===3);
  ok("sans séance ajoutée en lecture seule",n("(()=>{LOCK=true;renderWeek();const r=$('x-add').hidden&&!document.querySelector('.x-del');LOCK=false;renderWeek();return r})()"))}
  localStorage.clear();n=await app("new.html");n("sync.run=()=>{}");

  // Deuxième fenêtre ouverte
  const f2=document.createElement("iframe");f2.src="new.html";document.body.append(f2);await new Promise(r=>f2.onload=r);
  f2.contentWindow.eval("sync.run=()=>{};updatedAt+=1;weights['2027-01-02']=70.8;Date.now=()=>"+(T+2e9)+";commit()");await wait(300);
  n("weights['2027-01-03']=70.7;commit()");
  const wv=JSON.parse(ls("prepa74-poids-v1"));ok("deux fenêtres ouvertes : rien d'écrasé",wv["2027-01-02"]&&wv["2027-01-03"],wv);
}catch(e){R.push([false,"erreur : "+e.stack])}
await fetch("/fin",{method:"POST",body:J(R)})})();
</script>"""
res=[];end=threading.Event()
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        p=self.path.split("?")[0]
        b={"/":HARNESS.encode(),"/old.html":OLD,"/new.html":NEW,"/gar.html":NEW.replace(b"<head>",b"<head><script>window.Natif=parent.NATIF</script>",1) if b"<head>" in NEW else b"<script>window.Natif=parent.NATIF</script>"+NEW,"/vide.html":b"<title>v</title>"}.get(p)
        self.send_response(200 if b else 404);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers();self.wfile.write(b or b"")
    def do_POST(self):
        res.extend(json.loads(self.rfile.read(int(self.headers["Content-Length"]))));self.send_response(200);self.end_headers();end.set()
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    p=subprocess.Popen([CHROME,"--headless","--disable-gpu","--no-first-run","--user-data-dir="+d,"--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1","--remote-debugging-port=0",f"http://127.0.0.1:{srv.server_port}/"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    end.wait(70);p.terminate();p.wait(10)
for good,name,*x in res: print("ok   " if good else "ÉCHEC",name,"" if good else json.dumps(x,ensure_ascii=False)[:600])
bad=not res or any(not r[0] for r in res)
print("ÉCHEC" if bad else f"{len(res)} contrôles réussis");sys.exit(bad)
