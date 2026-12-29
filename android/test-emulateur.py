"""Essai de l'app sur un téléphone simulé : saisie, copie Android, reprise, sauvegarde/restauration, rappel, bouton retour."""
import datetime,functools,http.server,json,os,re,subprocess,sys,threading,time,urllib.request,websocket, io, struct, zipfile
PKG="io.github.arnaudlerouge.prepatrail";APK="android/app/build/outputs/apk/debug/app-debug.apk"
os.makedirs("essai",exist_ok=True)
# Faux Garmin : une clé valable, un jeton qui peut être annulé, deux activités du jour
import base64
G={"jetons":0,"annule":False,"vus":[]}
def b64(o):return base64.urlsafe_b64encode(json.dumps(o).encode()).decode().rstrip("=")
class H(http.server.SimpleHTTPRequestHandler):
    def rep(self,code,corps):
        self.send_response(code);self.send_header("Content-Length",str(len(corps)));self.end_headers();self.wfile.write(corps)
    def do_POST(self):
        G["vus"].append(self.path)
        if self.headers.get("Authorization")!="ApiKey cle-essai":return self.rep(401,b"{}")
        G["jetons"]+=1;G["annule"]=False;self.rep(200,f"{b64({'alg':'x'})}.{b64({'exp':int(time.time())+86400,'n':G['jetons']})}.s\n".encode())
    def do_GET(self):
        if not re.match(r"/[a-z]+-service/",self.path):return super().do_GET()
        G["vus"].append(self.path)
        if G["annule"] or not self.headers.get("Authorization","").startswith("Bearer ey"):return self.rep(401,b"{}")
        d=[datetime.date.fromisoformat(x) for x in re.findall(r"\d{4}-\d\d-\d\d",self.path)]
        if "maxmet" in self.path:return self.rep(200,json.dumps([{"generic":{"calendarDate":str(d[0]),"vo2MaxPreciseValue":50.6,"vo2MaxValue":51}}]).encode())
        if "dailysummaries" in self.path:return self.rep(200,json.dumps([{"calendarDate":str(d[0]+datetime.timedelta(k)),"restingHeartRate":49+k%4} for k in range((d[1]-d[0]).days+1)]).encode())
        if self.path=="/download-service/files/activity/19000000001":
            corps=b"\x40\0\0"+struct.pack("<H",72)+b"\2\3\4\x8c\0\1\0"+b"\0"+struct.pack("<IB",55,5)+b"\0"+struct.pack("<IB",71,6);z=io.BytesIO()
            with zipfile.ZipFile(z,"w",zipfile.ZIP_DEFLATED) as f:f.writestr("19000000001_ACTIVITY.fit",struct.pack("<BBHI4sH",14,32,0,len(corps),b".FIT",0)+corps+b"\0\0")
            return self.rep(200,z.getvalue())
        if self.path=="/activity-service/activity/19000000001":return self.rep(200,json.dumps({"activityId":19000000001,"activityName":"Midi","metadataDTO":{"associatedCourseId":None},"summaryDTO":{"startTimeLocal":datetime.date.today().isoformat()+"T07:12:09.0","distance":9412.3,"duration":3722.5,"averageHR":146,"maxHR":169,"elevationGain":80}}).encode())
        if "endDate=" not in self.path:return self.rep(404,b"{}")
        j=self.path.split("endDate=")[1]
        self.rep(200,json.dumps([{"activityId":19000000001,"startTimeLocal":j+" 07:12:09","distance":9412.3,"duration":3722.5,"activityType":{"typeKey":"running"}},{"activityId":19000000002,"startTimeLocal":j+" 18:05:00","distance":15200,"duration":2700,"activityType":{"typeKey":"cycling"}}]).encode())
    def log_message(self,*a):pass
threading.Thread(target=http.server.ThreadingHTTPServer(("0.0.0.0",8000),H).serve_forever,daemon=True).start()
def adb(*a,ok=True):
    r=subprocess.run(["adb",*a],capture_output=True,text=True,errors="replace",timeout=120)
    if ok and r.returncode:raise RuntimeError(f"adb {a}: {r.stdout}{r.stderr}")
    return r.stdout.strip()
sh=lambda c,ok=True:adb("shell",c,ok=ok)
fails=[]
def check(n,c,x=""):
    print("ok   " if c else "ÉCHEC",n,"" if c else x,flush=True)
    if not c:fails.append(n)
