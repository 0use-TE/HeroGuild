"""Guild training scarecrows. 100px cells, anchored at the foot of the post."""
from math import cos, sin, radians
from PIL import Image, ImageDraw, ImageFilter

COLORS = {
    'k':'171321', 'b':'46232a', 'm':'874432', 'c':'bd7040', 'o':'df933f',
    'y':'f9c453', 'l':'ffeb94', 'w':'fff5d6', 's':'e8c28c', 't':'b37a54',
    'n':'212341', 'i':'344477', 'u':'506ba4', 'a':'8aadd1', 'p':'45223c',
    'd':'882238', 'r':'d73839', 'h':'ff7751', 'g':'ffca6b', 'v':'794235',
}
INK = {k:'#'+v for k,v in COLORS.items()}

# Tiny woven highlights are placed by hand to keep the silhouette clear at 1x.
HAT = [
    '       lyyyo',
    '      lyoyyyo',
    '     loyyyoooo',
    '     yoyoooccm',
    '    hrrrdddddb',
    '  llyyoooccmmbyyl',
    'lyyyyyyyyoyyyoocoo',
    ' coooooccccmmmbbb',
    '  bbmmmmmbbb',
]
FACE = [
    '  ttttttttt',
    ' tsssssssttm',
    ' ylswwsssstt',
    'oysskswssksm',
    ' olykswssktt',
    ' omssswosstm',
    '  tsbssbsbt',
    '   tsbbbbb',
    '    mtmbt',
]
COAT = [
    '  nuuuuuuiin',
    ' auunnnbbnnin',
    ' uinbdrrrdnin',
    ' uibrhwwwrrbn',
    ' aibrwwwwwrbn',
    ' uibrwwrwwrbn',
    ' uinrwwwwwrin',
    ' inibrwwwrnin',
    'nuiunbdddbiin',
    'uihiniuniiuin',
    'inrrniinni nin',
    'n b n ni n  n',
]
BASE = [
    '     bmtb',
    '     bctb',
    '    bbyyb',
    '   bmbctbb',
    '  bcbmctbmb',
    ' bctbbcmbmmb',
    'bcttbbbbbbmmb',
    'bbbbbbbbbbbbb',
]


def baton(d, pt, x, y, angle):
    """Oak practice bat with a leather grip, a tapered barrel and a red binding."""
    u,v=cos(radians(angle)),sin(radians(angle))
    for j in range(-16,17):
        for i in range(-16,17):
            along=i*u+j*v
            across=j*u-i*v
            if not -3.5<=along<=14.5: continue
            radius=min(2.55,1.1+max(0,along-2)*.16,1.35+(14.5-along))
            if abs(across)>radius: continue
            if along<4:
                col='mcb' if along>-2 else 'yob'
            elif 10.6<=along<12.8:
                col='hrd'
            elif along>=13.5:
                col='lyc'
            elif 4<=along<5.5:
                col='wym'
            else:
                col='yom' if -.25<across<.15 else 'lcm'
            d.point(pt(x+i,y+j),INK[col[0 if across<-.38*radius else 2 if across>.28*radius else 1]])


GUARD=(11,-14,-48)


