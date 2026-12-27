"""python3 -I game/build.py  ->  HeroGuild/index.html, game.html and game-test.html (needs BaseAsset/ and NewAnimations/)"""
import sys,os,io,base64,json,glob,hashlib
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));sys.path.insert(0,HERE+"/art");sys.dont_write_bytecode=True
from PIL import Image
import sprites,leftsword,bolts,falls,chest,trinkets,flames,winds,goo,beasts,woods,ui,gates,relics,inside,patrons,hires,hud,pixelfont,places,keep,field,plains,ruins,slinger,slimeking,wolfking,tomb,tarot,film as filmset
def paint():
    """every picture in the game, as data URIs"""
    O=sprites.sheets(ROOT);O.update(keep.everything(ROOT));O.update(field.everything());O.update(plains.everything());O.update(ruins.everything());O.update(slinger.everything(ROOT));O.update(slimeking.everything(ROOT));O.update(beasts.everything(ROOT));O.update(wolfking.everything());O.update(woods.everything());O.update(flames.everything());O.update(winds.everything());O.update(goo.everything());O['fx_royalaxe']=goo.royalaxe();O.update(leftsword.everything());O.update(bolts.everything(O));O.update(falls.everything());O.update(chest.everything());O.update(inside.pots());O.update(inside.dummy());O.update(patrons.everything(ROOT));O.update(patrons.townsfolk(ROOT));O.update(patrons.sheets(O))
    O.update({k:hires.coarse(v) for k,v in O.items() if k.startswith('p_')})
    O.update(ui.everything(HERE+"/art"));O.update(gates.everything());O.update(hud.everything(HERE+"/art"));O.update(trinkets.everything());O.update(relics.everything(O["rw_plinth"]))
    O.update(filmset.everything(open(HERE+"/../opening.html",encoding="utf8").read()))
    O.update(places.everything(O,[filmset.still(O["fm_"+k+"_idle"]) for k in("soldier","archer","priest","wizard","templar","axeman")]))
    G=ROOT+"/NewAnimations/";O["npc_merchant"]=Image.open(G+"Townsfolk/Merchant/Merchant/Merchant_Idle.png");O["npc_smith"]=Image.open(G+"Townsfolk/Blacksmith/Blacksmith/Blacksmith_Forge.png")
    # where the body is in each frame of the flash step, so the player really ends up there
    skin=(242,218,210,255);sh=[]
    for f in sprites.cut(O["sw_flash"]): x=[i%100 for i,p in enumerate(f.getdata()) if p==skin];sh.append(round(sum(x)/len(x)-50) if x else (sh[-1] if sh else 0))
    sh=[v-sh[0] for v in sh]
    return {k:uri(v.convert("RGBA")) for k,v in O.items()},sh,places.everything.lamp
