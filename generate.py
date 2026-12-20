"""
Generates the animated SVG cards used in README.md.
Edit the DATA section, then run:  python generate.py
"""
from pathlib import Path
from xml.sax.saxutils import escape as esc

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)

# ============================== DATA ==============================
NAME = "Mostafa Emad"
ROLES = ["Health Informatics Specialist", "EHR &amp; Medical Records", "Medical Coding · ICD-10 · DRG",
         "Healthcare Quality &amp; Accreditation", "Healthcare Data &amp; AI"]
CHIPS = ["EHR", "Medical Coding", "Healthcare Quality", "Health Data", "AI"]

NOW = [
    ("01", "Studying Health Administration &amp; IT @ MUST"),
    ("02", "Healthcare quality &amp; medical file management"),
    ("03", "Building an open EHR system"),
    ("04", "Heading toward radiology informatics"),
]

JOURNEY = [
    ("Now", "Health Admin &amp; IT (HAIT)", "Misr University for Science &amp; Technology"),
    ("Work", "Quality &amp; Medical Files", "Healthy Co. for Quality &amp; Env. Services"),
    ("B.Sc.", "Medical Equipment Technology", "October 6 University · CGPA 3.65"),
]

FOCUS = [
    ("records", "EHR &amp; Records", "Workflows · data quality"),
    ("code", "Medical Coding", "ICD-10-CM · PCS · MS-DRG"),
    ("check", "Healthcare Quality", "Accreditation · audits · KPIs"),
    ("chart", "Health Data", "Analytics · dashboards · AI"),
]

PROJECTS = [
    ("ehr", "EHR System", "Electronic Health Record app for managing patients, visits and medical history.",
     ["TypeScript", "Web", "EHR"], "#14b8a6"),
    ("healthy-quality", "Healthy Quality", "Website for healthcare quality, accreditation and environmental services.",
     ["HTML", "CSS", "Quality"], "#0ea5e9"),
    ("moh-checker", "MOH Licensing Checker", "Automated monitoring of healthcare-facility licensing status.",
     ["Python", "Django", "Automation"], "#6366f1"),
    ("rfid-wristband", "RFID Patient Wristband", "Real-time patient identification and tracking with RFID.",
     ["ESP32", "FastAPI", "IoT"], "#f43f5e"),
]

SOCIALS = [
    ("linkedin", "LinkedIn", "mostafaemad", "#0a66c2"),
    ("email", "Email", "mhnd8fthy@gmail.com", "#ea4335"),
    ("github", "GitHub", "mostafa93205", "#e6edf3"),
]

# ============================== THEME =============================
BG1, BG2 = "#0b1220", "#0f2233"
CARD = "#0f172a"
BORDER = "#1e3a4c"
TEXT, MUTED = "#e6edf3", "#8ba3b8"
TEAL, SKY, INDIGO = "#14b8a6", "#0ea5e9", "#6366f1"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
MONO = "'Fira Code', 'SFMono-Regular', Consolas, monospace"

ECG = "0,40 60,40 75,40 82,30 90,40 104,40 110,48 118,6 126,62 134,40 150,40 162,32 176,40 240,40"


def ecg_path(x0, y0, width, scale=1.0):
    """Repeat the ECG beat across a width."""
    pts, x = [], 0
    beat = [tuple(map(float, p.split(","))) for p in ECG.split()]
    while x < width:
        for px, py in beat:
            if x + px * scale > width:
                break
            pts.append(f"{x0 + x + px*scale:.1f},{y0 + (py-40)*scale:.1f}")
        x += 240 * scale
    return " ".join(pts)