def pose(lean=0, tilt=0, wind=0, struck=False, club=None, trail=None):
    im=Image.new('RGBA',(100,100))
    d=ImageDraw.Draw(im)
    def pt(x,y):
        return (50+x,56+y)
    def stamp(rows,x,y):
        for j,row in enumerate(rows):
            for i,p in enumerate(row):
                if p!=' ':
                    d.point(pt(x+i,y+j),INK[p])
    def line(a,b,c,width=1):
        d.line([pt(*a),pt(*b)],INK[c],width)
    def staff(a,b,width=3):
        line(a,b,'b',width+2)
        line(a,b,'m',width)
        line((a[0],a[1]-1),(b[0],b[1]-1),'c')

    # The post does not move, even on the strongest hit.
    stamp(BASE,-6,-7)
    cx=round(lean*.52)
    staff((0,-5),(cx,-16))
    for side in (-1,1):
        if club:
            # The short sleeve on the far side balances the weight of the bat.
            if side<0:
                x,y=cx-9,-11-tilt
                line((cx-4,-15),(x,y),'n',6)
                line((cx-4,-16),(x,y-1),'u',4)
                line((cx-5,-17),(x,y-2),'a')
                stamp(['  gb',' ycm','ommb','  b'],x-2,y-2)
                stamp(['  o',' yly',' oy','y o'],x-4,y)
            continue
        x=cx+side*10
        y=-15+side*tilt
        staff((cx,-15),(x,y))
        for i in (-2,0,2):
            line((x-side,y),(x+side*(4-abs(i)//2),y+i),'y' if i<=0 else 'o')
            line((x+side,y+i//2),(x+side*2,y+i),'l' if i<0 else 'o')
        for j in range(4,11):
            xx=cx+j*side
            yy=-15+round(tilt*side*j/10)
            col=['u','a','u','i','n'] if j<9 else ['g','m','c','b','b']
            for k,hue in enumerate(col):
                d.point(pt(xx,yy+k-2),INK[hue])
    # Straw peeks out below the ragged indigo smock.
    for j in range(-5,6,2):
        line((cx+j,-9),(round(cx*.5)+j+(1 if j>0 else -1),-5+(j%3==0)),'o',2)
        line((cx+j,-8),(cx+j,-5),'l' if j%3 else 'y')
    stamp(COAT,cx-7,-17)
    # The free end of the scarf trails the shoulder.
    line((cx-3,-17),(cx-11,-20+wind),'d',3)
    line((cx-4,-18),(cx-11,-21+wind),'h')
    line((cx-9,-20+wind),(cx-13,-19+wind),'r',2)
    stamp(['  hhhrrrddd',' hrrrrdddddb','  ddbbbbbbd','  rd'],cx-6,-18)
    hx=lean
    stamp(FACE,hx-6,-26)
    if club:
        stamp(['kk   kk',' k   k '],hx-2,-23)
    if struck:
        for x in (hx-2,hx+3):
            line((x-1,-23),(x+1,-21),'k')
            line((x+1,-23),(x-1,-21),'k')
    stamp(HAT,hx-9,-32)
    # A wheat ear sewn into the hatband.
    stamp(['y','lo',' yo','  o','  mo'],hx-7,-33)
    if club:
        x,y,angle=club
        x+=cx
        elbow=(cx+7,round((-12+y)*.5))
        for a,b in [((cx+5,-15),elbow),(elbow,(x,y))]:
            line(a,b,'n',7)
            line(a,b,'i',5)
            line((a[0],a[1]-2),(b[0],b[1]-2),'u',2)
        stamp([' gaau','aunii','uiinn',' inn '],cx+4,-17)
        baton(d,pt,x,y,angle)
        stamp(['  bbb ',' bsccb','bocmmb','bctbbk',' bmbb ','  kk  '],x-3,y-2)
    # One-pixel outline on the assembled figure, not around each piece of straw.
    border=im.getchannel('A').filter(ImageFilter.MaxFilter(3))
    ImageDraw.Draw(border).line((0,57,99,57),0)
    back=Image.new('RGBA',im.size,INK['k'])
    back.putalpha(border)
    back.alpha_composite(im)
    if trail:
        brush=ImageDraw.Draw(back)
        # A short, tapered sweep follows the outer end of the bat.
        for a,b,r,color in trail:
            brush.arc((*pt(x-r,y-r),*pt(x+r,y+r)),a,b,INK[color])
    return back


def sheet(frames):
    out=Image.new('RGBA',(100*len(frames),100))
    for i,frame in enumerate(frames):
        out.paste(frame,(100*i,0))
    return out


def sheets():
    out={}
    for name,club in [('dummy',None),('dummy2',GUARD)]:
        out[name+'_idle']=sheet([pose(wind=w,club=club) for w in (0,0,-1,-1,0,1,1,0)])
        out[name+'_hurt']=sheet([pose(-5,-2,-1,True,club),pose(2,1,1,True,club),pose(-1,0,club=club)])
    attack=[
        pose(-1,-1,1,club=(11,-15,-53)),
        pose(-2,-2,1,club=(11,-17,-65)),
        pose(-3,-3,0,club=(11,-19,-79)),
        pose(-4,-3,-1,club=(11,-20,-92)),
        pose(-3,-2,-2,club=(11,-19,-76)),
        pose(-1,0,-2,club=(12,-17,-44),trail=[(-84,-53,14,'y'),(-69,-53,15,'l')]),
        pose(2,2,-1,club=(11,-14,-5),trail=[(-72,-14,14,'y'),(-57,-13,15,'w'),(-42,-14,13,'l')]),
        pose(4,3,-1,club=(10,-12,22),trail=[(-21,14,14,'l'),(-10,16,15,'w')]),
        pose(4,3,0,club=(9,-11,33)),
        pose(3,2,1,club=(9,-11,23)),
        pose(2,1,1,club=(10,-12,0)),
        pose(0,0,0,club=(11,-13,-28)),
    ]
    out['dummy_attack01']=sheet(attack)
    return out
