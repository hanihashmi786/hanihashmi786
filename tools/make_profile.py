"""Build the profile's sections out of contribution squares, in the Gold theme.

    python tools/make_profile.py   (run from the repo root; needs Pillow)

Writes:
  assets/hero.svg    pixel-square "HANI", the GitHub avatar turned into gold
                     pixels, the peeking cat; everything lights up square by square
  assets/about.svg   `git log --graph` of real milestones, drawn line by line
  assets/stack.svg   `ls ~/stack`: logo tiles that pop in one at a time
  assets/links/*.svg buttons for the links row under the README

Animations are CSS with `animation-fill-mode: both`, so if a viewer can't run
them every square simply shows, and `prefers-reduced-motion` turns them off.
"""
import base64
import hashlib
import io
import random
import re
import time
import urllib.request
from html import escape
from pathlib import Path

from PIL import Image, ImageOps

from make_banner import (BG, PANEL, CURRENT, FG, MUTED, COMMENT, OK,
                         TL_RED, TL_YELLOW, TL_GREEN, font_face, cat_back, cat_tail, cat_paws)

USER = "hanihashmi786"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ICONS = Path(__file__).resolve().parent / "icons"
W = 1280
EMPTY = "#1E1E1F"
# Red, like the contribution-square look it is modelled on; the cat matches it.
RED = "#FF3B3B"
REDS = ["#2A1414", "#4D1A1C", "#8E2025", "#C9262C", RED, "#FF9A94"]  # dark → bright

BUILD = """
  .sq { animation: on .32s ease-out both; }
  .row { animation: rise .5s cubic-bezier(.2,.7,.2,1) both; }
  .tile { animation: pop .45s cubic-bezier(.2,.9,.3,1.25) both; transform-box: fill-box; transform-origin: center; }
  .draw { stroke-dasharray: 2000; animation: draw 2.4s ease-in-out both; }
  @keyframes on { from { opacity: 0 } to { opacity: 1 } }
  @keyframes rise { from { opacity: 0; transform: translateY(10px) } to { opacity: 1; transform: none } }
  @keyframes pop { from { opacity: 0; transform: scale(.6) } to { opacity: 1; transform: none } }
  @keyframes draw { from { stroke-dashoffset: 2000 } to { stroke-dashoffset: 0 } }
  @media (prefers-reduced-motion: reduce) { .sq, .row, .tile, .draw { animation: none } }
"""


def fetch(urls, binary=True):
    last = None
    for _ in range(3):
        for u in urls:
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 profile-build"})
                return urllib.request.urlopen(req, timeout=40).read()
            except Exception as e:
                last = e
        time.sleep(2)
    raise SystemExit(f"could not fetch {urls[0]}: {last}")


def window(h, title, body, fonts, desc, extra_defs="", top=0):
    """The shared frame: a dark window with traffic lights, like the banner."""
    y0 = top
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-labelledby="t d">
  <title id="t">{escape(title)}</title>
  <desc id="d">{escape(desc)}</desc>
  <defs><style>{fonts}{BUILD}</style>{extra_defs}</defs>
  <rect y="{y0}" width="{W}" height="{h - y0}" rx="16" fill="{BG}"/>
  <path d="M0 {y0 + 16} a16 16 0 0 1 16 -16 H{W - 16} a16 16 0 0 1 16 16 V{y0 + 44} H0 z" fill="{PANEL}"/>
  <line x1="0" y1="{y0 + 44}" x2="{W}" y2="{y0 + 44}" stroke="{CURRENT}"/>
  <circle cx="24" cy="{y0 + 22}" r="6" fill="{TL_RED}"/><circle cx="42" cy="{y0 + 22}" r="6" fill="{TL_YELLOW}"/><circle cx="60" cy="{y0 + 22}" r="6" fill="{TL_GREEN}"/>
  <text x="84" y="{y0 + 27}" font-family="JetBrains Mono" font-size="14" fill="{MUTED}">{escape(title)}</text>
  {body}
  <rect x=".6" y="{y0 + .6}" width="{W - 1.2}" height="{h - y0 - 1.2}" rx="15.4" fill="none" stroke="{CURRENT}" stroke-width="1.2"/>
