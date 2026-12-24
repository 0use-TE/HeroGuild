"""python3 -I build.py <scratch folder>  ->  ../opening.html (one self-contained file)"""
import sys,os,io,base64,json,subprocess
from PIL import Image
SRC=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(SRC));T=sys.argv[1]
subprocess.run([sys.executable,"-I",SRC+"/art.py",T],check=True)
B=ROOT+"/BaseAsset/Characters(100x100 split)/";N=ROOT+"/NewAnimations/"
def uri(im): b=io.BytesIO();im.save(b,"PNG",optimize=True);return "data:image/png;base64,"+base64.b64encode(b.getvalue()).decode()
O={}
def ch(k,n,a,base=B): O[k]=uri(Image.open(f"{base}{n}/{n} with shadows/{n}_{a}.png").convert("RGBA"))
for k,n in dict(sw="Swordsman",lancer="Lancer",priest="Priest",wizard="Wizard",archer="Archer",soldier="Soldier",axeman="Armored Axeman",templar="Knight Templar",orc="Orc").items():
    ch(k+"_idle",n,"Idle");ch(k+"_walk",n,"Walk01" if n in("Lancer","Knight Templar") else "Walk")
for k,n,a in(("lancer_atk","Lancer","Attack03"),("priest_atk","Priest","Heal"),("wizard_atk","Wizard","Attack01"),("archer_atk","Archer","Attack02"),("soldier_atk","Soldier","Attack02"),("axeman_atk","Armored Axeman","Attack03"),("templar_atk","Knight Templar","Attack03"),("templar_block","Knight Templar","Block")): ch(k,n,a)
for k,p in(("fx_ice","Wizard/Wizard/Wizard_Attack01_Effect"),("fx_fire","Wizard/Wizard/Wizard_Attack02_Effect"),("fx_holy","Priest/Priest/Priest_Attack_effect")): O[k]=uri(Image.open(B+p+".png").convert("RGBA"))
ch("sw_hurt","Swordsman","Hurt");ch("sw_whirl","Swordsman","Attack04",N);ch("guard_idle","Knight","Idle");ch("guard_walk","Knight","Walk");ch("guard_death","Knight","Death");ch("orc_hurt","Orc","Hurt");ch("orc_leap","Orc","Attack03",N)
for k,n,a in(("villager","Villager","Wave"),("woman","Village Woman","Give"),("smith","Blacksmith","Forge"),("merchant","Merchant","Coin")): ch(k+"_idle",n,"Idle",N+"Townsfolk/");ch(k+"_act",n,a,N+"Townsfolk/")
for f in sorted(os.listdir(T)):
    if f.endswith(".png") and f[0]!="_": O[f[:-4]]=uri(Image.open(T+"/"+f).convert("RGBA"))
u=json.load(open(N+"Swordsman/Swordsman_Ultimate.json"))
r=lambda f:open(SRC+"/"+f).read()
h=r("page.html").replace("/*SCENES*/",r("scenes.js").replace("/*ULT*/",json.dumps(dict(ms=u["ms"],dim=u["dim"],flash=u["flash"],body=u["body"])))).replace("/*SOUND*/",r("sound.js")).replace("/*SRC*/",json.dumps(O))
open(ROOT+"/HeroGuild/opening.html","w").write(h);print(len(O),"images",len(h)//1024,"KB")
