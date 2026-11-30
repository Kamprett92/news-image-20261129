#!/usr/bin/env python3
"""Draw THE SUNDAY GLOBE — newspaper front page for 29 November 2026.

Deterministic: fixed fonts, no timestamps, no randomness.
Renders entry.png at 1024x1024. Every text block is measured before it is
drawn; an overflow raises instead of silently clipping (the 28 Nov lesson:
seven grid headlines wrapped to two lines and overflowed their boxes).
"""
import math
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FONT_DIR + "DejaVuSerif-Bold.ttf"
SANS_B = FONT_DIR + "DejaVuSans-Bold.ttf"
SANS = FONT_DIR + "DejaVuSans.ttf"

INK = (18, 18, 18)
PAPER = (250, 246, 235)
ACCENT = (158, 27, 27)      # deep newspaper red
MUTED = (90, 84, 74)
RULE = (120, 110, 96)
LEAD_BG = (255, 255, 255)
CELL_BG = (255, 255, 255)
FLAG_RED = (170, 21, 27)
FLAG_YELLOW = (241, 191, 0)
BOX_NAVY = (38, 52, 84)


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real text measurement."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading, max_lines):
    """Draw lines; raise if the text needs more lines than the box holds."""
    assert len(lines) <= max_lines, (
        "overflow: %d lines, box holds %d: %r" % (len(lines), max_lines, lines))
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def draw_ballot_scene(draw, x0, y0, x1, y1):
    """Flat vector scene: Spanish-flag backdrop, ballot box, falling ballots.

    The scene box is ~200 px tall: the ballot box sits in its lower half,
    slips fall in the upper half, and nothing is drawn past y1.
    """
    # backdrop: pale yellow panel with a red band at the top only
    # (the caption bar occupies the bottom edge)
    draw.rectangle([x0, y0, x1, y1], fill=(250, 236, 190))
    draw.rectangle([x0, y0, x1, y0 + 14], fill=FLAG_RED)
    # falling ballot slips (white, with a red check each); keep clear of
    # the centre column where the half-inserted ballot rises from the box
    slips = [(28, 26, -14), (118, 12, 10), (208, 30, -8), (66, 58, 12),
             (120, 62, -12), (238, 66, 8)]
    for sx, sy, ang in slips:
        # small rotated rectangle: draw as a polygon
        w, h = 34, 22
        cx, cy = x0 + sx, y0 + sy
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        corners = [(-w / 2, -h / 2), (w / 2, -h / 2),
                   (w / 2, h / 2), (-w / 2, h / 2)]
        pts = [(cx + px * ca - py * sa, cy + px * sa + py * ca)
               for px, py in corners]
        draw.polygon(pts, fill=(255, 255, 255), outline=(150, 140, 120))
        draw.line([(cx - 7, cy), (cx - 2, cy + 5), (cx + 8, cy - 6)],
                  fill=FLAG_RED, width=2)
    # ballot box: navy body with a red-yellow-red flag band and a slot on top.
    # Box height 72: 18 px navy strip, then three 18 px flag bands.
    bx0, bx1 = x0 + 58, x1 - 58
    by0, by1 = y0 + 96, y1 - 30
    draw.rectangle([bx0, by0, bx1, by1], fill=BOX_NAVY)
    draw.rectangle([bx0, by0 + 18, bx1, by0 + 36], fill=FLAG_RED)
    draw.rectangle([bx0, by0 + 36, bx1, by0 + 54], fill=FLAG_YELLOW)
    draw.rectangle([bx0, by0 + 54, bx1, by0 + 72], fill=FLAG_RED)
    # slot
    draw.rectangle([bx0 + 62, by0 - 4, bx1 - 62, by0 + 6], fill=(18, 18, 18))
    # one ballot halfway into the slot
    draw.rectangle([bx0 + 92, by0 - 34, bx1 - 92, by0 - 4],
                   fill=(255, 255, 255), outline=(150, 140, 120))
    draw.line([(bx0 + 104, by0 - 19), (bx0 + 112, by0 - 12),
               (bx0 + 126, by0 - 27)], fill=FLAG_RED, width=2)
    # small red seal with a white check, centred on the yellow band
    cx, cy = (bx0 + bx1) // 2, by0 + 45
    draw.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=FLAG_RED)
    draw.line([(cx - 7, cy), (cx - 2, cy + 5), (cx + 8, cy - 6)],
              fill=(255, 255, 255), width=3)
    # caption bar
    draw.rectangle([x0, y1 - 22, x1, y1], fill=(18, 18, 18))
    draw.text((x0 + 8, y1 - 19), "Spain votes: conservatives take power",
              font=font(SANS, 12), fill=(245, 245, 245))


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 24                      # side margin
    cw = W - 2 * mx              # content width = 976

    # ---------- masthead ----------
    mast = font(SERIF_B, 62)
    title = "THE SUNDAY GLOBE"
    tw = d.textlength(title, font=mast)
    d.text(((W - tw) / 2, 6), title, font=mast, fill=INK)
    d.line([mx, 82, W - mx, 82], fill=INK, width=3)
    d.line([mx, 88, W - mx, 88], fill=INK, width=1)
    date_f = font(SANS_B, 17)
    d.text((mx, 94), "SUNDAY 29 NOVEMBER 2026", font=date_f, fill=ACCENT)
    right = "WORLD NEWS IN ONE PAGE  •  19 STORIES"
    rw = d.textlength(right, font=date_f)
    d.text((W - mx - rw, 94), right, font=date_f, fill=MUTED)

    # ---------- lead panel ----------
    ly0, ly1 = 124, 372
    d.rectangle([mx, ly0, W - mx, ly1], fill=LEAD_BG, outline=RULE, width=1)
    d.rectangle([mx, ly0, W - mx, ly0 + 26], fill=ACCENT)
    d.text((mx + 12, ly0 + 4), "LEAD STORY  —  SPAIN",
           font=font(SANS_B, 15), fill=(255, 255, 255))
    # lead text column
    tx, tw_col = mx + 14, 622
    hy = ly0 + 38
    head_f = font(SANS_B, 33)
    head_lines = wrap(d, "Spain swings right, Sánchez concedes",
                      head_f, tw_col)
    hy = draw_lines(d, head_lines, tx, hy, head_f, INK, 38, max_lines=2)
    hy += 6
    body_f = font(SANS, 16)
    body = ("The People's Party won the most seats and, with far-right Vox, "
            "passed the 176-seat majority. PP 133, Socialists 115, Vox 52 — "
            "the right bloc holds 185 seats.")
    blines = wrap(d, body, body_f, tw_col)
    hy = draw_lines(d, blines, tx, hy, body_f, (40, 40, 40), 21, max_lines=3)
    # at-a-glance strip fills the remaining lead space
    gy_line = ly1 - 46
    # the body must end above the glance rule: no overlap, ever
    assert hy <= gy_line - 4, "lead body ends at %d, glance rule at %d" % (hy, gy_line)
    d.line([tx, gy_line, tx + tw_col, gy_line], fill=RULE, width=1)
    glance_f = font(SANS_B, 13)
    glance = ("PP 133  •  PSOE 115  •  VOX 52  •  RIGHT BLOC 185/350  •  "
              "TURNOUT 79.6%  •  VOX IN GOVT FIRST TIME SINCE 1975")
    glines = wrap(d, glance, glance_f, tw_col)
    draw_lines(d, glines, tx, gy_line + 6, glance_f, ACCENT, 17, max_lines=2)
    # lead illustration (right side)
    ix0, ix1 = mx + 14 + tw_col + 12, W - mx - 12
    draw_ballot_scene(d, ix0, ly0 + 38, ix1, ly1 - 12)

    # ---------- 18-story grid ----------
    stories = [
        ("THIRD TANKER HITS MINE",
         "A third tanker hits a mine in the Strait of Hormuz; the US says it "
         "destroyed an Iranian sea drone laying mines. Talks offer on table."),
        ("DUTERTE ON TRIAL AT ICC",
         "Ex-president Rodrigo Duterte, 81, faces crimes-against-humanity "
         "charges over his drug war, which killed thousands."),
        ("EBOLA DEATHS PASS 6,000",
         "6,025 dead in DR Congo, the worst outbreak on record; trials of "
         "two experimental vaccines start Monday."),
        ("GAZA FORCE GETS GO-AHEAD",
         "Israel approves a pilot stabilization force to disarm Hamas; no "
         "reconstruction before that. Unity talks collapse."),
        ("MYANMAR STRIKES KILL 50",
         "Airstrikes kill 50 people over the weekend, adding to the day's "
         "toll from active conflicts."),
        ("UKRAINE: 6 KILLED",
         "Attacks kill at least six; Moscow says 1,000+ drones downed. "
         "Zelenskyy offers a front-line ceasefire."),
        ("PAKISTAN TROOPS TO SAUDI",
         "Pakistan sends troops to bolster Saudi defences as the Houthis "
         "claim a strike on Jeddah port."),
        ("KIM TO VISIT CHINA",
         "Kim Jong Un to make a state visit at Xi's invitation, his second "
         "meeting with Xi this year."),
        ("RIGHT WELCOMES SPAIN VOTE",
         "Trump calls it \u201cgreat news\u201d; Meloni, Le Pen and Milei cheer; "
         "Macron congratulates Feijóo."),
        ("TAIWAN VOTES UNDER PRESSURE",
         "The DPP wins 10 of 22 local races; the opposition holds Taipei "
         "as China sends fighter jets."),
        ("BLACK FRIDAY RECORD $13.1BN",
         "US online spending climbs to a record $13.1 billion, data shows."),
        ("LA QUAKE AFTERSHOCKS",
         "More than 90 aftershocks recorded after the 5.0 quake off "
         "Manhattan Beach."),
        ("BANGLADESH VIOLENCE",
         "Two killed in violence ahead of Sheikh Hasina's return."),
        ("EL NIÑO FLOODS KILL 34",
         "Floods swamp Peru and Ecuador; at least 34 dead in Ecuador."),
        ("COLLEGE BOARD HACKED",
         "Hackers likely used AI tools to access student accounts, exposing "
         "names and email addresses."),
        ("RWANDA ROLLS OUT HIV SHOT",
         "Lenacapavir, an injection that protects against HIV for six "
         "months, begins rolling out."),
        ("TESLA–SPACEX $3.5TN MERGER",
         "Tesla and SpaceX move toward a possible all-stock merger worth "
         "$3.5 trillion."),
        ("BEACH BOYS' MIKE LOVE DIES",
         "A founding member of the Beach Boys, who kept surf vibes alive "
         "for decades, dies at 85."),
    ]
    gx0, gy0 = mx, 384
    cols, rows = 3, 6
    gap = 8
    cell_w = (cw - gap * (cols - 1)) // cols
    grid_h = 996 - gy0
    cell_h = (grid_h - gap * (rows - 1)) // rows
    hf = font(SANS_B, 14)
    bf = font(SANS, 12)
    for i, (headline, body_text) in enumerate(stories):
        r, c = divmod(i, cols)
        x0 = gx0 + c * (cell_w + gap)
        y0 = gy0 + r * (cell_h + gap)
        x1, y1 = x0 + cell_w, y0 + cell_h
        d.rectangle([x0, y0, x1, y1], fill=CELL_BG, outline=RULE, width=1)
        d.rectangle([x0, y0, x1, y0 + 3], fill=ACCENT)
        px, pw = x0 + 8, cell_w - 16
        hlines = wrap(d, headline, hf, pw)
        y = draw_lines(d, hlines, px, y0 + 9, hf, INK, 17, max_lines=1)
        blines = wrap(d, body_text, bf, pw)
        draw_lines(d, blines, px, y + 2, bf, (52, 52, 52), 15, max_lines=3)

    # ---------- footer ----------
    d.line([mx, 1006, W - mx, 1006], fill=RULE, width=1)
    d.text((mx, 1010), "THE SUNDAY GLOBE  •  29 NOVEMBER 2026  •  ONE PAGE, THE WORLD'S NEWS",
           font=font(SANS, 11), fill=MUTED)

    img.save("entry.png", format="PNG", optimize=False)


if __name__ == "__main__":
    main()
