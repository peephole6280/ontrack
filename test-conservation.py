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
    if(String([...layout(i)].filter(Boolean).sort())!==String([...b].filter(Boolean).sort())||layout(i).length!==7)bad++;b.forEach((x,k)=>{if(x&&slotInfo(W[i],x).race&&layout(i)[k]!==x)bad++})}({tt,swaps}=keep);return bad})()`)===0);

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
  n(`fetch=async(u,o={})=>{const P=parent,R=(s,j)=>({ok:s<300,status:s,json:async()=>j});
    if(P.mode==="net")throw new TypeError("x");if(P.mode==="401")return R(401);
    if(o.method==="PUT"){const b=JSON.parse(o.body);if(P.mode==="403")return R(403);if(b.branch!=="donnees")return R(500);
      if(P.race){P.gist=P.race;P.race=null;P.ver++}
      if((b.sha||0)!==(P.gist==null?0:P.ver))return R(409);P.gist=atob(b.content);P.ver++;P.puts++;return R(200,{})}
    return P.gist==null?R(404):R(200,{sha:P.ver,content:btoa(P.gist).replace(/(.{60})/g,"$1\\n")})}`);
  const T=Date.now();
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
        b={"/":HARNESS.encode(),"/old.html":OLD,"/new.html":NEW,"/vide.html":b"<title>v</title>"}.get(p)
        self.send_response(200 if b else 404);self.send_header("Content-Type","text/html; charset=utf-8");self.end_headers();self.wfile.write(b or b"")
    def do_POST(self):
        res.extend(json.loads(self.rfile.read(int(self.headers["Content-Length"]))));self.send_response(200);self.end_headers();end.set()
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(("127.0.0.1",0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
    p=subprocess.Popen([CHROME,"--headless","--disable-gpu","--no-first-run","--user-data-dir="+d,"--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1","--remote-debugging-port=0",f"http://127.0.0.1:{srv.server_port}/"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    end.wait(50);p.terminate();p.wait(10)
for good,name,*x in res: print("ok   " if good else "ÉCHEC",name,"" if good else json.dumps(x,ensure_ascii=False)[:600])
bad=not res or any(not r[0] for r in res)
print("ÉCHEC" if bad else f"{len(res)} contrôles réussis");sys.exit(bad)
