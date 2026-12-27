"""Mounted lancer. Feet (50,56), lance tips in right-facing frame coordinates."""
from PIL import Image, ImageDraw


INK = '#000000'
STEEL = '#9badb7'
CLEAR = (0, 0, 0, 0)


def rider(im, lean):
    """Shift the rider over the saddle, leaving the horse and its tack in place."""
    pose = im.copy()
    for y in range(27, 43):
        x = 56 if y < 39 else 55
        dx = round(lean * min(1, (43-y)/8))
        if dx:
            pose.paste(CLEAR, (39, y, x, y+1))
            pose.alpha_composite(im.crop((39, y, x, y+1)), (39+dx, y))
    return pose


def aim(base, tip, grip, lean=0):
    """Pivot the lance in the gauntlet. The tip follows the attack box."""
    im = rider(base, lean)
    d = ImageDraw.Draw(im)
    x, y = tip
    hx, hy = grip
    dx, dy = x-hx, y-hy
    length = (dx*dx+dy*dy)**.5

    def point(dist, side=0):
        return (round(x-(dx*dist+dy*side)/length),
                round(y-(dy*dist-dx*side)/length))

    # Dark sleeve, brass grip, steel vambrace.
    arm = ((49+max(0, lean), 44), (hx-2, hy))
    d.line(arm, INK, 5)
    d.line(arm, '#4b6370', 3)
    d.line((point(length+4), point(5)), INK, 3)
    d.line((point(length+3), point(6)), STEEL)
    d.line((point(length+3), grip), '#694133')
    d.line(((hx-2, hy), (hx+2, hy)), INK, 5)
    d.line(((hx-2, hy), (hx+2, hy)), '#7f909a', 3)
    d.line(((hx-1, hy), (hx+2, hy)), '#bccdd7')
    d.point((hx+1,hy-1),'#c5d0d5')
    d.point((hx-2,hy+1),'#425c6b')
    # A polished ridge makes the point legible even at a steep angle.
    d.polygon((tip, point(6, -2), point(9), point(6, 2)), INK)
    d.line((point(1), point(6, 1), point(8)), '#7f909a')
    d.line((point(6, -1), point(2)), '#edfaff')
    d.line((point(1), point(8)), '#bccdd7')
    return im


def hooves(pose, step):
    # The knees and stirrups below this seam come from the very same gait
    # used by normal movement. Keep the blade where it crosses the muzzle.
    im = pose.copy()
    im.paste(step.crop((36, 50, 61, 51)), (36, 50))
    im.paste(step.crop((36, 51, 64, 57)), (36, 51))
    return im


def carry(pose, x, top):
    """Keep the point above the hand, with the arm braced at the reins."""
    d = ImageDraw.Draw(pose)
    grip = top+18
    d.point((x, top), INK)
    d.line((x, top+1, x, grip), INK, 3)
    d.line((x, top+1, x, grip), STEEL)
    d.line((x, top+3, x, top+5), '#edfaff')
    d.line([(x-5, grip+3), (x, grip)], INK, 4)
    d.line([(x-5, grip+3), (x, grip)], '#607581', 2)
    d.line((x-2, grip, x+2, grip), INK, 3)
    d.line((x-1, grip, x+1, grip), STEEL)
    d.point((x, grip-1), '#c5d0d5')
    return pose