def uri(im): b=io.BytesIO();im.save(b,"PNG",optimize=True);return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
# painting takes half a minute, so the result is kept until something under art/ (or the room shapes) changes
key=hashlib.md5(b"".join(open(p,"rb").read() for p in sorted(glob.glob(HERE+"/art/*"))+[HERE+"/data/rooms.json"] if os.path.isfile(p) and not os.path.basename(p).startswith(("tomb","tarot")))).hexdigest();KEEP=HERE+"/.cache/art.json"
try: C=json.load(open(KEEP));assert C["key"]==key
except Exception: PICS,sh,lamp=paint();C=dict(key=key,pics=PICS,sh=sh,lamp=lamp);os.makedirs(HERE+"/.cache",exist_ok=True);json.dump(C,open(KEEP,"w"))
PICS,sh=C["pics"],C["sh"]
# the second chapter has its own paint and its own keep: touching one does not repaint the other
key=hashlib.md5(b"".join(open(HERE+p,"rb").read() for p in("/art/tomb.py","/art/tombkit.py","/data/tomb.json"))).hexdigest();KEEP=HERE+"/.cache/tomb.json"
try: T=json.load(open(KEEP));assert T["key"]==key
except Exception: T=dict(key=key,pics={k:uri(v.convert("RGBA")) for k,v in tomb.everything(ROOT).items()});json.dump(T,open(KEEP,"w"))
PICS={**PICS,**T["pics"]}
# and so do the cards of the fortune tent
key=hashlib.md5(b"".join(open(HERE+p,"rb").read() for p in["/art/tarot.py","/art/tombkit.py","/art/tomb.py"]+sorted("/art/tarot/"+f for f in os.listdir(HERE+"/art/tarot")))).hexdigest();KEEP=HERE+"/.cache/tarot.json"
try: T=json.load(open(KEEP));assert T["key"]==key
except Exception: T=dict(key=key,pics={k:uri(v.convert("RGBA")) for k,v in tarot.everything(ROOT).items()});json.dump(T,open(KEEP,"w"))
PICS={**PICS,**T["pics"]}
rd=lambda p:open(HERE+"/"+p,encoding="utf8").read()
data={os.path.basename(p)[:-5]:json.load(open(p,encoding="utf8")) for p in sorted(glob.glob(HERE+"/data/*.json"))};data["shift"]={"sw_flash":sh,"archer_walk":sprites.bowstride.BOB};data["lamp"]=C["lamp"]
synth=open(HERE+"/../src/sound.js",encoding="utf8").read().split("// [start, eighth")[0]
# the opening: scenes in film/scenes.js, pictures from art/film.py; cues for effects, lines and the old hero's finishing blow are shared with the first cut (../opening.html)
cut1=open(HERE+"/../opening.html",encoding="utf8").read();between=lambda a,b:cut1[cut1.index(a):cut1.index(b,cut1.index(a))]
u=json.load(open(ROOT+"/NewAnimations/Swordsman/Swordsman_Ultimate.json"))
film="const IM=new Proxy({},{get:(_,k)=>IMG['fm_'+k]});\n"+rd("film/scenes.js").replace("/*ULT*/",json.dumps({k:u[k] for k in("ms","dim","flash","body")}))+between("// [start, eighth","// [from, to, speaker")+between("const LINES=","const ap=")+rd("film/last.js")+rd("film/fog.js")
# the film keeps its cues for effects, but its beeping score and drums give way to the recorded one (music/build.py -> audio/)
for a,b in(("TR.forEach(","[].forEach("),("const DRUM=(a,b,q,pat)=>{","const DRUM=(a,b,q,pat)=>{return;")): assert film.count(a)==1,a;film=film.replace(a,b)
AUDIO=dict(at=json.load(open(HERE+"/audio/audio.json")),mp3={os.path.basename(p)[:-4]:base64.b64encode(open(p,"rb").read()).decode() for p in sorted(glob.glob(HERE+"/audio/*.mp3"))})
# Only the entrances used in combat need to travel with the standalone game.
AUDIO["intro"]={"sking":"Boss-Onslaught-Strings","gking":"Boss-Frenzy-Clean"}
for name in AUDIO["intro"].values():
    with open(HERE+"/../music/entrance/"+name+".mp3","rb") as clip:
        AUDIO["mp3"][name]=base64.b64encode(clip.read()).decode()