def svg(w, h, body, style=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
<style>
text{{font-family:{FONT};}}
.mono{{font-family:{MONO};}}
@keyframes fadeUp{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}
@keyframes draw{{to{{stroke-dashoffset:0}}}}
@keyframes pulse{{0%,100%{{opacity:1}}50%{{opacity:.35}}}}
@keyframes ring{{0%{{r:5;opacity:.8}}100%{{r:14;opacity:0}}}}
@keyframes shimmer{{from{{transform:translateX(-200px)}}to{{transform:translateX(900px)}}}}
.fu{{opacity:0;animation:fadeUp .7s ease forwards}}
{style}
</style>
{body}
</svg>"""


def card_bg(w, h, accent=TEAL, rid="g"):
    return f"""<defs>
<linearGradient id="{rid}bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG1}"/><stop offset="1" stop-color="{BG2}"/></linearGradient>
<linearGradient id="{rid}sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="{rid}clip"><rect width="{w}" height="{h}" rx="16"/></clipPath>
</defs>
<g clip-path="url(#{rid}clip)">
<rect width="{w}" height="{h}" fill="url(#{rid}bg)"/>
<rect width="160" height="{h}" fill="url(#{rid}sh)" style="animation:shimmer 6s linear infinite"/>
<rect width="{w}" height="3" fill="{accent}"/>
</g>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="15.5" stroke="{BORDER}"/>"""


ICONS = {
    "records": '<rect x="-11" y="-13" width="22" height="26" rx="3" stroke="{c}" stroke-width="2"/><path d="M-6 -5h12M-6 1h12M-6 7h7" stroke="{c}" stroke-width="2" stroke-linecap="round"/>',
    "code": '<path d="M-5 -9 -13 0l8 9M5 -9 13 0l-8 9" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    "check": '<path d="M0 -13 11 -8v7c0 7-5 12-11 14-6-2-11-7-11-14v-7z" stroke="{c}" stroke-width="2" stroke-linejoin="round"/><path d="m-5 0 4 4 7-8" stroke="{c}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    "chart": '<path d="M-12 12h24" stroke="{c}" stroke-width="2" stroke-linecap="round"/><rect x="-10" y="0" width="5" height="9" rx="1" fill="{c}"/><rect x="-2" y="-7" width="5" height="16" rx="1" fill="{c}"/><rect x="6" y="-12" width="5" height="21" rx="1" fill="{c}"/>',
    "linkedin": '<rect x="-11" y="-11" width="22" height="22" rx="4" fill="{c}"/><path d="M-6 -2v8M-6 -6v.1M-1 6v-8M-1 1c0-2 1.5-3.2 3.3-3.2S6 -1 6 1v5" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>',
    "email": '<rect x="-12" y="-9" width="24" height="18" rx="3" stroke="{c}" stroke-width="2"/><path d="m-11 -7 11 8 11-8" stroke="{c}" stroke-width="2" stroke-linejoin="round"/>',
    "github": '<path d="M0-12a12 12 0 0 0-3.8 23.4c.6.1.8-.3.8-.6v-2.1c-3.3.7-4-1.6-4-1.6-.6-1.4-1.3-1.8-1.3-1.8-1.1-.7.1-.7.1-.7 1.2.1 1.8 1.2 1.8 1.2 1.1 1.8 2.8 1.3 3.5 1 .1-.8.4-1.3.8-1.6-2.7-.3-5.5-1.3-5.5-5.9 0-1.3.5-2.4 1.2-3.2-.1-.3-.5-1.5.1-3.2 0 0 1-.3 3.3 1.2a11.5 11.5 0 0 1 6 0c2.3-1.5 3.3-1.2 3.3-1.2.7 1.7.2 2.9.1 3.2.8.8 1.2 1.9 1.2 3.2 0 4.6-2.8 5.6-5.5 5.9.4.4.8 1.1.8 2.2v3.3c0 .3.2.7.8.6A12 12 0 0 0 0-12z" fill="{c}"/>',
}


def icon(name, x, y, c):
    return f'<g transform="translate({x} {y})">{ICONS[name].format(c=c)}</g>'


# ============================== CARDS =============================
def hero():
    w, h = 840, 280
    n = len(ROLES)
    dur = n * 2.6
    roles = ""
    for i, r in enumerate(ROLES):
        roles += (f'<text x="48" y="150" class="mono" font-size="20" font-weight="600" fill="{TEAL}" opacity="0" '
                  f'style="animation:role{i} {dur}s infinite">&gt; {r}<tspan fill="{TEXT}" style="animation:pulse 1s steps(1) infinite">▌</tspan></text>')
    kf = ""
    for i in range(n):
        a, b = i / n * 100, (i + 1) / n * 100
        kf += (f"@keyframes role{i}{{0%{{opacity:0}}{a:.2f}%{{opacity:0;transform:translateY(6px)}}"
               f"{a+2:.2f}%{{opacity:1;transform:translateY(0)}}{b-2:.2f}%{{opacity:1;transform:translateY(0)}}"
               f"{b:.2f}%{{opacity:0;transform:translateY(-6px)}}100%{{opacity:0}}}}\n")
    chips, cx = "", 48
    for i, c in enumerate(CHIPS):
        cw = len(c) * 8 + 26
        chips += (f'<g class="fu" style="animation-delay:{.6+i*.12:.2f}s"><rect x="{cx}" y="192" width="{cw}" height="30" rx="15" '
                  f'fill="{TEAL}" fill-opacity=".1" stroke="{TEAL}" stroke-opacity=".45"/>'
                  f'<text x="{cx+cw/2}" y="212" text-anchor="middle" font-size="13" font-weight="600" fill="{TEXT}">{c}</text></g>')
        cx += cw + 10
    ecg = ecg_path(0, 262, w, 0.6)
    grid = "".join(f'<path d="M{x} 0V{h}" stroke="#fff" stroke-opacity=".03"/>' for x in range(0, w, 28)) + \
           "".join(f'<path d="M0 {y}H{w}" stroke="#fff" stroke-opacity=".03"/>' for y in range(0, h, 28))
    body = f"""{card_bg(w, h, TEAL, 'h')}
<g clip-path="url(#hclip)">{grid}
<polyline points="{ecg}" stroke="{TEAL}" stroke-opacity=".55" stroke-width="2" fill="none" stroke-linejoin="round"
 stroke-dasharray="2600" stroke-dashoffset="2600" style="animation:draw 4s linear infinite"/>
<circle cx="700" cy="40" r="130" fill="{SKY}" fill-opacity=".07"/>
<circle cx="820" cy="250" r="90" fill="{INDIGO}" fill-opacity=".08"/>
</g>
<g class="fu"><text x="48" y="62" font-size="16" fill="{MUTED}">Hi there, I'm</text></g>
<g class="fu" style="animation-delay:.2s"><text x="46" y="110" font-size="46" font-weight="800" fill="{TEXT}">{NAME}</text></g>
{roles}
{chips}
<g transform="translate(690 112)">
  <circle r="54" fill="{TEAL}" fill-opacity=".12" stroke="{TEAL}" stroke-opacity=".5" stroke-width="2"/>
  <circle r="54" fill="none" stroke="{TEAL}" stroke-width="2" style="transform-box:fill-box;transform-origin:center;animation:beat 1.6s ease-out infinite"/>
  <path d="M-10 -32h20v22h22v20h-22v22h-20v-22h-22v-20h22z" fill="{TEAL}" style="transform-box:fill-box;transform-origin:center;animation:heart 1.6s ease-in-out infinite"/>
</g>
<g transform="translate(792 30)"><circle r="5" fill="#22c55e"/><circle r="5" fill="none" stroke="#22c55e" stroke-width="2" style="animation:ring 1.6s ease-out infinite"/></g>
<text x="780" y="35" text-anchor="end" font-size="12" fill="{MUTED}">Open to opportunities</text>"""
    style = kf + "@keyframes beat{0%{transform:scale(1);opacity:.7}100%{transform:scale(1.35);opacity:0}}\n" \
                 "@keyframes heart{0%,100%{transform:scale(1)}15%{transform:scale(1.12)}30%{transform:scale(.96)}45%{transform:scale(1.06)}}"
    return svg(w, h, body, style)


def section(title, sub):
    w, h = 840, 60
    body = f"""<text x="0" y="30" font-size="24" font-weight="800" fill="{TEXT}">{title}</text>
<text x="0" y="52" font-size="13" fill="{MUTED}">{sub}</text>
<rect x="{w-300}" y="22" width="300" height="2" rx="1" fill="{BORDER}"/>
<rect x="{w-300}" y="22" width="80" height="2" rx="1" fill="{TEAL}" style="animation:slide 3s ease-in-out infinite alternate"/>"""
    return svg(w, h, body, "@keyframes slide{from{transform:translateX(0)}to{transform:translateX(220px)}}")


def now_card():
    w, h = 410, 230
    rows = ""
    for i, (e, t) in enumerate(NOW):
        y = 82 + i * 36
        c = [TEAL, SKY, INDIGO, "#f59e0b"][i % 4]
        rows += (f'<g class="fu" style="animation-delay:{.2+i*.15:.2f}s"><rect x="26" y="{y-16}" width="22" height="22" rx="6" fill="{c}" fill-opacity=".15"/>'
                 f'<text x="37" y="{y}" text-anchor="middle" font-size="12" font-weight="800" fill="{c}">{e}</text>'
                 f'<text x="60" y="{y}" font-size="14" fill="{TEXT}">{t}</text></g>')
    body = f"""{card_bg(w, h, SKY, 'n')}
<text x="26" y="42" font-size="12" font-weight="700" letter-spacing="2" fill="{SKY}">CURRENTLY</text>
<circle cx="378" cy="38" r="4" fill="#22c55e" style="animation:pulse 1.4s infinite"/>
{rows}"""
    return svg(w, h, body)


def journey_card():
    w, h = 410, 230
    rows = f'<path d="M38 70V200" stroke="{BORDER}" stroke-width="2"/>' \
           f'<path d="M38 70V200" stroke="{TEAL}" stroke-width="2" stroke-dasharray="130" stroke-dashoffset="130" style="animation:draw 1.6s ease forwards"/>'
    for i, (tag, title, place) in enumerate(JOURNEY):
        y = 76 + i * 56
        rows += (f'<g class="fu" style="animation-delay:{.3+i*.25:.2f}s"><circle cx="38" cy="{y}" r="6" fill="{BG1}" stroke="{TEAL}" stroke-width="2.5"/>'
                 f'<text x="58" y="{y+5}" font-size="14" font-weight="700" fill="{TEXT}">{title}</text>'
                 f'<text x="58" y="{y+24}" font-size="12" fill="{MUTED}">{place}</text>'
                 f'<text x="386" y="{y+5}" text-anchor="end" class="mono" font-size="11" fill="{TEAL}">{tag}</text></g>')
    body = f"""{card_bg(w, h, TEAL, 'j')}
<text x="26" y="42" font-size="12" font-weight="700" letter-spacing="2" fill="{TEAL}">JOURNEY</text>
{rows}"""
    return svg(w, h, body)


def focus_card():
    w, h = 840, 150
    cols = [TEAL, SKY, INDIGO, "#f59e0b"]
    tiles = ""
    tw = (w - 48 - 3 * 14) / 4
    for i, (ic, t, s) in enumerate(FOCUS):
        x = 24 + i * (tw + 14)
        c = cols[i]
        tiles += (f'<g class="fu" style="animation-delay:{.15*i:.2f}s">'
                  f'<rect x="{x}" y="24" width="{tw}" height="102" rx="12" fill="{c}" fill-opacity=".07" stroke="{c}" stroke-opacity=".35"/>'
                  f'<circle cx="{x+34}" cy="58" r="20" fill="{c}" fill-opacity=".14"/>'
                  + icon(ic, x + 34, 58, c) +
                  f'<text x="{x+16}" y="100" font-size="15" font-weight="700" fill="{TEXT}">{t}</text>'
                  f'<text x="{x+16}" y="117" font-size="11.5" fill="{MUTED}">{s}</text></g>')
    return svg(w, h, card_bg(w, h, INDIGO, 'f') + tiles)


def wrap(text, n):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        if len(cur) + len(wd) + 1 > n:
            lines.append(cur); cur = wd
        else:
            cur = (cur + " " + wd).strip()
    return lines + [cur]


def project_card(slug, title, desc, tags, accent):
    w, h = 410, 170
    lines = "".join(f'<text x="26" y="{82+i*19}" font-size="13" fill="{MUTED}">{esc(l)}</text>' for i, l in enumerate(wrap(desc, 52)[:2]))
    chips, cx = "", 26
    for t in tags:
        cw = len(t) * 7 + 20
        chips += (f'<rect x="{cx}" y="124" width="{cw}" height="24" rx="12" fill="{accent}" fill-opacity=".12"/>'
                  f'<text x="{cx+cw/2}" y="140" text-anchor="middle" class="mono" font-size="11" fill="{accent}">{t}</text>')
        cx += cw + 8
    body = f"""{card_bg(w, h, accent, 'p')}
<circle cx="34" cy="42" r="8" fill="{accent}" fill-opacity=".2"/><circle cx="34" cy="42" r="4" fill="{accent}"/>
<text x="52" y="48" font-size="18" font-weight="800" fill="{TEXT}">{esc(title)}</text>
<text x="384" y="47" text-anchor="end" font-size="18" fill="{accent}" style="animation:nudge 1.8s ease-in-out infinite">→</text>
{lines}
{chips}"""
    return svg(w, h, body, "@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(4px)}}")


def social_card(ic, label, handle, color):
    w, h = 270, 70
    body = f"""{card_bg(w, h, color, 's')}
<circle cx="38" cy="37" r="20" fill="{color}" fill-opacity=".14"/>
{icon(ic, 38, 37, color)}
<text x="70" y="33" font-size="15" font-weight="700" fill="{TEXT}">{label}</text>
<text x="70" y="51" font-size="12" class="mono" fill="{MUTED}">{esc(handle)}</text>"""
    return svg(w, h, body)


def footer():
    w, h = 840, 140
    ecg = ecg_path(0, 124, w, 0.4)
    body = f"""{card_bg(w, h, TEAL, 'ft')}
<g clip-path="url(#ftclip)"><polyline points="{ecg}" stroke="{TEAL}" stroke-opacity=".5" stroke-width="2" fill="none"
 stroke-dasharray="2600" stroke-dashoffset="2600" style="animation:draw 5s linear infinite"/></g>
<text x="{w/2}" y="58" text-anchor="middle" font-size="26" font-weight="800" fill="{TEXT}">Better data <tspan fill="{TEAL}">→</tspan> better care</text>
<text x="{w/2}" y="84" text-anchor="middle" font-size="13" fill="{MUTED}">Thanks for visiting — let's build the future of healthcare together.</text>"""
    return svg(w, h, body)


# ============================== WRITE =============================
files = {
    "hero.svg": hero(),
    "now.svg": now_card(),
    "journey.svg": journey_card(),
    "focus.svg": focus_card(),
    "h-focus.svg": section("Health Informatics Focus", "Where healthcare meets data"),
    "h-projects.svg": section("Featured Projects", "Things I've built at the intersection of care and code"),
    "h-stack.svg": section("Tech Stack", "Tools I use every day"),
    "h-stats.svg": section("GitHub Activity", "Contributions, streaks and languages"),
    "h-connect.svg": section("Let's Connect", "Open to health-informatics roles and collaborations"),
    "footer.svg": footer(),
}
for p in PROJECTS:
    files[f"project-{p[0]}.svg"] = project_card(*p)
for s in SOCIALS:
    files[f"social-{s[0]}.svg"] = social_card(*s)

for name, content in files.items():
    (OUT / name).write_text(content, encoding="utf-8")
print(f"Generated {len(files)} cards in {OUT}")
