#!/usr/bin/env python3
"""Draw the news-image-20261203 front page: a 1024x1024 PNG broadsheet.

"THE WORLD TODAY", Thursday 3 December 2026. Every story is real news
reported on that day; the lead is the death of Warren Buffett at 96.
Everything on the page - masthead, rules, portrait, icons - is drawn in
code with Pillow. No external images, no network, no clock, no random
numbers, so the output is byte-for-byte reproducible.

Run: python3 build_page.py   -> writes entry.png next to this file.
"""

import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 233)
CARD = (255, 255, 255)
INK = (22, 22, 22)
RED = (172, 30, 40)
NAVY = (24, 52, 88)
TEAL = (13, 84, 82)
GOLD = (184, 134, 11)
GREY = (96, 94, 88)
SKIN = (233, 199, 168)
HAIR = (226, 226, 224)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def fnt(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, path, text, size, max_w):
    """Largest size at or below `size` that fits `text` in max_w."""
    s = size
    while s > 10 and draw.textlength(text, font=fnt(path, s)) > max_w:
        s -= 1
    return fnt(path, s)


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, text, font, max_w, fill=INK, leading=None, limit=None):
    """Draw wrapped text; returns the y just below the last line."""
    lines = wrap(draw, text, font, max_w)
    if limit is not None:
        assert len(lines) <= limit, "text overflows: %r -> %d lines" % (text, len(lines))
    step = leading if leading is not None else int(font.size * 1.3)
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += step
    return y


def centred(draw, cx, y, text, font, fill=INK):
    draw.text((cx - draw.textlength(text, font=font) / 2, y), text,
              font=font, fill=fill)


# ---------------------------------------------------------------- icons

def icon_gate(draw, x, y, s):
    """Beijing gate: red tile, gold tiered gate."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=RED)
    # gate body
    draw.rectangle([x + s * 0.24, y + s * 0.42, x + s * 0.76, y + s * 0.86],
                   fill=(250, 205, 60))
    draw.rectangle([x + s * 0.44, y + s * 0.58, x + s * 0.56, y + s * 0.86],
                   fill=RED)
    # lower roof
    draw.polygon([(x + s * 0.16, y + s * 0.44), (x + s * 0.84, y + s * 0.44),
                  (x + s * 0.76, y + s * 0.34), (x + s * 0.24, y + s * 0.34)],
                 fill=(250, 205, 60))
    # upper roof
    draw.polygon([(x + s * 0.30, y + s * 0.32), (x + s * 0.70, y + s * 0.32),
                  (x + s * 0.62, y + s * 0.22), (x + s * 0.38, y + s * 0.22)],
                 fill=(250, 205, 60))
    draw.rectangle([x + s * 0.48, y + s * 0.12, x + s * 0.52, y + s * 0.22],
                   fill=(250, 205, 60))


def icon_capitol(draw, x, y, s):
    """US Capitol dome on navy."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=NAVY)
    # dome
    draw.pieslice([x + s * 0.32, y + s * 0.18, x + s * 0.68, y + s * 0.54],
                  180, 360, fill=WHITE)
    draw.rectangle([x + s * 0.48, y + s * 0.10, x + s * 0.52, y + s * 0.20],
                   fill=WHITE)
    # drum + columns
    draw.rectangle([x + s * 0.30, y + s * 0.54, x + s * 0.70, y + s * 0.60],
                   fill=WHITE)
    for i in range(4):
        cx = x + s * (0.32 + i * 0.12)
        draw.rectangle([cx - 2, y + s * 0.62, cx + 2, y + s * 0.80],
                       fill=WHITE)
    draw.rectangle([x + s * 0.26, y + s * 0.80, x + s * 0.74, y + s * 0.86],
                   fill=WHITE)


