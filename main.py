#!/usr/bin/env python3
"""The World Today - Thursday 3 December 2026.

A one-day newspaper front page summing up the world's news of
Thursday 3 December 2026, drawn with the Python standard library only.

Writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png):
1024x1024 PNG, deterministic, no network, no wall-clock use.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font ----
# Classic 5x7 bitmap font. Each glyph is 7 rows of 5 pixels ('#' = on).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01000", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00000", "00100", "00000", "01100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "11110", "10001", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("00100", "00100", "11110", "00100", "00100", "00100", "00010"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "#": ("01010", "01010", "11111", "01010", "01010", "11111", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "~": ("00000", "00000", "01001", "10110", "00000", "00000", "00000"),
    "^": ("00100", "01010", "10001", "00000", "00000", "00000", "00000"),
}
UNKNOWN = FONT["?"]

# ------------------------------------------------------------- content ----
# 49 distinct, real, date-checked stories from reporting dated 2-3 Dec 2026.
LEADS = [
    ("BUFFETT DIES AT 96",
     "Warren Buffett, the Berkshire Hathaway chairman and the world's most "
     "famous investor, dies aged 96. Tributes pour in from markets, business "
     "and world leaders."),
    ("MICHAEL CAINE DIES AT 93",
     "The British screen legend, twice an Oscar winner, dies aged 93 after a "
     "career stretching from Alfie to Batman."),
    ("KIM JONG UN IN BEIJING",
     "North Korea's leader arrives by armoured train for his first state visit "
     "to China in 15 years, at Xi Jinping's invitation."),
]

# (section, headline, body)
STORIES = [
    ("WORLD", "Russia strikes Kyiv; 25 killed",
     "Russian drones and missiles hit central Kyiv and other cities; the German embassy is damaged."),
    ("WORLD", "UN: war crimes in Lebanon",
     "A UN report finds Israel committed war crimes in Lebanon, the world body says."),
    ("WORLD", "Two MSF staff killed in Gaza",
     "An Israeli strike on a Gaza clinic kills two Doctors Without Borders staff."),
    ("WORLD", "Iran 'used Starlink' in attacks",
     "The Washington Post reports Iran used SpaceX Starlink satellites in attacks on US forces."),
    ("WORLD", "Hormuz mines hit more tankers",
     "Iran says more tankers struck mines near the Strait of Hormuz as Brent crude climbs."),
    ("WORLD", "Settlers burn West Bank churches",
     "Israeli settlers set fire to churches in the occupied West Bank, reports say."),
    ("WORLD", "Aleutian quake, tsunami warning",
     "A magnitude 7.5 quake strikes near Alaska's Aleutian Islands; a tsunami warning is issued."),
    ("WORLD", "Magnitude 6.8 quake hits Mexico",
     "A magnitude 6.8 earthquake rattles southern Mexico and is felt in the capital."),
    ("WORLD", "Myanmar bus crash kills 24",
     "A bus crash in Myanmar kills at least 24 people, including students and staff."),
    ("POLITICS", "India passes Delimitation Bill",
     "The Lok Sabha passes the bill, raising parliament to 850 seats with a 33 percent women's quota."),
    ("POLITICS", "Schumer survives leadership test",
     "Chuck Schumer wins re-election as Senate Majority Leader after a Democratic challenge."),
    ("POLITICS", "Eisenkot nears Israeli coalition",
     "Former military chief Gadi Eisenkot says he is close to forming a new coalition government."),
    ("POLITICS", "US court weighs rifle-ban laws",
     "The US Supreme Court weighs state bans on assault-style rifles."),
    ("POLITICS", "Judge halts Hasan execution",
     "A federal judge temporarily halts the firing-squad execution of Nidal Hasan."),
    ("POLITICS", "Trump offers Turkiye F-35 jets",
     "Trump says the US will provide Turkiye with F-35 jets if it drops its Russian S-400 missiles."),
    ("POLITICS", "Rubio: Ukraine war may spread",
     "Marco Rubio warns the Ukraine war risks spreading into other countries."),
    ("POLITICS", "House passes Epstein files bill",
     "The House passes a bill to release the Epstein records; Lutnick agrees to testify on Nvidia."),
    ("POLITICS", "Hasina sets Dec 16 return date",
     "Ousted leader Sheikh Hasina sets December 16 for her return to Bangladesh."),
    ("ECONOMY", "Sensex falls 852 points",
     "Indian shares fall for a second day as the Sensex drops 852 points to 83,630."),
    ("ECONOMY", "Tata pours cash into Air India",
     "Tata Sons approves an Rs 11,500 crore infusion for Air India after a huge annual loss."),
    ("ECONOMY", "Yen breaks 160 to the dollar",
     "Japan's yen slips past 160 per dollar; Tokyo warns as bond yields top 5 percent."),
    ("ECONOMY", "Dangote refinery jumps on debut",
     "Nigeria's Dangote refinery closes 20 percent above its IPO price on its first trading day."),
    ("ECONOMY", "Ethiopia set for $207m IMF payout",
     "Ethiopia is set to receive $207 million in its next IMF disbursement."),
    ("ECONOMY", "US job openings rise to 7.7m",
     "US job openings rise to 7.7 million, a bright spot for the labour market."),
    ("ECONOMY", "Congo halts cobalt exports",
     "DR Congo, the world's top cobalt producer, halts exports to shore up prices."),
    ("ECONOMY", "Congress clears energy bill",
     "Congress clears a sweeping energy permitting bill, sending it to the president."),
    ("ECONOMY", "Ford recalls 700,000 cars",
     "Ford recalls more than 700,000 cars over potential carbon monoxide leaks."),
    ("TECH & SCIENCE", "China space weapon confirmed",
     "China tested a new space weapon in October, Reuters reports; the Pentagon confirms it."),
    ("TECH & SCIENCE", "Huang faces 12-hour grilling",
     "Nvidia chief Jensen Huang faces 12 hours of questions from US lawmakers over chip exports."),
    ("TECH & SCIENCE", "OpenAI countersues Apple",
     "OpenAI files a countersuit against Apple alleging trade-secret theft."),
    ("TECH & SCIENCE", "Canada hit by suspected AI hack",
     "Canadian government networks suffer a suspected AI-enabled cyberattack."),
    ("TECH & SCIENCE", "Hackers breach Air Force cloud",
     "Hackers breach the US Air Force's Cloud One computing platform, reports say."),
    ("TECH & SCIENCE", "Gaia maps nearly 3 billion stars",
     "The Gaia telescope's new data release maps nearly 3 billion stars and hidden black holes."),
    ("TECH & SCIENCE", "Dire wolf pups Baer and Ghost",
     "Colossal Biosciences expands its engineered canid pack to five animals with two new pups."),
    ("TECH & SCIENCE", "Driverless taxis launch in Vegas",
     "Motional launches a fully driverless robotaxi service in Las Vegas."),
    ("TECH & SCIENCE", "NHS to offer AI heart test",
     "NHS patients in England are to be offered an AI heart test."),
    ("CLIMATE & SPORT", "November first month above 2C",
     "November is the first month on record averaging 2C above pre-industrial temperatures."),
    ("CLIMATE & SPORT", "COP31 ends without a deal",
     "The COP31 climate summit in Antalya ends without agreement on its main text."),
    ("CLIMATE & SPORT", "Warming speeding up, study finds",
     "Global temperatures rose about 0.35C per decade in the past ten years, a study finds."),
    ("CLIMATE & SPORT", "Chinese food wins UNESCO status",
     "Chinese cuisine gains UNESCO cultural heritage status."),
    ("CLIMATE & SPORT", "Word of the Year: 'slopaganda'",
     "Oxford names 'slopaganda' its Word of the Year 2026 as AI-generated propaganda spreads."),
    ("CLIMATE & SPORT", "'Aqua Splash' is 2027 colour",
     "Pantone names 'Aqua Splash' its 2027 Colour of the Year."),
    ("CLIMATE & SPORT", "Pallister sets 800m world record",
     "Australia's Lani Pallister sets an 800m short-course world record in Beijing."),
    ("CLIMATE & SPORT", "African football honours Hakimi",
     "Achraf Hakimi and Tabitha Chawinga win African Player of the Year."),
    ("CLIMATE & SPORT", "Sinner faces knee surgery",
     "Jannik Sinner is to undergo knee surgery and is doubtful for the Australian Open."),
    ("CLIMATE & SPORT", "India-NZ Test ends in a draw",
     "India's second Test against New Zealand ends in a draw; the two-match series finishes 0-0."),
]

MARKETS = ("MARKETS   Brent $93.01   S&P 500 7,401   FTSE 100 10,924   "
           "Sensex 83,631   Yen past 160/$   US 10-yr 5.08%")

# -------------------------------------------------------------- canvas ----
PAPER = (253, 252, 246)
INK = (17, 17, 17)
BODY = (51, 51, 51)
RED = (176, 0, 0)
RULE = (17, 17, 17)
LIGHT = (200, 198, 188)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            if 0 <= yy < self.h:
                for xx in range(x, x + w):
                    if 0 <= xx < self.w:
                        i = (yy * self.w + xx) * 3
                        self.px[i:i + 3] = bytes(c)

    def hline(self, x, y, w, c, thick=1):
        self.rect(x, y, w, thick, c)

    def vline(self, x, y, h, c, thick=1):
        self.rect(x, y, thick, h, c)

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text(self, x, y, s, scale, c, bold=False):
        cx = x
        for ch in s:
            glyph = FONT.get(ch, UNKNOWN)
            for r, row in enumerate(glyph):
                for col, bit in enumerate(row):
                    if bit == "1":
                        for dy in range(scale):
                            for dx in range(scale):
                                self.set(cx + col * scale + dx,
                                         y + r * scale + dy, c)
                                if bold:
                                    self.set(cx + col * scale + dx + 1,
                                             y + r * scale + dy, c)
            cx += 6 * scale
        return cx

    def text_centered(self, y, s, scale, c, bold=False, x0=0, x1=None):
        if x1 is None:
            x1 = self.w
        tw = self.text_width(s, scale)
        self.text((x0 + x1 - tw) // 2, y, s, scale, c, bold)

    def wrap(self, s, max_w, scale):
        """Greedy word wrap; returns list of lines."""
        max_chars = max(1, max_w // (6 * scale))
        words = s.split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = wd if not cur else cur + " " + wd
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                # hard-split overlong words
                while len(wd) > max_chars:
                    lines.append(wd[:max_chars])
                    wd = wd[max_chars:]
                cur = wd
        if cur:
            lines.append(cur)
        return lines


def globe(cv, cx, cy, r, c):
    """Simple wireframe globe: circle, equator, meridians."""
    import math
    for deg in range(0, 360):
        a = math.radians(deg)
        cv.set(int(cx + r * math.cos(a)), int(cy + r * math.sin(a)), c)
        cv.set(int(cx + r * math.cos(a)) + 1, int(cy + r * math.sin(a)), c)
    # equator
    for dx in range(-r, r + 1):
        dy = int(0.35 * r * math.sqrt(max(0.0, 1 - (dx / r) ** 2)))
        cv.set(cx + dx, cy + dy, c)
        cv.set(cx + dx, cy - dy, c)
    # meridians
    for dx in range(-r, r + 1):
        dy = int(r * math.sqrt(max(0.0, 1 - (dx / r) ** 2)))
        x = cx + int(0.45 * dx)
        cv.set(x, cy + dy, c)
        cv.set(x, cy - dy, c)
        x2 = cx + int(0.9 * dx)
        cv.set(x2, cy + int(0.55 * dy), c)
        cv.set(x2, cy - int(0.55 * dy), c)


# -------------------------------------------------------------- layout ----
def draw(cv):
    # --- masthead ---
    cv.hline(0, 0, W, RULE, 4)
    globe(cv, 52, 44, 30, RED)
    cv.text_centered(12, "THE WORLD TODAY", 6, INK, bold=True)
    cv.text_centered(58, "THURSDAY 3 DECEMBER 2026", 3, RED, bold=True)
    cv.text_centered(82, "49 STORIES FROM AROUND THE WORLD  -  POLITICS, WAR, MARKETS, "
                         "SCIENCE, CULTURE AND SPORT", 1, BODY)
    cv.hline(16, 100, W - 32, RULE, 3)
    cv.hline(16, 105, W - 32, RULE, 1)

    # --- lead stories ---
    y = 116
    cv.text(16, y, "TOP OF THE DAY", 2, RED, bold=True)
    y += 30
    lead_w = (W - 32 - 2 * 16) // 3
    for i, (head, body) in enumerate(LEADS):
        x = 16 + i * (lead_w + 16)
        if i:
            cv.vline(x - 8, y, 118, LIGHT, 1)
        lines = cv.wrap(head, lead_w, 2)
        yy = y
        for ln in lines:
            cv.text(x, yy, ln, 2, INK, bold=True)
            yy += 17
        yy += 3
        for ln in cv.wrap(body, lead_w, 1):
            cv.text(x, yy, ln, 1, BODY)
            yy += 10
    y += 112
    cv.hline(16, y, W - 32, RULE, 2)

    # --- markets strip ---
    y += 6
    cv.text(16, y, MARKETS, 1, BODY)
    y += 14
    cv.hline(16, y, W - 32, RULE, 1)

    # --- story grid: 5 columns ---
    sections = []
    seen = []
    for sec, head, body in STORIES:
        if sec not in seen:
            seen.append(sec)
            sections.append((sec, []))
        sections[-1][1].append((head, body))
    grid_top = y + 8
    grid_bottom = 990
    margin, gap = 16, 8
    col_w = (W - 2 * margin - (len(sections) - 1) * gap) // len(sections)
    for ci, (sec, items) in enumerate(sections):
        x = margin + ci * (col_w + gap)
        if ci:
            cv.vline(x - gap // 2, grid_top, grid_bottom - grid_top, LIGHT, 1)
        yy = grid_top
        cv.text(x, yy, sec, 2, RED, bold=True)
        yy += 20
        cv.hline(x, yy, col_w, RED, 2)
        yy += 6
        for head, body in items:
            hlines = cv.wrap(head, col_w, 2)
            blines = cv.wrap(body, col_w, 1)
            for ln in hlines:
                cv.text(x, yy, ln, 2, INK, bold=True)
                yy += 15
            yy += 2
            for ln in blines:
                cv.text(x, yy, ln, 1, BODY)
                yy += 8
            yy += 6
        if yy > grid_bottom:
            raise SystemExit("column %s overflows grid by %d px"
                             % (sec, yy - grid_bottom))
    # --- footer ---
    cv.hline(16, 996, W - 32, RULE, 2)
    cv.text_centered(1006, "Compiled from reporting dated 2-3 December 2026  |  "
                           "The World Today - one day of world news in a single image",
                     1, BODY)
    return cv


# ------------------------------------------------------------------ png ----
def png_bytes(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw(Canvas(W, H, PAPER)))
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