def shot(n):
    with open(f"essai/{n}.png","wb") as f:f.write(subprocess.run(["adb","exec-out","screencap","-p"],capture_output=True).stdout)
def js(code):
    global ws
    ws.send(json.dumps({"id":1,"method":"Runtime.evaluate","params":{"expression":code,"returnByValue":True,"awaitPromise":True}}))
    while True:
        m=json.loads(ws.recv())
        if m.get("id")==1:
            r=m["result"]
            if "exceptionDetails" in r:raise RuntimeError(code+" : "+json.dumps(r["exceptionDetails"])[:500])
            return r["result"].get("value")
def start():
    global ws
    sh(f"am start -W -n {PKG}/.Ecran")
    for _ in range(60):
        try:
            pid=sh(f"pidof {PKG}",ok=False)
            if not pid: # fermée avec les services Google du téléphone simulé : on relance. Un plantage de l'app, lui, reste un échec
                morts=[l for l in sh("logcat -d -b events",ok=False).splitlines() if "am_kill" in l and PKG in l]
                if not morts or "depends on provider com.google.android.gms" not in morts[-1]:raise RuntimeError("app fermée")
                print("note  app fermée avec les services Google, relancée",flush=True);sh("logcat -c -b events",ok=False);time.sleep(5);sh(f"am start -W -n {PKG}/.Ecran");pid=sh(f"pidof {PKG}")
            adb("forward","tcp:9222",f"localabstract:webview_devtools_remote_{pid}")
            t=[x for x in json.load(urllib.request.urlopen("http://127.0.0.1:9222/json",timeout=3)) if x["type"]=="page"][0]
            ws=websocket.create_connection(t["webSocketDebuggerUrl"].replace("localhost","127.0.0.1"),suppress_origin=True,timeout=20)
            if js("typeof weights==='object'&&document.readyState==='complete'"):return
        except Exception as e:err=e
        time.sleep(1)
    shot("echec-demarrage");raise RuntimeError(f"démarrage : {err}")
def devant():
    """Le téléphone simulé laisse parfois la main à l'écran d'accueil alors que l'app est affichée : les touches ne lui arrivent plus."""
    for k in range(6):
        f=sh("dumpsys window | grep mCurrentFocus",ok=False)
        if PKG in f:return
        print("note  app sans la main :",f,flush=True)
        if k:sh("input keyevent 3");time.sleep(2)
        sh(f"am start -W -n {PKG}/.Ecran");time.sleep(3)
def back():
    sh("input keyevent 4");time.sleep(1)
adb("wait-for-device");adb("root",ok=False);time.sleep(3);adb("wait-for-device")
today=sh("date +%Y-%m-%d");sh("logcat -G 16M",ok=False)
sh("settings put global hide_error_dialogs 1") # sinon un plantage de l'écran d'accueil simulé couvre l'app
# Après l'allumage, les services Google redémarrent et ferment les apps qui en dépendent (raison « DEPENDENCY DIED ») : on attend 60 s sans redémarrage
t0=t=time.time();gms=None
while time.time()-t<60 and time.time()-t0<300:
    p=sh("pidof com.google.android.gms.persistent",ok=False)
    if p!=gms or not p:gms=p;t=time.time()
    time.sleep(3)