def icon_flood(draw, x, y, s):
    """Storm rain and flood waves on deep teal."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=TEAL)
    # cloud
    draw.ellipse([x + s * 0.18, y + s * 0.16, x + s * 0.52, y + s * 0.42],
                 fill=WHITE)
    draw.ellipse([x + s * 0.42, y + s * 0.12, x + s * 0.76, y + s * 0.42],
                 fill=WHITE)
    draw.rectangle([x + s * 0.20, y + s * 0.30, x + s * 0.74, y + s * 0.42],
                   fill=WHITE)
    # rain slashes
    for i, rx in enumerate((0.28, 0.46, 0.64)):
        draw.line([(x + s * rx, y + s * 0.50), (x + s * (rx - 0.06), y + s * 0.64)],
                  fill=(170, 220, 220), width=4)
    # waves
    for wy in (0.74, 0.86):
        pts = []
        for k in range(9):
            px = x + s * (0.10 + k * 0.10)
            py = y + s * wy + (6 if k % 2 else -6)
            pts.append((px, py))
        draw.line(pts, fill=WHITE, width=4, joint="curve")


def icon_star(draw, x, y, s):
    """Gold five-point star on dark red: a film star."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=(96, 18, 26))
    cx, cy = x + s * 0.5, y + s * 0.52
    outer, inner = s * 0.36, s * 0.15
    pts = []
    for i in range(10):
        r = outer if i % 2 == 0 else inner
        ang = -math.pi / 2 + i * math.pi / 5
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    draw.polygon(pts, fill=(250, 205, 60))


def icon_ballot(draw, x, y, s):
    """Ballot box with a tick on green: India votes."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=(16, 92, 52))
    draw.rectangle([x + s * 0.22, y + s * 0.38, x + s * 0.78, y + s * 0.84],
                   fill=WHITE)
    draw.rectangle([x + s * 0.18, y + s * 0.30, x + s * 0.82, y + s * 0.40],
                   fill=WHITE)
    draw.rectangle([x + s * 0.42, y + s * 0.33, x + s * 0.58, y + s * 0.37],
                   fill=(16, 92, 52))
    draw.line([(x + s * 0.32, y + s * 0.62), (x + s * 0.46, y + s * 0.76),
               (x + s * 0.70, y + s * 0.48)], fill=(16, 92, 52), width=6,
              joint="curve")


def icon_bubble(draw, x, y, s):
    """Speech bubble on purple: the word of the year."""
    draw.rounded_rectangle([x, y, x + s, y + s], radius=6, fill=(74, 42, 110))
    draw.rounded_rectangle([x + s * 0.16, y + s * 0.18, x + s * 0.84,
                            y + s * 0.66], radius=10, fill=WHITE)
    draw.polygon([(x + s * 0.30, y + s * 0.64), (x + s * 0.44, y + s * 0.64),
                  (x + s * 0.30, y + s * 0.82)], fill=WHITE)
    tf = fnt(SANS_B, int(s * 0.30))
    txt = "AI"
    draw.text((x + s * 0.5 - draw.textlength(txt, font=tf) / 2,
               y + s * 0.28), txt, font=tf, fill=(74, 42, 110))


# ------------------------------------------------------------- portrait

def portrait(draw, x, y, w, h):
    """Stylised bust portrait of an elderly businessman in a suit."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    # halo disc behind the head
    cx = x + w / 2
    draw.ellipse([cx - 78, y + 18, cx + 78, y + 174], fill=(38, 74, 118))
    # shoulders / suit
    draw.polygon([(x + 18, y + h), (x + 62, y + h - 52),
                  (cx - 34, y + h - 66), (cx + 34, y + h - 66),
                  (x + w - 62, y + h - 52), (x + w - 18, y + h)],
                 fill=(28, 28, 30))
    # shirt and tie
    draw.polygon([(cx - 30, y + h - 64), (cx, y + h - 30),
                  (cx + 30, y + h - 64), (cx + 22, y + h - 66),
                  (cx - 22, y + h - 66)], fill=WHITE)
    draw.polygon([(cx - 9, y + h - 52), (cx + 9, y + h - 52),
                  (cx + 13, y + h - 6), (cx, y + h + 2),
                  (cx - 13, y + h - 6)], fill=RED)
    # neck and head
    draw.rectangle([cx - 16, y + 128, cx + 16, y + 158], fill=(214, 178, 148))
    draw.ellipse([cx - 46, y + 34, cx + 46, y + 140], fill=SKIN)
    # grey hair: cap over the top of the head, side tufts
    draw.pieslice([cx - 48, y + 28, cx + 48, y + 96], 180, 360, fill=HAIR)
    draw.ellipse([cx - 50, y + 58, cx - 34, y + 92], fill=HAIR)
    draw.ellipse([cx + 34, y + 58, cx + 50, y + 92], fill=HAIR)
    # ears
    draw.ellipse([cx - 52, y + 82, cx - 40, y + 106], fill=SKIN)
    draw.ellipse([cx + 40, y + 82, cx + 52, y + 106], fill=SKIN)
    # glasses
    for gx in (cx - 24, cx + 24):
        draw.ellipse([gx - 17, y + 82, gx + 17, y + 112], outline=INK, width=3)
    draw.line([(cx - 7, y + 96), (cx + 7, y + 96)], fill=INK, width=3)
    draw.line([(cx - 41, y + 94), (cx - 48, y + 90)], fill=INK, width=3)
    draw.line([(cx + 41, y + 94), (cx + 48, y + 90)], fill=INK, width=3)
    # eyes, brows, gentle smile
    for ex in (cx - 24, cx + 24):
        draw.ellipse([ex - 3, y + 95, ex + 3, y + 101], fill=INK)
        draw.line([(ex - 12, y + 78), (ex + 12, y + 76)], fill=HAIR, width=3)
    draw.arc([cx - 14, y + 118, cx + 14, y + 134], 20, 160, fill=(120, 70, 50),
             width=3)
    # thin gold frame
    draw.rectangle([x + 4, y + 4, x + w - 5, y + h - 5], outline=GOLD, width=2)