def ram_frames(base, walk):
    """The rider tucks in while the horse leads the impact."""
    frames = []
    # Hooves, lean, tuck, poll height, muzzle height. Heights are offsets
    # from standing. The front of the horse lifts as the hind hooves plant.
    for step, lean, tuck, neck, nose in (
        (6, 3, 2,  1,  1),
        (7, 6, 3,  1,  2),
        (0, 7, 3,  1,  3),
        (2, 6, 3,  1,  2),
        (3, 4, 1,  0,  0),
        (5, 0, 0, -1, -4),
    ):
        horse = hooves(base, walk[step])
        horse.paste(CLEAR, (39, 26, 56, 40))
        # Pivot the armoured neck about the breastplate.
        horse.paste(CLEAR, (56, 33, 69, 50))
        horse.paste(base.crop((56, 46, 61, 50)), (56, 46))
        for x in range(56, 69):
            dy = round(neck+(nose-neck)*(x-56)/12)
            horse.alpha_composite(base.crop((x, 33, x+1, 50)), (x, 33+dy))

        if nose < 0:
            # Fold the forelegs up, with the far hoof tucked underneath.
            horse.paste(CLEAR, (53, 50, 67, 58))
            d = ImageDraw.Draw(horse)
            d.polygon([(53, 49), (60, 48), (60, 52), (57, 52), (54, 51)], INK)
            d.line([(54, 49), (57, 49), (58, 50)], '#607581', 2)
            for x, y, color in ((59, 52, '#794536'), (62, 49, '#94644c')):
                d.rectangle((x-3, y-1, x+1, y+1), INK)
                d.rectangle((x-1, y+1, x+1, y+4), INK)
                d.line([(x-3, y), (x, y), (x-1, y+2)], color)
                d.line([(x-1, y-1), (x, y-1)], INK)
                d.line([(x-1, y+3), (x, y+3)], '#bc935f')
                d.point((x, y+1), color)
                d.point((x-1, y+1), color)

        # Seat the helmet down against the mane, keeping the visor unbroken.
        helmet = base.crop((39, 27, 56, 40))
        horse.alpha_composite(helmet, (39+lean, 27+tuck))
        d = ImageDraw.Draw(horse)
        d.line([(49, 42), (52+lean//2, 41+tuck), (57, 43+neck)], INK, 4)
        d.line([(49, 42), (52+lean//2, 41+tuck), (57, 43+neck)], '#607581', 2)
        d.line([(50, 42), (52+lean//2, 41+tuck)], STEEL)
        d.point((56, 42+neck), '#c5d0d5')
        frames.append(carry(horse, 57+lean, 20+tuck))
    return frames


def signal(pose, tip, lift, flutter):
    """A forked guidon and a brass horn at the raised visor."""
    x, y = tip
    im = aim(pose, tip, (57, 41), -1)
    d = ImageDraw.Draw(im)
    gold, light, brass = '#eca441', '#ffef9a', '#a14c25'
    # Pin the cloth to the shaft below the point, free end streaming back.
    ax, ay = x+round((57-x)*9/(41-y)), y+9
    for i in range(15):
        v = ay + flutter[i//5]
        h = 7 - max(0, 3-abs(i-11))
        d.line((ax-i, v, ax-i, v+h), INK)
        d.line((ax-i, v+1, ax-i, v+h-1), '#9b2636')
        d.line((ax-i, v+1, ax-i, v+2), '#ff6141')
        d.point((ax-i, v+h-1), gold)
    d.line((ax-4, ay+2, ax-4, ay+4), light)
    d.line((ax-5, ay+3, ax-3, ay+3), light)
    # The bell tilts up as he sounds the charge.
    by = 37-lift
    d.line((53, 37, 64, by), INK, 4)
    d.line((53, 37, 64, by), gold, 2)
    d.line((54, 37, 64, by), light)
    d.polygon(((61, by-1), (67, by-5), (68, by+4), (61, by+1)), INK)
    d.polygon(((62, by), (66, by-3), (67, by+2)), gold)
    d.line((63, by-1, 66, by-3), light)
    d.line((66, by-3, 67, by+2), brass)
    return im


def crag(height, tip, bend):
    """A tilted, split slab. Its top is revealed first as it breaks the ground."""
    im = Image.new('RGBA', (28, 52))
    d = ImageDraw.Draw(im)
    t = (tip, 0)
    shoulder = (tip-9, height//4)
    corner = (tip-13, height//2)
    ridge = (tip-4, height//3)
    notch = (11+bend, 2*height//3)
    foot = (7+bend, height)
    side = (tip+1, height//4+2)
    rim = (tip-3, height//2+3)
    # Broken basalt, lit from the split and along the leading edge.
    d.polygon([t, shoulder, corner, (1,height-4), (0,height),
               (18,height), rim, side], '#151327')
    d.polygon([t, shoulder, corner, (1,height-4), foot, notch, ridge], '#31506b')
    d.polygon([t, ridge, notch, foot, (17,height), rim, side], '#222339')
    d.polygon([t, side, rim, ridge], '#885145')
    d.polygon([t, shoulder, (tip-8, height//3), ridge], '#398b9c')
    d.polygon([corner, (tip-7,height//3), notch, (4,height-5)], '#426d81')
    d.line([corner, shoulder, t], '#21cece', 2)
    d.line([shoulder, t, (tip,3)], '#e7ffff')
    d.line([t, ridge, notch, foot], '#14172d', 2)
    d.line([t, side, rim], '#ffae43', 2)
    d.line([t, (tip+1,height//5)], '#fff7ad')
    # The fork is different on the low and high stones.
    split = (tip-6, height//2+1)
    seam = [foot, notch, (9+bend, height//2+4), split, (tip-3,height//3)]
    d.line(seam, '#d96930', 3)
    d.line(seam, '#ffdf71')
    d.line([split, (tip-8,split[1]-2), corner], '#ffd165')
    d.line([notch, (16,notch[1]-2), (18,notch[1]-6)], '#ffa542')
    d.line([(1,height-5), (4,height-11), corner], '#82dcde')
    return im


def sheets(read, cut, strip):
    def frames(name):
        return cut(read('Lancer', name))

    idle, walk = frames('Idle'), frames('Walk01')
    jab = frames('Attack01')
    # The ready strip has the unoccluded helmet and reins. Take the horse
    # from idle to remove the horizontal weapon without cutting into its face.
    base = idle[0].copy()
    base.paste(jab[0].crop((0, 18, 100, 40)), (0, 18))

    def pole(x, y, reach=56, lean=0):
        return aim(base, (x, y), (reach, 44), lean)

    def gallop(step, tip, grip, lean, tuck=0):
        # Lower the visor towards the horse's mane without moving the saddle.
        pose = hooves(base, walk[step])
        if tuck:
            pose.paste(base.crop((40, 24, 56, 40)), (40, 24+tuck))
        return aim(pose, tip, grip, lean)

    # Sweep across the muzzle and finish low. Bring the lance back to level
    # before the follow-up blow. Only the normal jab uses the pack's white arc.
    ready = pole(81, 44)
    draw = pole(75, 45, 51, -2)
    sweep = [ready, pole(72, 31, 52, -2), pole(81, 35, 55, -1),
             pole(86, 45, 58, 2), pole(81, 54, 57, 1), ready]
    # Wind up behind the saddle, then sweep across both flanks at waist height.
    circle = [idle[0], pole(26, 30, 49, -2), pole(9, 43, 46, -3),
              pole(29, 51, 49, -1), pole(74, 51, 56, 1), pole(93, 42, 59, 3),
              pole(77, 30, 58, 2), idle[0]]
    thrust = pole(93, 45, 59, 3)
    heavy = [ready, draw, pole(72, 43, 50, -3), thrust,
             pole(91, 45, 60, 2), pole(86, 45, 58, 1), ready]
    # Lean with the horse while carrying the lance vertically. Preserve
    # hoof contacts and the original bob across changes in speed.
    def riding(body, level, lean, bob=0):
        shift = round(lean*level/8)
        return carry(rider(body, shift), 57+shift, 20+bob)

    def canter(level):
        return [riding(body, level, lean, bob) for body, lean, bob in strides]

    strides = []
    for step, lean in zip(walk, (4, 4, 3, 2, 2, 3, 4, 4)):
        bob = step.getbbox()[1]-20
        body = step.copy()
        body.paste(jab[0].crop((0, 18, 100, 40)), (0, 18+bob))
        strides.append((body, lean, bob))
    running = [body for body, _, _ in strides]
    # Only an attacking cavalry formation levels its lances.
    cavalry = [aim(body, (84, 43+bob), (58, 44+bob), lean)
               for body, lean, bob in strides]
    charge = [aim(running[i], (x, y), (60, 44), lean)
              for i, x, y, lean in ((7,88,44,3), (0,94,44,4), (1,96,43,5),
                                    (2,95,43,5), (4,94,45,4), (6,93,44,4))]
    charge += [gallop(7, (87, 46), (58, 44), 2), ready]
    # Lift through the first stride, then drive the point to the ground.
    cleave = [gallop(6, (81, 36), (57, 43), 2),
              gallop(7, (76, 25), (57, 41), 1),
              gallop(0, (67, 16), (56, 39), -1),
              gallop(1, (53, 11), (56, 38), -3),
              gallop(3, (80, 56), (60, 46), 5, 3),
              gallop(4, (80, 54), (59, 46), 4, 2),
              gallop(6, (78, 49), (57, 45), 2, 1), ready]
    # Brace both sets of hooves during the lift. Only the lance swings up.
    upper = [gallop(4, (74, 50), (52, 45), 1, 2),
             gallop(3, (79, 55), (55, 46), 2, 3),
             gallop(0, (86, 53), (59, 46), 4, 2),
             gallop(0, (86, 39), (59, 43), 3, 1),
             gallop(3, (73, 17), (56, 39), -1),
             gallop(4, (77, 30), (55, 42), -1), ready]
    banner = [pole(72, 27), signal(hooves(base, walk[4]), (63, 12), 0, (0,-1,-2)),
              signal(hooves(base, walk[5]), (58, 9), 4, (0,-1,0)),
              signal(hooves(base, walk[6]), (58, 10), 3, (0,0,-1)),
              signal(hooves(base, walk[7]), (60, 12), 1, (0,-1,-1)), idle[0]]
    # On landing the rider slides his grip down the shaft, keeping its
    # full length above the hand while the point stays planted at hoof level.
    planted = hooves(base, walk[4])
    planted.paste(base.crop((0, 18, 100, 48)), (0, 20))
    shaft = ImageDraw.Draw(planted)
    shaft.line((61, 26, 63, 45), INK, 3)
    shaft.line((61, 27, 63, 45), STEEL)
    plunge = [aim(hooves(base, walk[5]), (74, 33), (55, 40), -2),
              aim(hooves(base, walk[6]), (64, 71), (62, 43), 3),
              aim(planted, (64, 56), (63, 45), 4),
              pole(78, 53, 58, 1), ready]
    jump = [idle[0], walk[4], walk[1], walk[5], walk[0], walk[3]]
    dash = ram_frames(base, walk)
    poses = dict(idle=idle, walk=walk, jump=jump, dash=dash, hurt=frames('Hurt'),
                 death=frames('Death'), attack01=jab, attack02=sweep, attack03=heavy,
                 gallop=canter(8), cavalry=cavalry, circle=circle, charge=charge, cleave=cleave, upper=upper,
                 banner=banner, plunge=plunge)
    poses.update({'canter'+str(i): canter(i) for i in range(1, 8)})
    poses['brace'] = [riding(base, i, 3) for i in range(1, 9)]
    out = {'lancer_'+name: strip(seq) for name, seq in poses.items()}
    for name in ('attack01', 'attack02', 'attack03', 'circle'):
        seq = poses[name]
        sheet = Image.new('RGBA', (len(seq)*100, 800))
        for i, step in enumerate(walk):
            sheet.paste(strip([hooves(im, step) for im in seq]), (0, 100*i))
        out['lancer_'+name+'_stride'] = sheet
    out['fx_lancer_crag'] = strip([crag(43, 22, 1), crag(29, 19, -2), crag(52, 24, 3)])
    return out
