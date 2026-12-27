"""Walking shots. Columns are the original draw/release poses, rows the gait."""
from PIL import Image

import bowaim

# Height of the walking belt relative to the standing one. The renderer
# restores this offset to the entire shot, including the drawn bow.
BOB = (0, -1, 0, 1) * 2


def cutout(frame, name, index):
    # Remove only the boots, keeping the cuff behind the rear leg and the
    # black outline below the lowered bow tip on the quick release.
    f = frame.copy()
    ink = {bowaim.rgb(bowaim.INK[k]) for k in 'AhZ'}
    braced = name.endswith('2') and index >= 4
    low_tip = name == 'attack01' and index in (5, 6)
    for y in (55, 56):
        first = (45 if y == 55 else 44) if braced else 47
        last = 53 if low_tip or (name.startswith('down') and y == 55) else 55
        for x in range(first, last):
            if f.getpixel((x, y)) in ink:
                f.putpixel((x, y), (0, 0, 0, 0))
    return f


def add(out):
    # The three rows below the tunic contain the original boots and outlines.
    # Align them to the shot's belt before putting the string in front.
    walk = out['archer_walk']
    steps = [walk.crop((i*100+47, 55+dy, i*100+55, 58+dy))
             for i, dy in enumerate(BOB)]
    for name in ('attack01', 'attack02', 'up1', 'up2', 'down1', 'down2'):
        key = 'archer_' + name
        poses = out[key]
        sheet = Image.new('RGBA', (poses.width, 800))
        for i in range(poses.width // 100):
            x = i * 100
            frame = poses.crop((x, 0, x + 100, 100))
            body = cutout(frame, name, i)
            for step, boots in enumerate(steps):
                y = step * 100
                # The shooting tunic ends a pixel earlier. Keep the toe
                # under that edge so it cannot poke out past the string.
                sheet.paste(boots, (x + 46, y + 55))
                # Draw the bow, its string, the nocked arrow and shot flashes
                # last: on diagonal shots they pass directly across the boots.
                sheet.alpha_composite(body, (x, y))
        out[key + '_stride'] = sheet