# ---------------------------------------------------------------- page

def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([12, 12, W - 13, H - 13], outline=INK, width=3)
    d.rectangle([20, 20, W - 21, H - 21], outline=INK, width=1)

    # ---- top dateline bar ----
    d.text((36, 32), "THURSDAY, 3 DECEMBER 2026", font=fnt(SANS_B, 23), fill=RED)
    right = "WORLD EDITION  \u2022  No. 337"
    d.text((W - 36 - d.textlength(right, font=fnt(SANS_B, 23)), 32), right,
           font=fnt(SANS_B, 23), fill=INK)
    d.line([(36, 66), (W - 36, 66)], fill=INK, width=2)

    # ---- masthead ----
    title = "THE WORLD TODAY"
    tf = fit_font(d, SERIF_B, title, 82, W - 72)
    d.text(((W - d.textlength(title, font=tf)) / 2, 74), title, font=tf, fill=INK)
    d.line([(36, 164), (W - 36, 164)], fill=INK, width=6)
    d.line([(36, 172), (W - 36, 172)], fill=INK, width=2)
    tag = "The day's world news, summed up in one image"
    centred(d, W / 2, 182, tag, fnt(SERIF_I, 22), GREY)

    # ---- lead story ----
    lx, ly, lw, lh = 36, 214, W - 72, 252
    d.rectangle([lx, ly, lx + lw, ly + lh], fill=CARD, outline=INK, width=2)
    d.text((lx + 16, ly + 12), "OBITUARY  \u2022  OMAHA, NEBRASKA",
           font=fnt(SANS_B, 19), fill=RED)
    head = "WARREN BUFFETT DIES AT 96"
    hf = fit_font(d, SERIF_B, head, 50, lw - 32 - 268)
    d.text((lx + 16, ly + 38), head, font=hf, fill=INK)
    deck = ("The \u201cOracle of Omaha\u201d built Berkshire Hathaway into a "
            "$1 trillion empire \u2014 and gave most of it away.")
    y = block(d, lx + 16, ly + 96, deck, fnt(SERIF_I, 23), lw - 32 - 268,
              fill=INK, leading=28, limit=2)
    body = ("Buffett, 96, died in Omaha, Berkshire Hathaway said. He ran "
            "the company for six decades, turning a failing textile mill "
            "into one of the world's biggest businesses. Tributes poured "
            "in from around the world.")
    y = block(d, lx + 16, y + 8, body, fnt(SANS_R, 18), lw - 32 - 268,
              fill=INK, leading=22, limit=4)
    assert y <= ly + lh - 8, "lead body overflows: %d > %d" % (y, ly + lh - 8)
    px, py, pw, ph = lx + lw - 268, ly + 12, 252, 196
    portrait(d, px, py, pw, ph)
    cap = "WARREN BUFFETT, 1930\u20132026"
    centred(d, px + pw / 2, py + ph + 8, cap, fnt(SANS_B, 14), INK)

    # ---- six secondary stories, two rows of three ----
    cards = [
        ("ASIA  \u2022  CHINA", "KIM IN BEIJING AFTER 15 YEARS",
         "North Korea's Kim Jong Un makes his first state visit to China "
         "in 15 years; Xi and Kim agree to tighten ties.",
         icon_gate, RED),
        ("U.S.  \u2022  CONGRESS", "SENATE VOTES TO FORCE OUT EPSTEIN FILES",
         "Senators pass a bill letting states and victims sue for the "
         "release of the Epstein files; it now goes to President Trump.",
         icon_capitol, NAVY),
        ("U.S.  \u2022  WEATHER", "STORMS DROWN SOUTHERN CALIFORNIA",
         "Extreme rain brings floods and mudslides across Southern "
         "California; Los Angeles issues emergency warnings.",
         icon_flood, TEAL),
        ("OBITUARY  \u2022  FILM", "MICHAEL CAINE DIES AT 93",
         "The Oscar-winning star of \u201cZulu\u201d, \u201cAlfie\u201d and "
         "\u201cThe Italian Job\u201d dies aged 93.",
         icon_star, (96, 18, 26)),
        ("INDIA  \u2022  PARLIAMENT", "INDIA VOTES TO EXPAND PARLIAMENT",
         "The Lok Sabha passes the Delimitation Bill, raising parliament "
         "from 790 to 850 seats, with a 33% quota for women.",
         icon_ballot, (16, 92, 52)),
        ("LANGUAGE  \u2022  OXFORD", "WORD OF THE YEAR: \u201cSLOPAGANDA\u201d",
         "Oxford picks \u201cslopaganda\u201d \u2014 AI-generated slop spread "
         "as propaganda \u2014 as its Word of the Year for 2026.",
         icon_bubble, (74, 42, 110)),
    ]
    cw = (W - 72 - 24) // 3
    chh, gap = 172, 12
    cy0 = ly + lh + 14
    for i, (kick, head, body, icon, col) in enumerate(cards):
        x = 36 + (i % 3) * (cw + gap)
        yy = cy0 + (i // 3) * (chh + gap)
        d.rectangle([x, yy, x + cw, yy + chh], fill=CARD, outline=INK, width=2)
        d.rectangle([x, yy, x + cw, yy + 5], fill=col)
        icon(d, x + cw - 58, yy + 14, 46)
        d.text((x + 12, yy + 14), kick, font=fnt(SANS_B, 14), fill=col)
        hy = block(d, x + 12, yy + 36, head, fnt(SERIF_B, 21),
                   cw - 24 - 58, fill=INK, leading=24, limit=3)
        block(d, x + 12, hy + 4, body, fnt(SANS_R, 15), cw - 24,
              fill=INK, leading=19, limit=3)

    # ---- also today strip ----
    ay = cy0 + 2 * chh + gap + 12
    ah = 96
    d.rectangle([36, ay, W - 36, ay + ah], fill=NAVY)
    d.text((52, ay + 10), "ALSO TODAY", font=fnt(SANS_B, 19),
           fill=(250, 205, 60))
    strip = ("Trump authorises US military aid to Syria  \u2022  Pentagon: "
             "China recently tested a space weapon  \u2022  Zelenskyy meets "
             "US forces chief in Europe  \u2022  UN: evidence of war crimes "
             "in the Lebanon conflict  \u2022  Nvidia's Jensen Huang faces "
             "Congress  \u2022  200+ migrants dead off the African coast  "
             "\u2022  India deploys 20 warships to protect trade  \u2022  "
             "Haiti opens a new public hospital")
    block(d, 52, ay + 36, strip, fnt(SANS_R, 16), W - 104, fill=WHITE,
          leading=20, limit=3)

    # ---- footer ----
    foot = ("All stories as reported on Thursday 3 December 2026  \u2022  "
            "Sources: Reuters, AP, AFP, Bloomberg  \u2022  Page 1")
    centred(d, W / 2, ay + ah + 12, foot, fnt(SANS_R, 15), GREY)

    img.save("entry.png", optimize=True)
    print("saved entry.png", img.size)


if __name__ == "__main__":
    main()
