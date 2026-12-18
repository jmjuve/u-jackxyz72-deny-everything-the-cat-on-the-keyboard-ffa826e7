#!/usr/bin/env python3
"""Deny Everything: The Cat on the Keyboard.

One-frame gag drawn entirely with PIL primitives: an orange cat caught
sitting on a huge keyboard, one paw still planted on the glowing keys,
the other raised in a 'wasn't me' stop gesture, wide innocent eyes
looking away, while the monitor behind it glows with the gibberish it
typed -- and an EMAIL SENT banner. No downloaded or copied art; every
shape and letter below is authored code.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

S = 3  # supersample, downscaled at the end for smooth edges
W = H = 1024

INK = (38, 30, 52)
WALL_TOP = (24, 78, 96)
WALL_BOT = (16, 48, 70)
DESK = (122, 74, 44)
DESK_DARK = (94, 54, 32)
SCREEN = (14, 42, 52)
SCREEN_GLOW = (28, 96, 104)
CODE = (120, 255, 190)
CODE_DIM = (70, 190, 150)
RED = (226, 59, 59)
CREAM = (255, 243, 214)
KEY = (238, 234, 222)
KEY_DARK = (196, 190, 176)
KB = (44, 46, 66)
KB_EDGE = (28, 29, 44)
ORANGE = (246, 145, 42)
ORANGE_DARK = (214, 104, 28)
ORANGE_PALE = (255, 205, 140)
PINK = (244, 130, 150)
YELLOW = (255, 205, 60)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ellipse(d, x0, y0, x1, y1, fill, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill,
              outline=outline, width=sc(width) if outline else 1)


def circle(d, cx, cy, r, fill, outline=None, width=1):
    ellipse(d, cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def poly(d, seq, fill, outline=None, width=1):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=sc(width), joint="curve")


def line(d, seq, fill, width):
    d.line(pts(seq), fill=fill, width=sc(width), joint="curve")
    for x, y in (seq[0], seq[-1]):
        circle(d, x, y, width / 2, fill)


def rrect(d, x0, y0, x1, y1, r, fill, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=sc(width) if outline else 1)


def arc(d, x0, y0, x1, y1, a0, a1, fill, width):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=sc(width))


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, sc(size))
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=sc(size))
    except TypeError:
        return ImageFont.load_default()


def text(d, x, y, s, size, fill, anchor="la", bold=True):
    d.text((sc(x), sc(y)), s, font=font(size, bold), fill=fill, anchor=anchor)


def background(img, d):
    # Wall gradient.
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=c, width=sc(1) + 1)
    # Caught-in-the-flash spotlight behind the cat.
    for r, c in ((470, (34, 104, 120)), (390, (44, 128, 142)),
                 (310, (58, 152, 160))):
        circle(d, 640, 470, r, c)
    # Desk.
    d.rectangle(box(0, 742, W, H), fill=DESK)
    d.rectangle(box(0, 742, W, 762), fill=DESK_DARK)


def monitor(d):
    # Monitor, top-left, glowing with gibberish.
    rrect(d, 28, 42, 548, 448, 26, INK)
    rrect(d, 48, 62, 528, 402, 14, SCREEN)
    rrect(d, 48, 62, 528, 402, 14, None, SCREEN_GLOW, 3)
    # Window dots.
    for i, c in enumerate((RED, YELLOW, (90, 210, 120))):
        circle(d, 78 + i * 34, 88, 10, c)
    lines = [
        ("asdfjkl; qwerty", CODE),
        ("zxcvbnm,,,, aaaa", CODE),
        (";;;;;; 123456789", CODE_DIM),
        ("meow meow meow", CODE),
        ("pppppppppppppp", CODE_DIM),
    ]
    for i, (s, c) in enumerate(lines):
        text(d, 70, 116 + i * 44, s, 33, c)
    # The twist: it already sent.
    rrect(d, 62, 336, 514, 394, 12, RED)
    text(d, 74, 365, "SENT TO EVERYONE!", 30, (255, 255, 255), anchor="lm")
    # Stand.
    poly(d, [(248, 448), (328, 448), (352, 520), (224, 520)], INK)
    rrect(d, 180, 512, 396, 540, 12, INK)


def keyboard(d):
    # Huge keyboard in the foreground; the cat sits on it.
    poly(d, [(36, 748), (988, 748), (1024, 1024), (0, 1024)], KB, KB_EDGE, 6)
    rows = [
        (772, "1234567890", 44),
        (838, "QWERTYUIOP", 48),
        (910, "ASDFGHJKL;", 52),
    ]
    for y, letters, kh in rows:
        n = len(letters)
        kw = 88
        x0 = (W - n * kw - (n - 1) * 8) / 2
        for i, ch in enumerate(letters):
            x = x0 + i * (kw + 8)
            glow = (y == 910 and ch in "FGHJ") or (y == 838 and ch in "TY")
            rrect(d, x, y, x + kw, y + kh, 10,
                  YELLOW if glow else KEY, KEY_DARK, 3)
            text(d, x + kw / 2, y + kh / 2 + 2, ch, 30, INK, anchor="mm")
    # Bottom row: modifiers + spacebar + ENTER under the tail tip.
    rrect(d, 36, 978, 170, 1018, 10, KEY, KEY_DARK, 3)
    text(d, 103, 1000, "CTRL", 24, INK, anchor="mm")
    rrect(d, 186, 978, 640, 1018, 10, KEY, KEY_DARK, 3)
    rrect(d, 656, 978, 790, 1018, 10, KEY, KEY_DARK, 3)
    text(d, 723, 1000, "ALT", 24, INK, anchor="mm")
    rrect(d, 806, 978, 988, 1018, 10, RED, (160, 36, 36), 3)
    text(d, 897, 1000, "ENTER", 26, (255, 255, 255), anchor="mm")


def cat(img, d):
    cx = 648
    # Tail curling round the right side, tip landing on ENTER.
    tail = [(852, 700), (946, 756), (958, 852), (910, 940), (900, 982)]
    line(d, tail, INK, 52)
    line(d, tail, ORANGE, 42)
    for x, y in ((946, 790), (940, 870)):
        line(d, [(x - 24, y - 10), (x + 22, y + 14)], ORANGE_DARK, 13)
    circle(d, 900, 986, 30, ORANGE_PALE, ORANGE_DARK, 5)

    # Body: a loaf planted squarely on the keys.
    ellipse(d, cx - 272, 520, cx + 272, 872, ORANGE, INK, 7)
    ellipse(d, cx - 132, 652, cx + 132, 848, CREAM)
    for dx in (-210, -150, 150, 210):
        arc(d, cx + dx - 46, 560, cx + dx + 46, 700, 200, 340,
            ORANGE_DARK, 13)
    # Hind paws splayed on the keyboard.
    for px in (cx - 252, cx + 252):
        ellipse(d, px - 74, 816, px + 74, 892, ORANGE, INK, 6)
        for t in (-38, 0, 38):
            line(d, [(px + t, 846), (px + t, 878)], ORANGE_DARK, 7)

    # Planted paw: front leg reaching down-left onto the glowing keys.
    line(d, [(cx - 140, 648), (478, 896)], INK, 96)
    line(d, [(cx - 140, 648), (478, 896)], ORANGE, 80)
    circle(d, cx - 140, 648, 52, ORANGE)
    ellipse(d, 396, 892, 560, 972, ORANGE, INK, 6)
    for t in (-46, 0, 46):
        line(d, [(478 + t, 922), (478 + t, 958)], ORANGE_DARK, 8)
    # Key-press burst under the planted paw.
    for ang in (200, 235, 270, 305, 340):
        x1 = 478 + 104 * math.cos(math.radians(ang))
        y1 = 932 + 54 * math.sin(math.radians(ang))
        x2 = 478 + 138 * math.cos(math.radians(ang))
        y2 = 932 + 72 * math.sin(math.radians(ang))
        line(d, [(x1, y1), (x2, y2)], YELLOW, 10)

    # Raised paw: the universal 'wasn't me' stop gesture, beans out.
    line(d, [(cx + 196, 620), (906, 500)], INK, 92)
    line(d, [(cx + 196, 620), (906, 500)], ORANGE, 76)
    circle(d, 924, 474, 72, ORANGE, INK, 6)
    ellipse(d, 894, 452, 954, 516, PINK)          # main pad
    for dx, dy in ((-48, -34), (-16, -52), (18, -52), (48, -32)):
        ellipse(d, 924 + dx - 15, 474 + dy - 19, 924 + dx + 15,
                474 + dy + 19, PINK)

    # Ears: one up, one flopped sideways in panic.
    poly(d, [(cx - 190, 300), (cx - 232, 96), (cx - 52, 190)],
         ORANGE, INK, 7)
    poly(d, [(cx - 182, 238), (cx - 204, 132), (cx - 104, 178)], PINK)
    poly(d, [(cx + 128, 222), (cx + 322, 142), (cx + 198, 318)],
         ORANGE, INK, 7)
    poly(d, [(cx + 178, 212), (cx + 288, 160), (cx + 214, 262)], PINK)

    # Head: huge, facing the viewer.
    circle(d, cx, 392, 216, ORANGE, INK, 7)
    ellipse(d, cx - 128, 452, cx + 128, 606, CREAM)   # muzzle
    # Forehead stripes.
    for dx in (-72, 0, 72):
        line(d, [(cx + dx, 196), (cx + dx, 252)], ORANGE_DARK, 15)
    for sx in (-1, 1):
        line(d, [(cx + sx * 196, 400), (cx + sx * 148, 416)],
             ORANGE_DARK, 12)
        line(d, [(cx + sx * 192, 462), (cx + sx * 146, 464)],
             ORANGE_DARK, 12)

    # Innocent denying face: brows up, eyes huge, pupils fleeing up-left.
    for sx in (-1, 1):
        arc(d, cx + sx * 92 - 62, 268, cx + sx * 92 + 62, 348,
            195, 345, INK, 13)
        ellipse(d, cx + sx * 92 - 58, 330, cx + sx * 92 + 58, 452,
                (255, 255, 255), INK, 6)
        circle(d, cx + sx * 92 - 26, 372, 27, INK)
        circle(d, cx + sx * 92 - 36, 360, 10, (255, 255, 255))
        circle(d, cx + sx * 92 - 12, 388, 6, (255, 255, 255))
    # Nose + tiny whistling 'o' mouth, off to one side.
    poly(d, [(cx - 26, 486), (cx + 26, 486), (cx, 518)], PINK, INK, 4)
    circle(d, cx + 52, 552, 17, (120, 50, 50), INK, 5)
    arc(d, cx - 58, 512, cx + 16, 562, 15, 165, INK, 7)
    # Blush + whiskers.
    for sx in (-1, 1):
        ellipse(d, cx + sx * 150 - 42, 486, cx + sx * 150 + 42, 530,
                (250, 170, 150))
        for dy, tilt in ((-16, -26), (8, 0), (32, 26)):
            line(d, [(cx + sx * 96, 512 + dy),
                     (cx + sx * 252, 512 + dy + tilt)], CREAM, 6)


def speech(d):
    # Small denial bubble, top-right.
    rrect(d, 714, 32, 1000, 126, 44, (255, 255, 255), INK, 6)
    poly(d, [(800, 122), (762, 176), (852, 126)], (255, 255, 255))
    line(d, [(800, 122), (762, 176)], INK, 6)
    line(d, [(762, 176), (852, 126)], INK, 6)
    text(d, 857, 80, "WHO, ME?", 46, INK, anchor="mm")


def main():
    img = Image.new("RGB", (sc(W), sc(H)), WALL_TOP)
    d = ImageDraw.Draw(img)
    background(img, d)
    monitor(d)
    keyboard(d)
    cat(img, d)
    d = ImageDraw.Draw(img)
    speech(d)
    out = img.resize((W, H), Image.LANCZOS)
    path = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    out.save(path, "PNG", optimize=True)
    print(path, out.size, os.path.getsize(path))


if __name__ == "__main__":
    main()