print(f"système stable après {time.time()-t0:.0f} s",flush=True)
try:
    adb("install","-r",APK);sh(f"pm grant {PKG} android.permission.POST_NOTIFICATIONS");start()
    check("lien avec Android présent",js("!!NAT"));shot("1-semaine")
    js("show('weight');openWeight(TD)");time.sleep(1);js("colSet($('w-kg'),42);colSet($('w-hg'),4)");time.sleep(.5);shot("2-saisie")
    js("$('ws-form').requestSubmit()");js("vw=0;setDone('wed',[60,9.5])");time.sleep(1);shot("3-poids")
    js("scrollTo(0,9999)");time.sleep(1);shot("4-rappel")
    saved=sh(f"run-as {PKG} cat shared_prefs/donnees.xml")
    check("saisie copiée côté Android",today in saved and "72.4" in saved,saved[:300])
    # Android arrête l'affichage de la page : l'app doit rester ouverte et garder les saisies
    for k in range(3):
        sh("logcat -c",ok=False);pid=sh(f"pidof {PKG}");n=sh("pgrep -f sandboxed_process",ok=False);ws.close();sh("pkill -9 -f sandboxed_process",ok=False)
        apres=[]
        for _ in range(6):time.sleep(.5);apres.append(sh(f"pidof {PKG}",ok=False))
        bon=n!="" and set(apres)=={pid}
        check(f"affichage arrêté : app toujours ouverte ({k+1}/3)",bon,"" if bon else "\n".join([str([n,pid,apres]),*[l[:300] for l in sh("logcat -d -b main,system,events,crash",ok=False).splitlines() if re.search(r"prepatrail|am_(kill|proc|crash|wtf)|FATAL|libc |chromium|lowmemory|Zygote",l)][-60:]]));start()
    check("affichage arrêté : saisies gardées",js(f"weights['{today}']===72.4&&done[0].wed[0]===60"));js("show('weight')")
    # Bouton retour
    devant();js("openWeight(TD)");time.sleep(1);back();check("retour : ferme la saisie",js("!$('wsheet').open&&view==='weight'"),sh("dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'",ok=False))
    back();check("retour : vue précédente",js("view")=="week",js("view"))
    js("goWeek(5);turnWeek(1);show('plan')");time.sleep(.5);back();check("retour : semaine d'où l'on vient",js("view+vw")=="one6",js("view+vw"))
    back();back();time.sleep(1);check("retour : quitte l'app à la fin",PKG not in sh("dumpsys activity activities | grep -m1 ResumedActivity",ok=False))
    # Renfo : voix, écran allumé, série enregistrée
    # Verrou réel posé par Android quand une fenêtre visible demande à garder l'écran allumé
    verrou=lambda:sh("dumpsys power | grep -E 'SCREEN_BRIGHT_WAKE_LOCK|mHoldScreenWindow'; dumpsys window | grep -iE 'mHoldScreen|mObscuringWindow'",ok=False)
    # État de départ mesuré app relancée, sans outil de débogage : celui-ci garde lui-même l'écran allumé
    ws.close();sh(f"am force-stop {PKG}");sh(f"am start -W -n {PKG}/.Ecran");time.sleep(8);v=verrou()
    check("écran normal, app ouverte","SCREEN_BRIGHT_WAKE_LOCK" not in v,v)
    allume=lambda:js("NAT.ecranRetenu()")
    start();devant();check("renfo : écran normal avant la série",not allume());js("series.s1={name:'Essai',tours:2,ex:[['Planche',10,5],['Chaise',10,0]]};commit();show('renfo');openPlayer(series.s1)");time.sleep(1)
    check("renfo : écran gardé allumé",allume());shot("8-prepare")
    tts=sh("cmd package query-services --brief -a android.intent.action.TTS_SERVICE",ok=False)
    dits=set()
    for _ in range(40):
        dits.add(js("NAT.dite()"));time.sleep(.5)
        if js("P&&P.k")==1 and js("P.shown")==6:shot("9-exercice")
        if js("P.q[P.k].t")=="rest":break
    if "/" in tts:check("renfo : la voix parle",any("Planche" in (x or "") for x in dits),[dits,tts,sh("logcat -d | grep -iE 'TextToSpeech|tts' | tail -25",ok=False)])
    else:print("note  pas de voix sur ce téléphone simulé, essai de la voix impossible :",tts)
    js("goStep(P.q.findIndex(x=>x.t==='stop'))");time.sleep(1);check("renfo : arrêt entre les tours",js("P.q[P.k].t")=="stop",js("JSON.stringify(P.q)"));shot("10-arret")
    js("$('pl-go').click()");check("renfo : tour suivant au bouton",js("P.q[P.k].t+P.q[P.k].tour")=="prep2")
    back();check("retour : met la série en pause",js("P&&P.paused&&$('player').open"));back();time.sleep(1);check("retour : arrête la série",js("!P&&!$('player').open"))
    time.sleep(2);check("renfo : écran libéré",not allume())
    # Mémoire du navigateur effacée
    ws.close();sh(f"am force-stop {PKG}");sh(f"run-as {PKG} rm -rf app_webview");start()
    check("navigateur vidé : saisies reprises",js(f"weights['{today}']===72.4&&done[0].wed[0]===60&&series.s1.tours===2"),js("JSON.stringify([weights,done])"))
    # Rappel
    check("rappel : 7 h par défaut",js("NAT.forme()")=="1|07:00",js("NAT.forme()"))
    # Heures réglées avec la 1.9 : reprises toutes les deux
    ws.close();sh(f"am force-stop {PKG}")
    vieux="<?xml version='1.0' encoding='utf-8' standalone='yes' ?><map><boolean name='actif' value='true' /><string name='heure'>07:50</string><string name='heureTele'>06:45</string></map>".replace("'",'"')
    sh(f"echo {base64.b64encode(vieux.encode()).decode()} | base64 -d | run-as {PKG} sh -c 'cat > shared_prefs/rappel.xml'");start()
    check("rappel : heures de la 1.9 reprises",js("NAT.forme()")=="1|06:45,07:50",[js("NAT.forme()"),sh(f"run-as {PKG} cat shared_prefs/rappel.xml",ok=False)])
    def alarme():
        m=re.search(r"origWhen[ =](\d{13})(?:(?!origWhen).)*?"+re.escape(PKG+".RAPPEL"),sh("dumpsys alarm"),re.S)
        return sh(f"date -d @{int(m.group(1))//1000} +%H:%M") if m else None
    # Alarme posée par Android : la prochaine des heures choisies, puis la suivante quand la première est retirée
    h0=sh("date +%H:%M");dans=lambda x:(lambda m:f"{m//60:02}:{m%60:02}")((int(h0[:2])*60+int(h0[3:])+x)%1440)
    a,b=dans(60),dans(180);js(f"setForme({{on:true,h:['{b}','{a}']}})");p1=alarme();js(f"setForme({{on:true,h:['{b}']}})");p2=alarme()
    check("rappel : prochaine heure programmée",[p1,p2]==[a,b],[p1,p2,a,b])
    js("setForme({on:true,h:['07:50','06:45','20:30']})");check("rappel : trois heures enregistrées",js("NAT.forme()")=="1|06:45,07:50,20:30",js("NAT.forme()"))
    js("NAT.reglerForme(true,'25:00')");check("rappel : heure impossible refusée",js("NAT.forme()")=="1|06:45,07:50,20:30")
    ring=f"am broadcast -a {PKG}.RAPPEL -n {PKG}/.Rappel"
    has=lambda n=1:bool(re.search(r"NotificationRecord\(.*pkg="+re.escape(PKG)+rf" .*id={n} ",sh("dumpsys notification --noredact")))
    js(f"tension['{today}']=[124,78];commit()");sh(ring);time.sleep(2);check("rappel : muet si tout est saisi",not has())
    dit=lambda t:t in sh("dumpsys notification --noredact")
    js(f"delete tension['{today}'];commit()");sh(ring);time.sleep(2);check("rappel : tension seule",has() and dit("Tension à saisir"))
    js(f"delete weights['{today}'];commit()");out=sh(ring);time.sleep(2);vu=has() and dit("Ta forme du jour") and dit("Poids et tension à saisir");check("rappel : poids et tension",vu,"" if vu else "\n".join([out,
        "page : "+str(js("JSON.stringify([weights,stamps,Date.now(),localStorage['prepa74-poids-v1'],JSON.parse(NAT.lire())['prepa74-poids-v1'],NAT.forme()])")),
        "date : "+sh("date"),sh(f"dumpsys package {PKG} | grep -E 'POST_NOTIF|stopped='",ok=False),
        *[l[:260] for l in sh("logcat -d -b main,system,events",ok=False).splitlines() if re.search(r"notification_(enqueue|cancel)|NotificationService|BroadcastQueue|prepatrail",l)][-45:]]))
    sh("cmd statusbar expand-notifications");time.sleep(2);shot("5-notification");sh("cmd statusbar collapse");time.sleep(1)
    js(f"weights['{today}']=72.4;commit()");time.sleep(1);check("rappel : corrigé après la pesée",has() and dit("Tension à saisir") and not dit("Poids et tension"))
    js(f"tension['{today}']=[124,78];commit()");time.sleep(1);check("rappel : disparaît quand tout est saisi",not has())
    js("setForme({on:false,h:['06:45','20:30']})");check("rappel : désactivable",PKG+".RAPPEL" not in "\n".join(l for l in sh("dumpsys alarm").splitlines() if "RTC_WAKEUP" in l or "tag=" in l and "history" not in l) or js("NAT.forme()")=="0|06:45,20:30")
    # Rappels d'eau
    check("eau : réglages de départ transmis",js("NAT.eau()")=="1|09:00,11:30,14:30,17:00|250",js("NAT.eau()"))
    js("show('set');$('f-notif').open=true");time.sleep(1);shot("11-reglages")
    # Vraie alarme : l'heure choisie arrive dans une à deux minutes, app fermée
    h=sh("date +%H:%M");m=(int(h[:2])*60+int(h[3:])+2)%1440;h=f"{m//60:02}:{m%60:02}"
    js(f"setEau({{on:true,ml:300,h:['{h}']}})");check("eau : heure et quantité transmises",js("NAT.eau()")==f"1|{h}|300",js("NAT.eau()"))
    check("eau : programmé",PKG+".EAU" in sh("dumpsys alarm"));sh("input keyevent 3")
    t=time.time()
    while time.time()-t<200 and not has(2):time.sleep(3)
    check(f"eau : arrive seule à l'heure ({sh('date +%H:%M:%S')} pour {h})",has(2),sh("dumpsys alarm | grep -A6 'prepatrail.EAU'",ok=False)[:1500])
    n=sh("dumpsys notification --noredact");check("eau : notification affichée",has(2) and "Bois 300 ml d'eau" in n)
    sh("cmd statusbar expand-notifications");time.sleep(2);shot("12-notification-eau");sh("cmd statusbar collapse");time.sleep(1)
    check("eau : la suivante est programmée",PKG+".EAU" in sh("dumpsys alarm"))
    sh(f"am start -W -n {PKG}/.Ecran");time.sleep(2)
    js("setEau({...eau(),on:false})");check("eau : désactivable",js("NAT.eau()").startswith("0|") and not has(2),js("NAT.eau()"))
    sh(f"am broadcast -a {PKG}.EAU -n {PKG}/.Eau");time.sleep(2);check("eau : muet une fois désactivé",not has(2))
    js("setEau({on:true,ml:300,h:['10:15','16:00']})")
    # Garmin : clé refusée, connexion, activités, jeton annulé, liens, déconnexion
    def attendre(c,s=20):
        for _ in range(s*2):
            if js(c):return True
            time.sleep(.5)
        return False
    check("garmin : non connecté au départ",js("NAT.garminConnecte()")is False)
    js("show('garmin');$('ga-k').value='mauvaise';$('ga-form').requestSubmit()");check("garmin : clé refusée signalée",attendre("/refusée/.test($('ga-err').textContent)&&!$('ga-form').hidden"),js("$('ga-err').textContent"))
    js("$('ga-k').value=' cle-essai\\n';$('ga-form').requestSubmit()");check("garmin : activités lues",attendre("ga.acts.length===2"),js("JSON.stringify([ga,gaErr])")+str(G))
    check("garmin : temps et distance justes",js("ga.acts.some(a=>a.id===19000000001&&a.min===62&&a.km===9.4&&a.h==='7:12')"),js("JSON.stringify(ga.acts)"));time.sleep(1);shot("13-garmin")
    js("show('weight')");check("forme : FC au repos et VO2 max lues",attendre("!foBusy&&Object.keys(fo.hr).length>=365&&Object.values(fo.vo).includes(51)",40),js("JSON.stringify([foBusy,foErr,fo.from,Object.keys(fo.hr).length])"));time.sleep(1);shot("15-forme")
    v=len(G["vus"]);js("NAT.garminLire(9999,'/personalapitoken-service/x');NAT.garminLire(9999,'/wellness-service/../x');NAT.garminLire(9999,'https://exemple.test/')");time.sleep(1);check("forme : autres adresses refusées",len(G["vus"])==v,G["vus"][v:])
    js("show('garmin')");n=G["jetons"];js("gaLoad(true)");attendre("!gaBusy");check("garmin : jeton réutilisé",G["jetons"]==n,G)
    G["annule"]=True;js("gaLoad(true)");attendre("!gaBusy");check("garmin : nouveau jeton si l'ancien est annulé",G["jetons"]==n+1 and js("!gaErr&&ga.acts.length===2"),[G,js("gaErr")])
    prefs=sh(f"run-as {PKG} cat shared_prefs/donnees.xml");check("garmin : clé absente des saisies et de la page","cle-essai" not in prefs and not js("JSON.stringify({...localStorage}).includes('cle-essai')"))
    js("vw=0;done[0]=done[0]||{};done[0].wed=[62,9.4,0,19000000001];commit();show('week');renderWeek()");time.sleep(1);shot("14-lien-garmin")
    check("garmin : lien sur la séance",js("document.querySelector('#days .go').href")=="https://connect.garmin.com/modern/activity/19000000001")
    js("pcLoad()");check("parcours : numéro lu dans le fichier de la montre",attendre("!pcBusy&&pcOf(71).name==='Parcours 71'&&pcOf(71).l.length===1",40),js("JSON.stringify([pcBusy,pcErr,trips])"));js("openParc(71)");time.sleep(1);shot("16-parcours");js("show('week');renderWeek()");time.sleep(1)
    # Vrai appui sur le lien : l'app laisse la place à l'application ou au navigateur
    devant();x=js("(()=>{const l=document.querySelector('#days .go');l.scrollIntoView({block:'center'});const r=l.getBoundingClientRect();return [(r.left+r.width/2)*devicePixelRatio,(r.top+r.height/2)*devicePixelRatio]})()")
    haut=int(re.search(r"statusBars.*?frame=\[0,0\]\[\d+,(\d+)\]",sh("dumpsys window | grep -i statusBars",ok=False)+" statusBars frame=[0,0][0,128]",re.S).group(1))
    sh("logcat -c",ok=False);sh(f"input tap {int(x[0])} {int(x[1])+haut}");time.sleep(4)
    lance=[l for l in sh("logcat -d -b system,events",ok=False).splitlines() if "connect.garmin.com" in l];check("garmin : le lien s'ouvre hors de l'app",bool(lance),[x,haut,sh("dumpsys window | grep mCurrentFocus",ok=False)])
    sh(f"am start -W -n {PKG}/.Ecran");time.sleep(2);js("done[0].wed=[60,9.5];commit();NAT.garminCle('')")
    check("garmin : déconnexion, clé effacée",js("NAT.garminConnecte()")is False and "cle-essai" not in sh(f"run-as {PKG} cat shared_prefs/garmin.xml",ok=False))
    # Sauvegarde Android, désinstallation, réinstallation
    ws.close();sh("input keyevent 3");time.sleep(2)
    sh("bmgr enable true");sh("bmgr transport com.android.localtransport/.LocalTransport")
    out=sh(f"bmgr backupnow {PKG}");check("sauvegarde Android faite","Success" in out,out)
    adb("uninstall",PKG);adb("install",APK);sh(f"pm grant {PKG} android.permission.POST_NOTIFICATIONS");start()
    check("réinstallation : tout est restauré",js(f"weights['{today}']===72.4&&tension['{today}'][1]===78&&done[0].wed[1]===9.5&&NAT.forme()==='0|06:45,20:30'&&NAT.eau()==='1|10:15,16:00|300'&&prefs.eau.ml===300"),js("JSON.stringify([weights,done,NAT.forme(),NAT.eau()])"))
    # Mode sombre et icône
    ws.close();sh(f"am force-stop {PKG}");sh("cmd uimode night yes");start();time.sleep(1);shot("6-sombre")
    check("mode sombre suivi",js("matchMedia('(prefers-color-scheme:dark)').matches"))
    sh("input keyevent 3");time.sleep(1);sh("input swipe 500 1800 500 400 300");time.sleep(2);shot("7-icone")
except Exception as e:
    shot("echec");fails.append(str(e));print("ÉCHEC",e)
    print("--- raison donnée par Android\n"+sh(f"dumpsys activity exit-info {PKG}",ok=False)[:3500])
    log=sh("logcat -d -b main,system,crash,events",ok=False);open("essai/logcat.txt","w").write(log)
    print("--- journal\n"+"\n".join(l[:300] for l in log.splitlines() if re.search(r"Killing|has died|am_kill|am_proc_died|am_crash|FATAL|Fatal signal|Force stopping|WebViewUpdate|webview.*(replac|updat)|[Rr]ender process|lowmemorykiller",l))[-7000:])
print("Tout est bon" if not fails else f"{len(fails)} échec(s)");sys.stdout.flush();os._exit(1 if fails else 0)
