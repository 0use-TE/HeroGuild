"""Guild training scarecrows. 100px cells, anchored at the foot of the post."""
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


def pose(lean=0, tilt=0, wind=0, struck=False, club=None, arc=0):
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
        x=cx+side*10
        y=-15+side*tilt
        staff((cx,-15),(x,y))
        if side<0 or not club:
            for i in (-2,0,2):
                line((x-side,y),(x+side*(4-abs(i)//2),y+i),'y' if i<=0 else 'o')
                line((x+side,y+i//2),(x+side*2,y+i),'l' if i<0 else 'o')
        for j in range(4,11):
            xx=cx+j*side
            yy=-15+round(tilt*side*j/10)
            col=['u','a','u','i','n'] if j<9 else ['g','m','c','b','b']
            for k,hue in enumerate(col):
                d.point(pt(xx,yy+k-2),INK[hue])
        if side>0 and club:
            a,b=club
            tip=(x+a,y+b)
            staff((x,y),tip,2)
            mid=(x+round(a*.52),y+round(b*.52))
            line(mid,tip,'b',6)
            line(mid,tip,'m',4)
            line((mid[0]-1,mid[1]-1),(tip[0]-1,tip[1]-1),'o',2)
            for f in (.58,.88):
                xx=x+round(a*f);yy=y+round(b*f)
                r=round(b/5);s=round(-a/5)
                line((xx-r,yy-s),(xx+r,yy+s),'n',2)
                line((xx-r,yy-s),(xx,yy),'a')
            stamp([' bm ','mccm','bmmv',' bb '],x-2,y-2)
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
    if struck:
        for x in (hx-2,hx+3):
            line((x-1,-23),(x+1,-21),'k')
            line((x+1,-23),(x-1,-21),'k')
    stamp(HAT,hx-9,-32)
    # A wheat ear sewn into the hatband.
    stamp(['y','lo',' yo','  o','  mo'],hx-7,-33)
    # One-pixel outline on the assembled figure, not around each piece of straw.
    border=im.getchannel('A').filter(ImageFilter.MaxFilter(3))
    ImageDraw.Draw(border).line((0,57,99,57),0)
    back=Image.new('RGBA',im.size,INK['k'])
    back.putalpha(border)
    back.alpha_composite(im)
    if arc:
        brush=ImageDraw.Draw(back)
        for radius,color in [(29,'y'),(28,'w'),(27,'l')]:
            brush.arc((50-radius,41-radius,50+radius,41+radius),-58 if arc==1 else -6,22 if arc==1 else 31,INK[color])
    return back


def sheet(frames):
    out=Image.new('RGBA',(100*len(frames),100))
    for i,frame in enumerate(frames):
        out.paste(frame,(100*i,0))
    return out


def sheets():
    out={}
    for name,club in [('dummy',None),('dummy2',(8,-9))]:
        out[name+'_idle']=sheet([pose(wind=w,club=club) for w in (0,0,-1,-1,0,1,1,0)])
        out[name+'_hurt']=sheet([pose(-5,-2,-1,True,club),pose(2,1,1,True,club),pose(-1,0,club=club)])
    attack=[
        pose(-1,-1,club=(8,-9)),pose(-3,-4,club=(4,-13)),
        pose(-4,-5,club=(2,-14)),pose(3,1,-1,club=(13,1),arc=1),
        pose(3,5,0,club=(11,7),arc=2),pose(1,2,club=(10,-3)),
    ]
    out['dummy_attack01']=sheet(attack)
    return out
