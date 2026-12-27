"""Wizard battle sheets. The gem, hands and feet are separate from the spell FX."""
from PIL import Image, ImageDraw


def color(hexcode):
    return tuple(bytes.fromhex(hexcode)) + (255,)


INK = color('000000')
CLEAR = (0, 0, 0, 0)
VIOLET = ('42277f', '9164e5', 'e8aeff', 'fff5fa')
ICE = ('294d9b', '409be1', '7fe8ff', 'edffff')


def sparkle(im, x, y, palette, r=2):
    d = ImageDraw.Draw(im)
    d.line((x-r, y, x+r, y), color(palette[2]))
    d.line((x, y-r, x, y+r), color(palette[2]))
    d.point((x, y), color(palette[3]))


def moving(im, phase):
    # A full stride travels 16 pixels. Keep the trailing boot planted
    # while the other heel lifts under the robe, then exchange legs.
    o = im.copy()
    i = phase % 4
    near, far = 'bc743f', '6c4145'
    if phase >= 4:
        near, far = far, near
    paint = {'#': INK, 'a': color(near), 'b': color(far),
             'v': color('473c9a'), 'p': color('636aca'), 'g': color('e2b869')}
    hem = (' #vvpppvg# ', '  #vppvg#  ', '  #vvppg#  ', ' #vvpppvg# ')[i]
    feet = ((' #aa###bb# ', '#aa#   #bb#'),
            (' #aa##bb#  ', '      #b#  '),
            ('   #bbaa#  ', '    #b#    '),
            ('  #bb##aa# ', '  #b#      '))[i]
    # Only the robe at x45..54 is removed. The staff is further forward.
    o.paste(CLEAR, (45, 54, 55, 57))
    for y, row in enumerate((hem, *feet), 54):
        for x, mark in enumerate(row, 45):
            if mark != ' ':
                o.putpixel((x, y), paint[mark])
    return o


def raise_staff(base, height, x, shine, palette):
    # Rebuild the brass staff and gem, avoiding the orange projectiles
    # baked into the original attack strips. Its hand follows the shaft.
    im = base.copy()
    im.paste(CLEAR, (55, 36, 61, 54))
    im.paste(CLEAR, (54, 37, 55, 42))
    d = ImageDraw.Draw(im)
    d.line((54, 42, 55, 44), INK)
    d.line((55, 44, 55, 46), INK)
    d.line((54, 47, 54, 52), INK)
    d.line((53, 48, 53, 50), color('414ea1'))
    hand = height+10
    d.line((53, 51, x-1, hand), INK, 4)
    d.line((53, 51, x-1, hand), color('5562b7'), 2)
    d.line((x, height+1, x, height+14), INK, 3)
    d.point((x, height+15), INK)
    for j in range(2, 15):
        d.point((x, height+j), color('edcf8b' if j in (7, 8, 9) else
                                      'ddb75f' if 3 < j < 12 else 'ce894f'))
    d.rectangle((x-2, hand-1, x, hand+1), INK)
    d.point((x-1, hand-1), color('f2dad2'))
    d.point((x-1, hand), color('e0b3a5'))
    hues = dict(zip('0123', map(color, palette)))
    hues.update({'#': INK, 'g': color('ddb75f'), 'b': color('ce894f')})
    for dy, row in enumerate(('  ###  ', ' #132# ', '#g201g#', '#b#0#g#', ' #bbg# ', '  #b#  ')):
        for dx, ch in enumerate(row):
            if ch != ' ':
                im.putpixel((x-3+dx, height-2+dy), hues[ch])
    if shine:
        sparkle(im, x, height-1, palette, shine)
        if shine >= 2:
            d.point((x+4, height-3), color(palette[2]))
            d.point((x-3, height-4), color(palette[1]))
    return im


def slide(im, lean, crouch=0):
    out = Image.new('RGBA', im.size)
    for y in range(28, 57):
        # Fold the midsection, retaining the boots at floor height.
        row = y-crouch if y < 54 else y
        out.paste(im.crop((0, row, 100, row+1)), (round((56-y)*lean), y))
    return out


