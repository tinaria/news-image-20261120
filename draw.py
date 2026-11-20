"""Draw THE WORLD front page for Friday 20 November 2026.

A dense broadsheet: masthead, dot-matrix world map, five lead stories
with decks, and 45 compact headlines in three columns. Pillow + DejaVu
only; fully deterministic (fixed text, fixed fonts, no randomness, no
network). Run: python3 draw.py -> entry.png (JPEG, 1024x1024).
"""

import hashlib

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (255, 255, 255)
INK = (18, 18, 18)
NAVY = (24, 54, 88)
RED = (176, 32, 32)
GREY = (88, 88, 88)
RULE = (160, 160, 160)
FAINT = (228, 228, 228)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SERIF = FD + "DejaVuSerif.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, font, max_w):
    """Greedy word wrap by pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if font.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_h(font, lines, leading):
    return len(lines) * leading


# --- dot-matrix world map: (row, [(col_start, col_end), ...]) ---
# 78 cols, lon -180..180; 18 rows, lat ~72N..-44S.
MAP = [
    (0, [(4, 18), (27, 31), (48, 70)]),
    (1, [(3, 20), (26, 32), (37, 74)]),
    (2, [(4, 22), (36, 46), (47, 76)]),
    (3, [(5, 24), (37, 47), (48, 77)]),
    (4, [(7, 25), (38, 46), (49, 76)]),
    (5, [(9, 24), (39, 44), (50, 75)]),
    (6, [(11, 23), (37, 48), (52, 74)]),
    (7, [(13, 22), (36, 49), (53, 73)]),
    (8, [(17, 21), (36, 49), (55, 72)]),
    (9, [(23, 29), (37, 49), (58, 70)]),
    (10, [(22, 30), (38, 49), (58, 68)]),
    (11, [(22, 30), (38, 48), (60, 66)]),
    (12, [(23, 29), (39, 48), (63, 70)]),
    (13, [(23, 29), (40, 47), (62, 71)]),
    (14, [(24, 28), (41, 46), (63, 70)]),
    (15, [(24, 28), (42, 45), (64, 69)]),
    (16, [(25, 27), (74, 75)]),
    (17, [(26, 27), (74, 75)]),
]

LEADS = [
    ("SHENZHEN SUMMIT",
     "Trump, Xi and Putin hold first trilateral talks",
     "The three leaders meet on the sidelines of APEC in Shenzhen and adopt "
     "a joint \u201cDeclaration toward Peace\u201d, with the war in Ukraine "
     "at the top of the agenda."),
    ("THE HAGUE",
     "World court finds Myanmar committed genocide",
     "The International Court of Justice rules 9\u20136 that Myanmar\u2019s 2017 "
     "campaign against the Rohingya was genocide."),
    ("WALL STREET",
     "Anthropic soars 17% in record market debut",
     "The Claude maker\u2019s shares close near $97 on the Nasdaq, valuing the "
     "first frontier AI company to go public at about $1.8 trillion."),
    ("MARKETS",
     "Asian stocks slump as Taiwan plunges 2,200 points",
     "Taiwan\u2019s index breaks below 37,000; the S&P 500 falls 2.0% for a "
     "fifth straight loss on AI valuation fears."),
    ("RIYADH",
     "Houthi strike damages Riyadh\u2019s tallest tower",
     "Yemen\u2019s Houthis claim four targets in Saudi Arabia and warn "
     "foreign investors to leave the kingdom at once."),
]

COLUMNS = [
    ("WORLD", [
        "US Senate rejects Iran war-powers resolution, 51\u201348",
        "UK pledges 1,000 drones for Ukraine in \u00a3260m package",
        "US sanctions Comancheros gang and Italy\u2019s \u2019Ndrangheta",
        "Israel urges Trump to resume bombing Iran; he demurs",
        "Denmark ratifies US security deal over Greenland",
        "Europe expects a seat at new Ukraine peace talks soon",
        "EU leaders meet in Dublin on Ukraine security and AI",
        "Spain\u2019s election campaign opens ahead of 29 Nov vote",
        "Iliana Iotova wins Bulgaria\u2019s presidential runoff",
        "India\u2013Japan 2+2: Japanese troops to train in India",
        "UN chief welcomes court\u2019s Myanmar genocide ruling",
        "A record 589m children now live in conflict zones",
        "Haitian police kill 34 gang members in capital raid",
        "Dozens missing after migrant boat capsizes off Senegal",
        "US panel: 880,000 advanced AI chips cleared for China",
    ]),
    ("MARKETS \u00b7 TECH \u00b7 CLIMATE", [
        "Taiwan unveils five rescue measures as stocks slide",
        "S&P 500 falls 2.0% for a fifth straight loss",
        "EU\u2013Mexico deal scraps 95% of farm tariffs",
        "Philippines and Chile sign free-trade deal",
        "OPEC\u2019s share of India\u2019s crude imports falls",
        "ECB warns AI valuations put pensions at risk",
        "Mercedes-Benz halts German investment, may shut plants",
        "13,000 march in Tokyo against Takaichi government",
        "Broadcom patches critical VMware vCenter flaw",
        "Google gives Gemini control of Mac computers",
        "Samsung names Won-Joon Choi to lead mobile division",
        "Brazil\u2019s Senate approves fiscal adjustment package",
        "COP31: fossil fuels cut from draft climate deal",
        "Cyclone Akvan bears down on India\u2019s east coast",
        "Saudi storm warning runs through Tuesday",
    ]),
    ("CULTURE \u00b7 SPORT \u00b7 SOCIETY", [
        "Rosal\u00eda makes history at Latin Grammy Awards",
        "Italy fight back to beat France 3\u20131 in Nations League",
        "Zverev and Alcaraz lead ATP Finals field in Turin",
        "Nicholls hits unbeaten 113 as NZ face India in Wellington",
        "Gordon Ramsay first British chef with Walk of Fame star",
        "\u2018The Year of the Ghost\u2019 wins best film at IDFA",
        "Van Gogh sells for a record $190.4 million",
        "Scaloni renews Argentina contract until 2030",
        "Trump pardons baseball star Pete Rose posthumously",
        "One million Afghan children face deadly malnutrition",
        "US loses measles elimination status, officials say",
        "AI data-centre emissions to rise 70% by 2030, IEA warns",
        "Voyager 1 reaches one light-day from Earth",
        "BepiColombo reaches orbit around Mercury",
        "UNHCR: 2,500 dead or missing on sea routes in 9 months",
    ]),
]


def draw_map(d, x0, y0):
    step = 12
    for row, spans in MAP:
        y = y0 + row * 5 + 2
        for a, b in spans:
            for c in range(a, b + 1):
                x = x0 + c * step + 6
                d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=NAVY)


def draw_lead(d, x, y, w, kicker, head, deck, hsize, dsize):
    kf = F(SANS_B, 12)
    hf = F(SERIF_B, hsize)
    df = F(SANS, dsize)
    d.text((x, y), kicker, font=kf, fill=RED)
    y += 18
    for line in wrap(head, hf, w):
        d.text((x, y), line, font=hf, fill=INK)
        y += hsize + 6
    y += 2
    for line in wrap(deck, df, w):
        d.text((x, y), line, font=df, fill=(52, 52, 52))
        y += dsize + 5
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28
    cw = W - 2 * mx

    # Masthead
    title = "THE WORLD"
    tf = F(SERIF_B, 62)
    tw = tf.getlength(title)
    d.text(((W - tw) / 2, 10), title, font=tf, fill=INK)
    d.line([(mx, 86), (W - mx, 86)], fill=INK, width=2)
    d.line([(mx, 90), (W - mx, 90)], fill=INK, width=1)
    sf = F(SANS_B, 13)
    left = "FRIDAY, 20 NOVEMBER 2026"
    right = "50 STORIES \u00b7 SIX CONTINENTS"
    d.text((mx, 96), left, font=sf, fill=INK)
    d.text((W - mx - sf.getlength(right), 96), right, font=sf, fill=INK)

    # Map strip with label
    lab = F(SANS_B, 11)
    d.text((mx, 114), "THE WORLD AT A GLANCE", font=lab, fill=GREY)
    draw_map(d, mx, 128)
    d.line([(mx, 224), (W - mx, 224)], fill=RULE, width=1)

    # Big lead
    y = draw_lead(d, mx, 234, cw, *LEADS[0], 29, 14)
    d.line([(mx, y + 8), (W - mx, y + 8)], fill=RULE, width=1)

    # Four smaller leads, 2 x 2, rows placed from measured heights
    y0 = y + 20
    colw = (cw - 24) // 2
    row1_end = max(
        draw_lead(d, mx, y0, colw, *LEADS[1], 17, 12),
        draw_lead(d, mx + colw + 24, y0, colw, *LEADS[2], 17, 12),
    )
    row2_y = row1_end + 12
    row2_end = max(
        draw_lead(d, mx, row2_y, colw, *LEADS[3], 17, 12),
        draw_lead(d, mx + colw + 24, row2_y, colw, *LEADS[4], 17, 12),
    )
    y = row2_end + 10
    d.line([(mx, y), (W - mx, y)], fill=INK, width=2)

    # Headline columns
    y += 12
    colw = (cw - 2 * 20) // 3
    hf = F(SANS_B, 13)
    bf = F(SANS_B, 11)
    for i, (name, heads) in enumerate(COLUMNS):
        x = mx + i * (colw + 20)
        d.text((x, y), name, font=hf, fill=NAVY)
        d.line([(x, y + 20), (x + colw, y + 20)], fill=NAVY, width=1)
        yy = y + 28
        for htxt in heads:
            d.rectangle([x, yy + 3, x + 5, yy + 8], fill=RED)
            for line in wrap(htxt, bf, colw - 12):
                d.text((x + 11, yy), line, font=bf, fill=INK)
                yy += 12
            yy += 2
        # column divider
        if i < 2:
            d.line([(x + colw + 10, y), (x + colw + 10, yy)], fill=FAINT, width=1)

    # Footer
    ff = F(SANS, 11)
    foot = ("THE WORLD \u00b7 FRIDAY 20 NOVEMBER 2026 \u00b7 FIFTY STORIES, SIX "
            "CONTINENTS \u00b7 COMPILED FROM THE DAY\u2019S REPORTING")
    d.line([(mx, 1002), (W - mx, 1002)], fill=RULE, width=1)
    d.text(((W - ff.getlength(foot)) / 2, 1008), foot, font=ff, fill=GREY)

    img.save("entry.png", format="JPEG", quality=88, optimize=True)
    data = open("entry.png", "rb").read()
    print("entry.png", len(data), "bytes sha256",
          hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