</svg>
'''


def section_head(x, y, name, cmd):
    return (f'<rect x="{x}" y="{y - 12}" width="12" height="12" rx="2" fill="{RED}"/>'
            f'<text x="{x + 22}" y="{y}" font-family="JetBrains Mono" font-weight="700" font-size="17" fill="{FG}">{escape(name)}'
            f'<tspan font-weight="400" fill="{COMMENT}" font-size="14">   {escape(cmd)}</tspan></text>')


# --- hero -----------------------------------------------------------------
FONT5x7 = {
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
}


def pixel_name(word, x0, y0, step, size, delay0):
    cols = [""] * 7
    for i, ch in enumerate(word):
        for r in range(7):
            cols[r] += ("0" if i else "") + FONT5x7[ch][r]
    rows = ["0" * (len(cols[0]) + 2)] + ["0" + c + "0" for c in cols] + ["0" * (len(cols[0]) + 2)]
    rnd = random.Random(7)
    out = []
    for r, line in enumerate(rows):
        for c, bit in enumerate(line):
            x, y = x0 + c * step, y0 + r * step
            if bit == "1":
                fill = REDS[5] if rnd.random() < .18 else REDS[4]
                d = delay0 + c * 0.045 + r * 0.02
                out.append(f'<rect class="sq" style="animation-delay:{d:.2f}s" x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{fill}"/>')
            else:
                fill = REDS[0] if rnd.random() < .05 else EMPTY
                out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="3" fill="{fill}"/>')
    return "".join(out), len(rows[0]) * step, len(rows) * step


def pixel_avatar(x0, y0, n, step, size, delay0):
    png = fetch([f"https://github.com/{USER}.png?size=200", f"https://avatars.githubusercontent.com/{USER}?s=200"])
    img = ImageOps.autocontrast(Image.open(io.BytesIO(png)).convert("L"), cutoff=2).resize((n, n), Image.LANCZOS)
    px = list(img.tobytes())
    lo, hi = min(px), max(px)
    rnd = random.Random(11)
    order = list(range(n * n))
    rnd.shuffle(order)
    rank = {cell: i for i, cell in enumerate(order)}
    out = []
    for i, v in enumerate(px):
        r, c = divmod(i, n)
        t = (v - lo) / max(hi - lo, 1)
        lvl = min(len(REDS) - 1, int(t * len(REDS)))
        fill = EMPTY if t < .1 else REDS[lvl]
        d = delay0 + rank[i] / (n * n) * 1.8
        out.append(f'<rect class="sq" style="animation-delay:{d:.2f}s" x="{x0 + c * step}" y="{y0 + r * step}" '
                   f'width="{size}" height="{size}" rx="1.5" fill="{fill}"/>')
    return "".join(out)


def hero():
    top = 92                                   # room above the window for the cat
    H = 582
    body = []
    body.append(f'<rect x="36" y="{top + 72}" width="302" height="302" rx="10" fill="#0E0E0E" stroke="{CURRENT}"/>')
    body.append(pixel_avatar(42, top + 78, 29, 10, 9, 0.1))
    name, nw, nh = pixel_name("HANI", 372, top + 72, 30, 25, 0.6)
    body.append(name)
    ty = top + 72 + nh + 40
    body.append(f'<text class="row" style="animation-delay:2.3s" x="372" y="{ty}" font-family="Poppins" font-weight="700" '
                f'font-size="30" fill="{FG}">Hani Mustafa Hashmi</text>')
    body.append(f'<text class="row" style="animation-delay:2.5s" x="374" y="{ty + 34}" font-family="JetBrains Mono" font-size="17" fill="{MUTED}">'
                f'<tspan fill="{RED}">&gt;</tspan> Product Developer · Software Engineer · <tspan fill="{RED}">Python</tspan> at the core, '
                f'<tspan fill="{RED}">AI</tspan> at the edge</text>')
    body.append(f'<g class="row" style="animation-delay:2.7s"><circle cx="381" cy="{ty + 62}" r="6.5" fill="none" stroke="{COMMENT}" stroke-width="1.6"/>'
                f'<circle cx="381" cy="{ty + 62}" r="2" fill="{COMMENT}"/>'
                f'<text x="396" y="{ty + 67}" font-family="JetBrains Mono" font-size="14" fill="{COMMENT}">Riyadh, Saudi Arabia</text>'
                f'<circle cx="590" cy="{ty + 62}" r="4" fill="{OK}"/><text x="602" y="{ty + 67}" font-family="JetBrains Mono" '
                f'font-size="14" fill="{COMMENT}">open to work</text></g>')
    cat = cat_back(1170, top - 32, eye_col=RED, ear_col="#E0565B", nose_col="#C9262C")
    paws = cat_tail(1196, top - 4) + cat_paws(1170, top + 4)
    fonts = "".join([font_face("Poppins", 700, "Hani Mustafa Hashmi"),
                     font_face("JetBrains Mono", 400, "> Product Developer · Software Engineer · Python at the core, AI at the edge "
                               "Riyadh, Saudi Arabia open to work ~/hani README.md"),
                     ])
    svg = window(H, "~/hani · README.md", "\n  ".join(body), fonts,
                 "Hani Mustafa Hashmi, Product Developer and Software Engineer in Riyadh. The name HANI is drawn in "
                 "gold contribution squares and the profile photo is rebuilt from gold pixels.", top=top)
    # the cat sits half behind the window's top edge: tail and head behind, paws in front
    svg = svg.replace(f'<rect y="{top}"', f'{cat}\n  <rect y="{top}"', 1)
    svg = svg.replace("\n</svg>", f"\n  {paws}\n</svg>")
    return svg


# --- about: git log --graph ---------------------------------------------
LOG = [
    ("(HEAD → main)", "Product Developer @ Abdulaziz Turki Al Otaishan Co. · 4 production platforms, Saudi market", "Oct 2025"),
    ("", "learning: agentic AI in Python · tool calling, RAG, evals", "now"),
    ("", "freelance: full-stack builds alongside, for clients in KSA and Pakistan", "Oct 2025"),
    ("", "Mars BPO: shipped Call Loom, Break Portal, Data Scrubber, Dial Loom, Taskio", "Jul 2024"),
    ("", "fyp: brain-tumor detection · 4 CNNs on MRI, 99.1% val accuracy", "2024"),
    ("", "Focal Technologies: React dashboard, React Native store app, MERN e-commerce", "Sep 2023"),
    ("", "SOFTOO: JavaScript / Node.js internship", "Jul 2023"),
    ("", "init: BS Software Engineering @ CUST, Islamabad", "2020"),
]


def about():
    x0, y0, step = 56, 120, 42
    body = [section_head(36, 88, "about", "git log --graph --oneline")]
    last_y = y0 + (len(LOG) - 1) * step
    body.append(f'<path class="draw" d="M{x0} {y0} V{last_y}" stroke="{RED}" stroke-width="3" stroke-linecap="round" fill="none"/>')
    for i, (ref, msg, when) in enumerate(LOG):
        y = y0 + i * step
        h = hashlib.sha1(msg.encode()).hexdigest()[:7]
        d = 0.3 + i * 0.28
        head = i == 0
        dot = (f'<circle cx="{x0}" cy="{y}" r="8" fill="{BG}" stroke="{RED}" stroke-width="3"/>' if head else
               f'<rect x="{x0 - 6}" y="{y - 6}" width="12" height="12" rx="2" fill="{RED}"/>')
        refs = f'<tspan fill="{RED}" font-weight="700">{escape(ref)} </tspan>' if ref else ""
        body.append(f'<g class="row" style="animation-delay:{d:.2f}s">{dot}'
                    f'<text x="{x0 + 26}" y="{y + 5}" font-family="JetBrains Mono" font-size="15" fill="{FG}">'
                    f'<tspan fill="{COMMENT}">{h} </tspan>{refs}{escape(msg)}</text>'
                    f'<text x="{W - 36}" y="{y + 5}" text-anchor="end" font-family="JetBrains Mono" font-size="13" fill="{COMMENT}">{escape(when)}</text></g>')
    H = last_y + 50
    text = "".join(r + m + w for r, m, w in LOG) + "about git log --graph --oneline 0123456789abcdef ~/hani"
    fonts = "".join([font_face("JetBrains Mono", 400, text), font_face("JetBrains Mono", 700, text)])
    desc = "Career timeline as a git log: " + "; ".join(f"{m} ({w})" for _, m, w in LOG) + "."
    return window(H, "~/hani · about", "\n  ".join(body), fonts, desc)


# --- stack: logo tiles -----------------------------------------------------
# (name, devicon path, simple-icons fallback slug, brand hex, fix) — fix: "white" for dark logos, "invert" for Next.js
STACK = [
    ("Python", "python/python-original", "python", "3776AB", ""), ("Django", "django/django-plain", "django", "44B78B", "white"),
    ("Flask", "flask/flask-original", "flask", "FFFFFF", "white"), ("Node.js", "nodejs/nodejs-original", "nodedotjs", "5FA04E", ""),
    ("Express", "express/express-original", "express", "FFFFFF", "white"), ("TypeScript", "typescript/typescript-original", "typescript", "3178C6", ""),
    ("JavaScript", "javascript/javascript-original", "javascript", "F7DF1E", ""), ("React", "react/react-original", "react", "61DAFB", ""),
    ("React Native", "react/react-original", "react", "61DAFB", ""), ("Next.js", "nextjs/nextjs-original", "nextdotjs", "FFFFFF", "invert"),
    ("Angular", "angular/angular-original", "angular", "DD0031", ""), ("Tailwind", "tailwindcss/tailwindcss-original", "tailwindcss", "06B6D4", ""),
    ("Redux", "redux/redux-original", "redux", "764ABC", ""), ("HTML5", "html5/html5-original", "html5", "E34F26", ""),
    ("CSS3", "css3/css3-original", "css", "1572B6", ""), ("Electron", "electron/electron-original", "electron", "9FEAF9", ""),
    ("PostgreSQL", "postgresql/postgresql-original", "postgresql", "4169E1", ""), ("MySQL", "mysql/mysql-original", "mysql", "4479A1", ""),
    ("MongoDB", "mongodb/mongodb-original", "mongodb", "47A248", ""), ("Redis", "redis/redis-original", "redis", "DC382D", ""),
    ("SQLite", "sqlite/sqlite-original", "sqlite", "0F80CC", ""), ("Firebase", "firebase/firebase-original", "firebase", "FFCA28", ""),
    ("TensorFlow", "tensorflow/tensorflow-original", "tensorflow", "FF6F00", ""), ("Keras", "keras/keras-original", "keras", "D00000", ""),
    ("NumPy", "numpy/numpy-original", "numpy", "4DABCF", ""), ("Jupyter", "jupyter/jupyter-original", "jupyter", "F37626", ""),
    ("Git", "git/git-original", "git", "F05032", ""), ("GitHub", "github/github-original", "github", "FFFFFF", "white"),
    ("Docker", "docker/docker-original", "docker", "2496ED", ""), ("AWS", "amazonwebservices/amazonwebservices-original-wordmark", "", "FF9900", "white"),
    ("VS Code", "vscode/vscode-original", "", "007ACC", ""), ("Linux", "linux/linux-original", "linux", "FCC624", ""),
]


def logo(devicon, slug, hexcol):
    """A data URI for the logo: Devicon (multi-colour) if it can be had, else Simple Icons in brand colour."""
    ICONS.mkdir(exist_ok=True)
    name = devicon.split("/")[-1].replace("amazonwebservices", "aws")
    cached = ICONS / f"{name}.svg"
    if not cached.exists():
        try:
            cached.write_bytes(fetch([f"https://cdn.jsdelivr.net/npm/devicon@2.16.0/icons/{devicon}.svg",
                                      f"https://unpkg.com/devicon@2.16.0/icons/{devicon}.svg"]))
        except SystemExit:
            if not slug:
                raise
            si = ICONS / f"si-{slug}.svg"
            if not si.exists():
                si.write_bytes(fetch([f"https://cdn.jsdelivr.net/npm/simple-icons@13.21.0/icons/{slug}.svg",
                                      f"https://unpkg.com/simple-icons@13.21.0/icons/{slug}.svg"]))
            path = re.search(r'<path d="([^"]+)"', si.read_text(encoding="utf-8")).group(1)
            cached.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path fill="#{hexcol}" d="{path}"/></svg>',
                              encoding="utf-8")
    return "data:image/svg+xml;base64," + base64.b64encode(cached.read_bytes()).decode()


def stack():
    cols, gap, pad = 8, 12, 36
    tw = (W - 2 * pad - (cols - 1) * gap) / cols
    th = 108
    y0 = 112
    body = [section_head(36, 88, "stack", f"ls ~/stack | wc -l   → {len(STACK)}")]
    for i, (name, dev, slug, hexcol, fix) in enumerate(STACK):
        r, c = divmod(i, cols)
        x, y = pad + c * (tw + gap), y0 + r * (th + gap)
        f = {"white": ' filter="url(#white)"', "invert": ' filter="url(#invert)"'}.get(fix, "")
        d = 0.2 + i * 0.06
        body.append(f'<g class="tile" style="animation-delay:{d:.2f}s">'
                    f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="{th}" rx="12" fill="#161617" stroke="#2D2D2D" stroke-width="1.2"/>'
                    f'<image x="{x + tw / 2 - 22:.1f}" y="{y + 18}" width="44" height="44" href="{logo(dev, slug, hexcol)}"{f}/>'
                    f'<text x="{x + tw / 2:.1f}" y="{y + 88}" text-anchor="middle" font-family="Poppins" font-weight="600" '
                    f'font-size="14" fill="{FG}">{escape(name)}</text></g>')
    rows = -(-len(STACK) // cols)
    H = int(y0 + rows * (th + gap) - gap + 36)
    defs = ('<filter id="white"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>'
            '<filter id="invert"><feColorMatrix type="matrix" values="-1 0 0 0 1  0 -1 0 0 1  0 0 -1 0 1  0 0 0 1 0"/></filter>')
    fonts = "".join([font_face("Poppins", 600, "".join(n for n, *_ in STACK)),
                     font_face("JetBrains Mono", 400, f"stack ls ~/stack | wc -l → {len(STACK)} ~/hani"),
                     font_face("JetBrains Mono", 700, "stack")])
    desc = "Tech stack: " + ", ".join(n for n, *_ in STACK) + "."
    return window(H, "~/hani · stack", "\n  ".join(body), fonts, desc, extra_defs=defs)


# --- link buttons ------------------------------------------------------------
# (file, label, subtitle, icon): the portfolio's own "H" favicon, then the real
# LinkedIn and GitHub marks (Devicon); GitHub's black mark is turned white.
LINKS = [("portfolio", "Portfolio", "hanihashmi.vercel.app", ("file:portfolio-h.svg", "")),
         ("linkedin", "LinkedIn", "in/hanihashmi", ("linkedin/linkedin-original", "")),
         ("github", "GitHub", "@hanihashmi786", ("github/github-original", "white"))]


def link_icon(spec):
    src, fix = spec
    if src.startswith("file:"):
        data = (ICONS / src[5:]).read_bytes()
        return "data:image/svg+xml;base64," + base64.b64encode(data).decode(), fix
    return logo(src, "", "FFFFFF"), fix


def link_button(label, sub, icon):
    w, h = 300, 64
    href, fix = link_icon(icon)
    filt = ('<filter id="white"><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1 0"/></filter>'
            if fix == "white" else "")
    fonts = "".join([font_face("Poppins", 600, label), font_face("JetBrains Mono", 400, sub)])
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}: {escape(sub)}">
  <defs><style>{fonts}</style>{filt}</defs>
  <rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="12" fill="{BG}" stroke="{CURRENT}" stroke-width="1.5"/>
  <image x="18" y="{h / 2 - 14}" width="28" height="28" href="{href}"{' filter="url(#white)"' if fix == "white" else ""}/>
  <text x="58" y="29" font-family="Poppins" font-weight="600" font-size="17" fill="{FG}">{escape(label)}</text>
  <text x="58" y="48" font-family="JetBrains Mono" font-size="13" fill="{COMMENT}">{escape(sub)}</text>
  <text x="{w - 20}" y="39" text-anchor="end" font-family="JetBrains Mono" font-size="18" fill="{RED}">&#8599;</text>
</svg>
'''


def main():
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "links").mkdir(exist_ok=True)
    for name, build in (("hero", hero), ("about", about), ("stack", stack)):
        (ASSETS / f"{name}.svg").write_text(build(), encoding="utf-8")
        print(f"wrote assets/{name}.svg ({(ASSETS / f'{name}.svg').stat().st_size // 1024} KB)")
    for key, label, sub, icon in LINKS:
        (ASSETS / "links" / f"{key}.svg").write_text(link_button(label, sub, icon), encoding="utf-8")
    print("wrote assets/links/*.svg")


if __name__ == "__main__":
    main()