def plunge(base):
    # The shot leaves the inverted staff immediately, then the wrist turns
    # the gem back up. Pixel (55, 58) maps to (+5, +1) from the airborne hero.
    body = base.copy()
    for x, y, end in ((53, 37, 41), (55, 41, 47), (54, 47, 54)):
        body.paste(CLEAR, (x, y, 61, end))
    d = ImageDraw.Draw(body)
    d.line((55, 42, 55, 46), INK)
    d.line((54, 47, 54, 53), INK)
    poses = []
    # Gem, end of shaft, lean, tucked boots, spark size.
    for (x, y), (u, v), lean, feet, flash in (
            ((55, 58), (59, 44), -.06, 2, 3),
            ((55, 56), (59, 42), -.15, 1, 2),
            ((61, 54), (54, 42), -.11, 5, 1),
            ((64, 47), (50, 51), -.04, 6, 0),
            ((59, 41), (55, 55), .03, 2, 0)):
        im = slide(moving(body, feet), lean)
        d = ImageDraw.Draw(im)
        hx, hy = round(x + (u-x)*.57), round(y + (v-y)*.57)
        arm = (52, 51, hx-1, hy)
        d.line(arm, INK, 4)
        d.line(arm, color('5562b7'), 2)
        d.line((u, v, x, y), INK, 3)
        d.line((u, v, x, y), color('ddb75f'))
        d.point((u, v), color('ce894f'))
        d.rectangle((hx-2, hy-1, hx, hy+1), INK)
        d.point((hx-1, hy-1), color('f2dad2'))
        d.point((hx-1, hy), color('e0b3a5'))
        d.ellipse((x-3, y-3, x+3, y+3), INK)
        d.ellipse((x-2, y-2, x+2, y+2), color('ce894f'))
        d.line((x+2, y-1, x+2, y+1), color('edcf8b'))
        d.rectangle((x-1, y-1, x+1, y+1), color(VIOLET[0]))
        d.line((x-1, y-1, x+1, y-1), color(VIOLET[1]))
        if flash:
            sparkle(im, x, y, VIOLET, flash)
        else:
            d.point((x, y-1), color(VIOLET[2]))
        poses.append(im)
    return poses


def phase(im, i):
    if i in (0, 4):
        return im
    out = Image.new('RGBA', im.size)
    d = ImageDraw.Draw(out)
    if i != 2:
        for y in range(36, 57):
            dx = (1 if i == 1 else -1) * ((7*y) % 5)
            for x in range(42, 61):
                p = im.getpixel((x, y))
                if p[3]:
                    c = color(ICE[0 if p == INK else 2 if sum(p[:3]) > 370 else 1])
                    d.point((x+dx, y), c)
    else:
        d.line((50, 35, 50, 56), color(ICE[2]))
        d.line((40, 47, 60, 47), color(ICE[1]))
    sparkle(out, 50, 47, ICE, 4)
    for x, y in ((44, 42), (56, 38), (54, 52), (42, 54)):
        d.point((x, y), color(ICE[2]))
    return out


def sheets(read, cut, strip):
    def frames(name):
        return cut(read('Wizard', name))

    idle, walk = frames('Idle'), frames('Walk')
    hurt, death = frames('Hurt'), frames('Death')
    # In two poses the tip of the staff extends below the ground.
    for im in idle + death:
        im.paste(CLEAR, (0, 57, 100, 60))
    steps = []
    for i, im in enumerate(walk):
        o = Image.new('RGBA', im.size)
        o.paste(im, (0, min(0, 57-im.getbbox()[3])))
        steps.append(moving(o, i))

    ready = frames('Attack01')[1]
    second = frames('Attack02')
    def staff(y, x=58, shine=0, tint=VIOLET):
        return raise_staff(second[2], y, x, shine, tint)

    attack = [idle[0], ready, staff(40, 57, 1), staff(39, 58, 2),
              staff(39, 59, 1), ready]
    point = second[4]
    flash = point.copy()
    sparkle(flash, 69, 51, ICE, 3)
    thrust = [ready, staff(37, 57, 1, ICE), second[3], flash, point, ready]
    cast = [ready, staff(38), staff(35, 58, 1), staff(32, 58, 2),
            staff(31, 58, 3), staff(32, 58, 2), staff(35, 58, 1), ready]
    dash = []
    for i, lean in enumerate((.03, .18, .34, .34, .25, .08)):
        im = slide(steps[(i+1) % 8], lean, int(i in (1, 2, 3, 4)))
        if 1 <= i <= 4:
            trail = Image.new('RGBA', im.size)
            d = ImageDraw.Draw(trail)
            for j, y in enumerate((44, 49, 53)):
                x = 43-(5*i+3*j) % 11
                d.line((x, y, 50, y), color(ICE[1+j%2]))
                d.point((x-2, y), color(ICE[2]))
            trail.alpha_composite(im)
            im = trail
        dash.append(im)
    jump = [idle[0], slide(steps[0], .07, 1), slide(steps[1], .15),
            slide(steps[2], .04), slide(steps[7], -.09), slide(steps[4], .06, 2)]
    blink = [phase(steps[0], i) for i in range(5)]
    out = {}
    for name, poses in (('idle', idle), ('walk', steps), ('jump', jump),
                        ('dash', dash), ('hurt', hurt), ('death', death),
                        ('plunge', plunge(second[2])),
                        ('blink', blink), ('attack01', attack),
                        ('attack02', thrust), ('cast', cast)):
        key = 'wizard_' + name
        out[key] = strip(poses)
        if name in ('attack01', 'attack02', 'cast'):
            sheet = Image.new('RGBA', (len(poses)*100, 800))
            for i in range(8):
                sheet.paste(strip([moving(im, i) for im in poses]), (0, i*100))
            out[key+'_stride'] = sheet
    return out
