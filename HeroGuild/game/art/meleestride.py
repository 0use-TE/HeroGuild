"""Eight footfalls under each of the swordsman's and soldier's attack poses."""
from PIL import Image


# Two pixels of travel per phase. The planted sole passes back under the
# body (+4, +2, 0, -2, -4), while the other foot lifts and swings through.
# The second half repeats with the near and far legs exchanged.
_STEPS = (
    (' #aa###bb# ', '#aa#   #bb#'),
    (' #aa##bb#  ', '      #b#  '),
    ('   #bbaa#  ', '    #b#    '),
    ('  #bb##aa# ', '  #b#      '),
)
_INK = (0, 0, 0, 255)
_CLEAR = (0, 0, 0, 0)
_BLUE = ((66, 96, 114, 255), (36, 57, 85, 255))
_RED = ((103, 32, 32, 255), (76, 26, 26, 255))

# Hip centre, then the old boots' spans on rows 55 and 56 (end exclusive).
# On crouched poses the belt, sword or gauntlet hides the first row.
# None leaves a sword arc or airborne pose intact.
_READY = (50, (47, 54), (47, 54))
_WIDE = (51, (47, 56), (47, 56))
_BACK = (51, (53, 56), (53, 56))
_TURN = (50, (47, 55), (47, 55))
_WIND = (50, (46, 54), (47, 54))
_KNEEL = (51, (47, 54), (47, 56))
_LOW = (51, None, (52, 55))
_DRAW = ((50, None, (51, 54)), (49, None, (50, 53)))

_POSES = {
    'sw_attack01': (_READY, _READY, _READY, None, None, _BACK, _WIDE),
    'sw_attack02': (
        _READY, (50, (51, 54), (51, 54)), None, _TURN, _TURN, _TURN,
        (51, (47, 51), (48, 55)), None, _BACK, _BACK,
        _WIND, _WIND, _WIDE, _WIDE, _WIDE,
    ),
    # Moon slash includes the translation of the torso in the artwork.
    'sw_crescent': (
        _READY, (49, None, (46, 53)), (47, None, (44, 51)), (46, None, (43, 50)),
        (55, (51, 55), (52, 59)), (58, None, (55, 62)), (59, None, (56, 63)),
        (59, (55, 59), (56, 63)), (58, (54, 63), (54, 63)),
        (55, (51, 60), (51, 60)), (51, (48, 55), (48, 55)), _READY,
    ),
    'sw_thrusts': (_READY,) + (_WIND,) * 4 + (_WIDE,) * 7,
    'soldier_attack01': (_READY, _READY, _READY, None, None, _LOW),
    'soldier_attack02': (_READY, None, None, _KNEEL, _KNEEL, _KNEEL),
    'soldier_third': _DRAW + (_KNEEL, _KNEEL, _KNEEL),
    'soldier_throw': (_READY, _READY, _KNEEL, _KNEEL),
    'soldier_slash': _DRAW + (_KNEEL, _KNEEL),
}


def add(out):
    """Append eight rows of 100px frames, keeping the still sheets untouched."""
    for key, poses in _POSES.items():
        sheet = out[key]
        near, far = _BLUE if key.startswith('sw_') else _RED
        result = Image.new('RGBA', (sheet.width, 800))
        for step in range(8):
            row = sheet.copy()
            pixels = row.load()
            for frame, pose in enumerate(poses):
                if pose is None:
                    continue
                hip, shin, sole = pose
                offset = frame * 100
                # The soldier crouches so low the belt meets his toes. Tuck
                # its centre up one pixel, leaving the hands and blade fixed.
                if pose == _KNEEL:
                    for x in range(offset + 49, offset + 53):
                        pixels[x, 54] = pixels[x, 55]
                        pixels[x, 55] = _INK
                # On the turn the swordsman shows the other side of his coat.
                swap = (step >= 4) != (pose == _TURN)
                colors = {'#': _INK, 'a': far if swap else near, 'b': near if swap else far}
                for y, span, line in zip((55, 56), (shin, sole), _STEPS[step % 4]):
                    if y == 56 and (pose == _LOW or pose in _DRAW) and step % 4 == 3:
                        # The planted foot is behind the sword. Bring the toe
                        # of the leading boot down just ahead of the guard.
                        line = '       #a# '
                    if span:
                        for x in range(*span):
                            p = offset + x, y
                            if pixels[p] in (_INK, near, far):
                                pixels[p] = _INK if y == 55 else _CLEAR
                    for i, mark in enumerate(line):
                        if mark == ' ':
                            continue
                        x = hip - 5 + i
                        p = offset + x, y
                        # Preserve the foreground sword, gauntlet and sparks.
                        if not pixels[p][3] or (span and span[0] <= x < span[1] and pixels[p] == _INK):
                            pixels[p] = colors[mark]
            result.paste(row, (0, step * 100))
        out[key + '_stride'] = result