ORDER=["core/engine.js","core/stage.js","core/input.js","core/save.js","core/audio.js","systems/world.js","systems/balance.js","systems/skills.js","systems/templarFx.js","systems/templar.js","systems/wizardFx.js","systems/wizard.js","systems/wizardBolts.js","systems/lancerFx.js","systems/lancer.js","systems/player.js","systems/arts.js","systems/whirl.js","systems/enemies.js","systems/feel.js","systems/goo.js","systems/tools.js","systems/arsenal.js","systems/trinkets.js","systems/relics.js","systems/slinger.js","systems/frontier.js","systems/view.js","systems/court.js","systems/mine.js","systems/oldMine.js","systems/pit.js","systems/courtShift.js","systems/cryptArt.js","systems/crypt.js","systems/forest.js","systems/wolfking.js","systems/town.js","systems/hall.js","systems/entry.js","systems/fall.js","systems/chest.js","systems/run.js","systems/ui.js","systems/menu.js","systems/bench.js","systems/practicePlatform.js","systems/studio.js","systems/tuning.js","systems/backstage.js","systems/tarot.js","systems/tomb.js","systems/centipede.js","systems/giant.js","systems/climb.js","systems/title.js","systems/opening.js","systems/finale.js","systems/touch.js","main.js"]
js="\n".join(f"// ======== {p}\n"+(synth if p=="core/audio.js" else "")+rd(p) for p in ORDER).replace("/*FILM*/",film)
h=rd("page.html").replace("/*GAME*/",js)
txt="".join(map(chr,range(33,127)))+"".join(c for c in rd("page.html")+js+json.dumps(data,ensure_ascii=False) if ord(c)>127 and ord(c)<0xffff)
font=lambda n,*a:"@font-face{font-family:%s;src:url(data:font/ttf;base64,%s)}"%(n,base64.b64encode(pixelfont.make(txt,*a)).decode())
N="/usr/share/fonts/opentype/noto/NotoSansCJK-"
import re
h=h.replace("/*LOOK*/",re.sub(r"(?<![\w#.-])(-?\d+(?:\.\d+)?)u\b",r"calc(var(--p)*\1)",rd("look.css")))
# a picture and a bar first, then everything heavy in small pieces: a browser shows and runs a page as it comes in, and after every piece the bar moves on
def pieces(size=120000):
    yield "<script>const DATA="+json.dumps(data,ensure_ascii=False)+";const SRC={},AUDIO="+json.dumps(dict(at=AUDIO["at"],intro=AUDIO["intro"],mp3={}))+";</script>"
    yield "<style>"+font("HG",12,N+"Regular.ttc",118)+"</style>";yield "<style>"+font("HGB",16,N+"Bold.ttc",140)+"</style>"
    yield "<script>"+rd("vendor/phaser.min.js")+"</script>"
    row,n=[],0
    for where,L in(("SRC",PICS),("AUDIO.mp3",AUDIO["mp3"])):
        for k,v in L.items():
            for i in range(0,len(v),size):
                row.append(f"{where}[{json.dumps(k)}]{'+=' if i else '='}{json.dumps(v[i:i+size])}");n+=len(row[-1])
                if n>=size: yield "<script>/*piece*/"+";".join(row)+"</script>";row,n=[],0
    if row: yield "<script>/*piece*/"+";".join(row)+"</script>"
def front():
    """the title's own picture, put together once and small"""
    I=lambda k:Image.open(io.BytesIO(base64.b64decode(PICS[k].split(",")[1]))).convert("RGBA");c=I("tt_sky").crop((10,0,650,360))
    for k,x,y in(("tt_cloud0",0,232),("tt_valley",-30,0),("tt_cloud1",0,292),("tt_crag",330,170)): m=I(k);c.alpha_composite(m.crop((max(0,-x),0,min(m.width,640-x),min(m.height,360-y))),(max(0,x),y))
    return uri(c.convert("RGB").quantize(128,dither=0))
P=list(pieces());whole=sum(map(len,P))+len(js);at=0;out=[]
for p in P: at+=len(p);out.append(p+f"<script>Loading.at({min(99,at*100//whole)})</script>")
h=h.replace("<!--LOAD-->",rd("load.html").replace("/*BACK*/",front()).replace("/*LOGO*/",PICS["ui_logo"])).replace("<!--DATA-->","\n".join(out)).replace("\n</script></body>","\nLoading.at(100);\n</script></body>")
# game-test.html is the same game plus the automatic player: bot(20) in the console
# a page that cannot even be parsed never replaces the last good one
import re,shutil,subprocess
if shutil.which("node"):
    subprocess.run(["node",os.path.join(HERE,"tools","balance.test.js")],check=True)
    for s in re.findall(r"<script>(?!/\*piece|Loading\.at)(.*?)</script>",h,re.S):
        r=subprocess.run(["node","--check","-"],input=s,capture_output=True,text=True)
        if r.returncode: sys.exit("script error, nothing written:\n"+"\n".join(l[:300] for l in r.stderr.splitlines()[:6]))
# Serve the same self-contained game at / and at the legacy download URL.
for name,page in (("index",h),("game",h),("game-test",h[:h.rindex("</body>")]+"<script>"+rd("tools/bot.js")+"</script></body></html>")):
    with open(HERE+f"/../{name}.html","w",encoding="utf8") as output:
        output.write(page)
print(len(PICS),"images",len(h)//1024,"KB, flash shift",sh)
