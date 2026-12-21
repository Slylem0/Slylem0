"""Generate assets/cards/*.svg: about, wins and featured projects as tiled windows.

Same colours and font as gen_terminal.py. Every project window plays a small
loop of what the project does. SMIL only, which GitHub renders inside <img>.

Usage: python scripts/gen_cards.py <data.json> <out-dir>
"""
import json
import os
import random
import sys
from html import escape

DATA, OUT = sys.argv[1], sys.argv[2]
stars = json.load(open(DATA)).get('stars', {})
os.makedirs(OUT, exist_ok=True)

W = 416
C = {
    'bg': '#1b1f27', 'deep': '#151920', 'band': '#26354b', 'blue': '#5faafa', 'text': '#d8dee9', 'snow': '#eceff4',
    'dim': '#8a93a5', 'subtle': '#4c566a', 'green': '#a3be8c', 'yellow': '#ebcb8b', 'red': '#d0707b',
    'frost': '#88c0d0', 'purple': '#b48ead', 'orange': '#d5795a',
}
FONT = ("'JetBrains Mono', 'JetBrainsMono Nerd Font', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, "
        "Consolas, 'DejaVu Sans Mono', monospace")


def tx(x, y, s, color='text', size=12, bold=False, anchor='start', extra=''):
    b = ' font-weight="700"' if bold else ''
    return (f'<text x="{x}" y="{y}" fill="{C[color]}" font-size="{size}" text-anchor="{anchor}"{b} '
            f'xml:space="preserve">{escape(s)}{extra}</text>')


def anim(attr, values, times, dur, mode='linear'):
    return (f'<animate attributeName="{attr}" values="{";".join(map(str, values))}" '
            f'keyTimes="{";".join(map(str, times))}" dur="{dur}s" repeatCount="indefinite" calcMode="{mode}"/>')


def between(a, b, dur):
    """Visible only from a to b (fractions of the loop)."""
    if a <= 0:
        return anim('opacity', [1, 0], [0, b], dur, 'discrete')
    if b >= 1:
        return anim('opacity', [0, 1], [0, a], dur, 'discrete')
    return anim('opacity', [0, 1, 0], [0, a, b], dur, 'discrete')


def move(points, times, dur):
    return (f'<animateTransform attributeName="transform" type="translate" values="{";".join(points)}" '
            f'keyTimes="{";".join(map(str, times))}" dur="{dur}s" repeatCount="indefinite"/>')


def check(x, y, color='green', s=1.0):
    return (f'<path d="M{x - 5 * s} {y}l{3.5 * s} {4 * s}l{7 * s} {-8 * s}" fill="none" stroke="{C[color]}" '
            f'stroke-width="{2.2 * s}" stroke-linecap="round" stroke-linejoin="round"/>')


def window(name, title, status, color, body, h, label):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="{escape(label, quote=True)}">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d2330"/><stop offset=".55" stop-color="{C['bg']}"/><stop offset="1" stop-color="#1a2232"/></linearGradient>
<linearGradient id="edge" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C[color]}"/><stop offset=".6" stop-color="{C['subtle']}"/><stop offset="1" stop-color="{C[color]}"/></linearGradient>
<clipPath id="scene"><rect x="14" y="40" width="{W - 28}" height="122" rx="6"/></clipPath>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{h - 2}" rx="10" fill="url(#bg)" stroke="url(#edge)" stroke-width="1.6"/>
<g font-family="{FONT}">
{tx(16, 25, '❯', 'green', 12, True)}{tx(30, 25, title, 'dim')}{status}
{body}
</g>
</svg>
'''
    open(f'{OUT}/{name}.svg', 'w', encoding='utf-8').write(svg)


# --- scenes, drawn inside x 14..402, y 40..162 ---------------------------------------------

def passport():
    D, o = 8, []
    for i in range(6):                        # stamps land one by one
        x, y = 52 + (i % 3) * 46, 76 + (i // 3) * 48
        col = C[('orange', 'frost', 'yellow', 'green', 'purple', 'blue')[i]]
        o.append(f'<circle cx="{x}" cy="{y}" r="17" fill="none" stroke="{C["subtle"]}" stroke-dasharray="3 4"/>')
        o.append(f'<g>{between(0.06 + i * 0.09, 0.96, D)}<circle cx="{x}" cy="{y}" r="17" fill="{col}" fill-opacity=".16" '
                 f'stroke="{col}" stroke-width="2"/><circle cx="{x}" cy="{y}" r="12.5" fill="none" stroke="{col}" '
                 f'stroke-opacity=".5"/>{check(x, y, ("orange", "frost", "yellow", "green", "purple", "blue")[i])}</g>')
    random.seed(4)
    for i in range(20):                       # traffic bars breathing
        a = 10 + 34 * (1 - abs(i - 11) / 12) + random.random() * 9
        b = a * (0.65 + random.random() * 0.3)
        x = 196 + i * 9.6
        o.append(f'<rect x="{x:.1f}" y="{112 - a:.1f}" width="6" height="{a:.1f}" rx="1" fill="{C["blue"]}" fill-opacity=".8">'
                 + anim('height', [f'{a:.1f}', f'{b:.1f}', f'{a:.1f}'], [0, .5, 1], 1.6 + i % 4 * .4)
                 + anim('y', [f'{112 - a:.1f}', f'{112 - b:.1f}', f'{112 - a:.1f}'], [0, .5, 1], 1.6 + i % 4 * .4) + '</rect>')
    o.append(f'<line x1="194" y1="113.5" x2="388" y2="113.5" stroke="{C["subtle"]}"/>')
    o.append(tx(195, 138, '6,732', 'snow', 17, True) + tx(195, 153, 'requests', 'dim', 10.5))
    o.append(tx(300, 138, '0', 'green', 17, True) + tx(300, 153, 'server errors', 'dim', 10.5))
    return ''.join(o)


def barber():
    D = 7
    o = ['<clipPath id="pole"><rect x="42" y="62" width="26" height="78"/></clipPath><g clip-path="url(#pole)">'
         f'<rect x="42" y="62" width="26" height="78" fill="{C["snow"]}"/><g>']
    for i in range(-2, 8):
        y = 48 + i * 16
        o.append(f'<path d="M40 {y + 14}l30 -16v8l-30 16z" fill="{C["red"] if i % 2 else C["blue"]}"/>')
    o.append('<animateTransform attributeName="transform" type="translate" values="0 0;0 -32" dur="2.4s" repeatCount="indefinite"/></g></g>')
    for y in (54, 140):
        o.append(f'<rect x="37" y="{y}" width="36" height="8" rx="3" fill="{C["dim"]}"/>')
    times = ['9:00', '9:40', '10:20', '11:00', '2:00', '2:40', '3:20', '4:00', '4:40']
    booked = {0, 3, 5, 7}
    for i, h in enumerate(times):
        x, y = 100 + (i % 3) * 98, 52 + (i // 3) * 27
        on = i in booked
        o.append(f'<rect x="{x}" y="{y}" width="90" height="21" rx="4" fill="{C["band"] if on else C["deep"]}" '
                 f'stroke="{C["blue"] if on else C["subtle"]}" stroke-opacity="{.55 if on else 1}"/>'
                 + tx(x + 45, y + 15, h, 'blue' if on else 'dim', 11, anchor='middle'))
    x, y = 198, 79                            # 2:00 pm gets booked, then someone else tries
    o.append(f'<g>{between(.22, .96, D)}<rect x="{x}" y="{y}" width="90" height="21" rx="4" fill="#2c3a33" stroke="{C["green"]}" stroke-width="1.5"/>'
             + tx(x + 38, y + 15, '2:00', 'green', 11, True, 'middle').replace('2:00', times[4]) + check(x + 66, y + 11, 'green', .8) + '</g>')
    o.append(f'<g>{between(0, .22, D)}{tx(100, 151, "booking 2:00 ...", "dim", 11)}</g>')
    o.append(f'<g opacity="0">{between(.22, .58, D)}{tx(100, 151, "booked, reminder set on WhatsApp", "green", 11)}</g>')
    o.append(f'<g opacity="0">{between(.58, .96, D)}{tx(100, 151, "second try on 2:00: already taken", "red", 11)}</g>')
    return ''.join(o)


def constancia():
    D, o = 8, []
    for x, lab, t in ((62, 'worker', .1), (190, 'client', .3)):
        o.append(f'<circle cx="{x}" cy="78" r="9" fill="{C["frost"]}"/><path d="M{x - 17} 108a17 16 0 0 1 34 0z" fill="{C["frost"]}"/>'
                 + tx(x, 126, lab, 'dim', 11, anchor='middle')
                 + f'<g>{between(t, .97, D)}<circle cx="{x + 19}" cy="70" r="10" fill="#2c3a33" stroke="{C["green"]}" stroke-width="1.5"/>{check(x + 18, 70, "green", .85)}</g>')
    o.append(f'<path d="M92 94H160" stroke="{C["subtle"]}" stroke-width="2" stroke-dasharray="4 5">'
             + anim('stroke-dashoffset', [18, 0], [0, 1], 1) + '</path>')
    o.append(tx(126, 85, '$', 'yellow', 13, True, 'middle'))
    o.append(f'<path d="M222 94H262m-7 -6l7 6l-7 6" fill="none" stroke="{C["subtle"]}" stroke-width="2"/>')
    o.append(tx(126, 150, 'both sides confirm', 'dim', 11, anchor='middle'))
    random.seed(11)                           # a QR-looking certificate, not a real code
    n, s, x0, y0 = 17, 4.8, 286, 54
    qr = [f'<rect x="{x0 - 5}" y="{y0 - 5}" width="{n * s + 10:.1f}" height="{n * s + 10:.1f}" rx="4" fill="{C["snow"]}"/>']
    finder = lambda r, c: next(((r - a, c - b) for a, b in ((0, 0), (0, n - 5), (n - 5, 0)) if 0 <= r - a < 5 and 0 <= c - b < 5), None)
    for r in range(n):
        for c in range(n):
            f = finder(r, c)
            on = (f[0] in (0, 4) or f[1] in (0, 4) or f == (2, 2)) if f else random.random() < .48
            if on:
                qr.append(f'<rect x="{x0 + c * s:.1f}" y="{y0 + r * s:.1f}" width="{s + .2:.1f}" height="{s + .2:.1f}" fill="{C["bg"]}"/>')
    o.append(f'<g opacity=".14">{"".join(qr)}{anim("opacity", [.14, 1, .14], [0, .5, .97], D, "discrete")}</g>')
    o.append(f'<g opacity="0">{between(.55, .97, D)}<rect x="{x0 - 9}" y="{y0 - 4}" width="{n * s + 18:.1f}" height="2.5" fill="{C["green"]}">'
             + anim('y', [y0 - 4, y0 + n * s + 2, y0 - 4], [0, .5, 1], 2) + '</rect></g>')
    o.append(f'<g opacity="0">{between(.55, .97, D)}{tx(x0 + n * s / 2, 156, "verified", "green", 11, True, "middle")}</g>')
    return ''.join(o)


def space():
    D, o = 9, []
    random.seed(23)
    for i in range(70):
        x, y, r = random.uniform(16, 400), random.uniform(42, 160), random.choice((.7, .9, 1.3))
        a = f'{random.uniform(.25, .8):.2f}'
        tw = anim('opacity', [a, .1, a], [0, .5, 1], random.choice((2.5, 3.5, 5))) if i % 3 == 0 else ''
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{C["snow"]}" opacity="{a}">{tw}</circle>')
    o.append(f'<g opacity="0"><path d="M0 0l46 -14" stroke="{C["snow"]}" stroke-width="1.4"/>'
             + move(['400 40', '400 40', '60 150', '60 150'], [0, .02, .12, 1], D) + anim('opacity', [0, 1, 0], [0, .02, .12], D, 'discrete') + '</g>')
    cx, cy = 208, 101
    nodes = [(96, 80, 'yes', 'green', .2), (208, 60, 'yes', 'green', .32), (320, 80, 'no', 'red', .44)]
    for x, y, v, col, t in nodes:
        o.append(f'<path d="M{x} {y}L{cx} {cy + 36}" stroke="{C["blue"]}" stroke-opacity=".45" stroke-dasharray="3 5">'
                 + anim('stroke-dashoffset', [16, 0], [0, 1], 1.2) + '</path>')
    for x, y, v, col, t in nodes:
        hexa = ' '.join(f'{x + dx},{y + dy}' for dx, dy in ((0, -17), (15, -8.5), (15, 8.5), (0, 17), (-15, 8.5), (-15, -8.5)))
        o.append(f'<polygon points="{hexa}" fill="{C["deep"]}" stroke="{C["blue"]}" stroke-width="1.6"/>')
        o.append(f'<circle cx="{x}" cy="{y}" r="4" fill="{C["blue"]}">{between(0, t, D)}{anim("r", [3, 6, 3], [0, .5, 1], 1.1)}</circle>')
        o.append(f'<g opacity="0">{between(t, .96, D)}<polygon points="{hexa}" fill="{C[col]}" fill-opacity=".2" stroke="{C[col]}" stroke-width="1.8"/>'
                 + tx(x, y + 4, v, col, 11, True, 'middle') + '</g>')
    box = f'<rect x="{cx - 66}" y="{cy + 27}" width="132" height="24" rx="5" fill="{C["deep"]}" stroke="{C["subtle"]}"/>'
    o.append(box + f'<g>{between(0, .55, D)}{tx(cx, cy + 43, "cores voting", "dim", 11, anchor="middle")}</g>')
    o.append(f'<g opacity="0">{between(.55, .96, D)}{tx(cx, cy + 43, "2 of 3: approved", "green", 11, True, "middle")}</g>')
    return ''.join(o)


def bouncer():
    D = 6

    def mail(col):
        return (f'<rect x="-17" y="-11" width="34" height="22" rx="3" fill="{C["deep"]}" stroke="{C[col]}" stroke-width="1.8"/>'
                f'<path d="M-16 -9L0 3L16 -9" fill="none" stroke="{C[col]}" stroke-width="1.8"/>')
    o = [f'<path d="M30 78H386M30 124H386" stroke="{C["subtle"]}" stroke-dasharray="2 6"/>']
    o.append(f'<g>{move(["48 78", "48 78", "172 78", "90 60", "60 60"], [0, .05, .4, .55, 1], D)}'
             f'{anim("opacity", [1, 1, 0, 0], [0, .72, .82, 1], D)}{mail("red")}</g>')
    o.append(f'<g>{move(["48 124", "48 124", "322 124", "322 124"], [0, .2, .75, 1], D)}'
             f'{anim("opacity", [1, 1, 0, 0], [0, .74, .8, 1], D)}{mail("green")}</g>')
    o.append(f'<path d="M212 56l28 10v26c0 22 -12 36 -28 45c-16 -9 -28 -23 -28 -45v-26z" fill="{C["bg"]}" stroke="{C["blue"]}" stroke-width="2.2"/>')
    o.append(f'<g>{between(0, .4, D)}{tx(212, 102, "guard", "blue", 11, True, "middle")}</g>')
    o.append(f'<g opacity="0">{between(.4, .62, D)}<path d="M212 56l28 10v26c0 22 -12 36 -28 45c-16 -9 -28 -23 -28 -45v-26z" fill="{C["red"]}" fill-opacity=".25" stroke="{C["red"]}" stroke-width="2.4"/>'
             + tx(212, 102, 'scam', 'red', 11, True, 'middle') + '</g>')
    o.append(f'<g opacity="0">{between(.62, 1, D)}{check(211, 97, "green", 1.7)}</g>')
    # the assistant
    o.append(f'<rect x="338" y="82" width="42" height="34" rx="8" fill="{C["band"]}" stroke="{C["frost"]}" stroke-width="1.8"/>'
             f'<path d="M359 82v-9" stroke="{C["frost"]}" stroke-width="1.8"/><circle cx="359" cy="70" r="3" fill="{C["frost"]}"/>'
             f'<circle cx="351" cy="98" r="3" fill="{C["snow"]}"/><circle cx="367" cy="98" r="3" fill="{C["snow"]}"/>')
    o.append(tx(359, 152, 'assistant', 'dim', 11, anchor='middle') + tx(56, 152, 'inbox', 'dim', 11, anchor='middle'))
    return ''.join(o)


def display():
    D, o = 9, []
    A, B = (82, 56, 104, 66), (230, 56, 104, 66)

    def mon(m):
        x, y, w, h = m
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{C["deep"]}" stroke="{C["dim"]}" stroke-width="1.8"/>'
                f'<path d="M{x + w / 2} {y + h}v8m-16 0h32" stroke="{C["dim"]}" stroke-width="1.8"/>')

    def tiles(m, cols):
        x, y, w, h = m[0] + 6, m[1] + 6, m[2] - 12, m[3] - 12
        return (f'<rect x="{x}" y="{y}" width="{w * .56:.1f}" height="{h}" rx="2.5" fill="{C[cols[0]]}"/>'
                f'<rect x="{x + w * .6:.1f}" y="{y}" width="{w * .4:.1f}" height="{h * .46:.1f}" rx="2.5" fill="{C[cols[1]]}"/>'
                f'<rect x="{x + w * .6:.1f}" y="{y + h * .54:.1f}" width="{w * .4:.1f}" height="{h * .46:.1f}" rx="2.5" fill="{C[cols[2]]}"/>')
    one, two = ('blue', 'frost', 'purple'), ('green', 'yellow', 'orange')
    o.append(mon(A) + mon(B))
    modes = [('duplicate', one, one), ('extend', one, two), ('second only', None, one)]
    for i, (lab, a, b) in enumerate(modes):
        s = between(i / 3, (i + 1) / 3, D)
        o.append(f'<g opacity="{1 if i == 0 else 0}">{s}{tiles(A, a) if a else tx(134, 93, "off", "subtle", 12, anchor="middle")}{tiles(B, b)}</g>')
        x = 82 + i * 90
        wd = (82, 66, 96)[i]
        x = (77, 169, 245)[i]
        o.append(tx(x + wd / 2, 153, lab, 'dim', 11, anchor='middle'))
        o.append(f'<g opacity="{1 if i == 0 else 0}">{s}<rect x="{x}" y="139" width="{wd}" height="20" rx="4" fill="{C["band"]}" stroke="{C["blue"]}"/>'
                 + tx(x + wd / 2, 153, lab, 'snow', 11, True, 'middle') + '</g>')
    return ''.join(o)


# --- project windows -------------------------------------------------------------------------
LIVE = 'live'
n = stars.get('omarchy-display-switch')
PROJECTS = [
    ('reinvent', 'reinvent-tulua', LIVE, 'orange', passport, 're:Invent Watch & Build Tuluá',
     ['Digital passport for a community event, built in', '4 weeks by a team of 3. 100+ people at once.'],
     'Go  Lambda  DynamoDB  CloudFront  Terraform'),
    ('barber', 'shaggy-barber', LIVE, 'blue', barber, 'Shaggy Barber',
     ['Booking for a real barbershop: no double booking,', 'passwordless accounts, admin panel with MFA.'],
     'TypeScript  CDK  Lambda  DynamoDB  Cognito'),
    ('constancia', 'constancia', LIVE, 'green', constancia, 'Constancia',
     ['Informal workers show their income with payments', 'both sides confirm, and a QR anyone can check.'],
     'Next.js  Amplify Gen 3  Postgres  Bedrock'),
    ('space', 'portafolio', LIVE, 'purple', space, 'SEE YOU SPACE BUILDER',
     ['My portfolio: a secret tiling desktop, and three', 'AI cores that vote on any question.'],
     'Astro  Amplify  Lambda  Bedrock  DynamoDB'),
    ('bouncer', 'grandmas-bouncer', 'demo', 'red', bouncer, "Grandma's Bouncer",
     ['Stops scam emails from hijacking an AI assistant', "that pays a 72-year-old's bills."],
     'Python  Strands Agents  Decider 2B  Bedrock'),
    ('display', 'omarchy-display-switch', f'★ {n}' if n else 'QML', 'frost', display, 'Omarchy Display Switch',
     ['Win+P for Hyprland. Scale and rotation are', 'remembered for each display.'],
     'QML  Shell  Hyprland'),
]
for name, path, st, col, scene, title, desc, stack in PROJECTS:
    if st == LIVE:
        dot = f'<circle cx="362" cy="21" r="3.5" fill="{C["green"]}">{anim("opacity", [1, .25, 1], [0, .5, 1], 2)}</circle>'
        status = dot + tx(400, 25, st, 'green', 12, anchor='end')
    else:
        status = tx(400, 25, st, 'yellow' if '★' in st else 'frost', 12, anchor='end')
    body = (f'<rect x="14" y="40" width="{W - 28}" height="122" rx="6" fill="{C["deep"]}"/><g clip-path="url(#scene)">{scene()}</g>'
            + tx(16, 188, title, 'snow', 15, True) + ''.join(tx(16, 210 + i * 18, s, 'text') for i, s in enumerate(desc))
            + tx(16, 254, stack, col, 11.5))
    window(name, f'~/projects/{path}', status, col, body, 270, f'{title}. {" ".join(desc)} {stack}')

# --- about and wins ----------------------------------------------------------------------------
ABOUT = [('studying', ['Systems Engineering,', 'Universidad del Valle']), ('certified', ['AWS Certified Cloud Practitioner']),
         ('community', ['AWS Student Builder Group Leader']), ('focus', ['serverless backends on AWS,', 'AI agents on Amazon Bedrock,', 'Linux tooling']),
         ('into', ['math, logic, algorithms,', 'cybersecurity, a bit of quantum']), ('next', ['AWS Solutions Architect Associate'])]
y, b = 54, []
for k, vals in ABOUT:
    b.append(tx(16, y, k + ':', 'blue', 12, True))
    for v in vals:
        b.append(tx(104, y, v, 'text'))
        y += 18
    y += 3
b.append(tx(16, y + 4, '❯', 'green', 12, True) + f'<rect x="30" y="{y - 7}" width="8" height="14" fill="{C["snow"]}">{anim("opacity", [1, 0], [0, .5], 1.1, "discrete")}</rect>')
window('about', 'cat about.yaml', '', 'blue', ''.join(b), 286, 'About me')

WINS = [('3x', 'yellow', 'Qollab × IonQ Quantum Hackathon', 'Best of Quantum Unlocked, Most Impact, Best Docs'),
        ('1st', 'orange', 'Think Big challenge', 'AWS Community Leadership Summit, Bogotá'),
        ('7th', 'frost', 'AWS AI League', '2026'),
        ('talk', 'purple', 'AWS Community Day Perú', 'CI/CD with GitHub Actions and AWS'),
        ('lead', 'green', 'AWS Student Builder Group Univalle', '38 team events, 1,800+ registrations in 2026')]
b = []
for i, (tag, col, a, d) in enumerate(WINS):
    y = 44 + i * 47
    b.append(f'<rect x="14" y="{y}" width="46" height="36" rx="5" fill="{C[col]}" fill-opacity=".14" stroke="{C[col]}" stroke-opacity=".7">'
             + anim('fill-opacity', [.14, .14, .5, .14, .14], [0, round(i * .15 + .02, 2), round(i * .15 + .08, 2), round(i * .15 + .18, 2), 1], 6) + '</rect>'
             + tx(37, y + 23, tag, col, 14, True, 'middle') + tx(72, y + 15, a, 'snow', 12.5, True) + tx(72, y + 32, d, 'dim', 11))
window('wins', 'cat wins.log', tx(400, 25, '2026', 'yellow', 12, anchor='end'), 'yellow', ''.join(b), 286, 'Wins of 2026')
print(f'{OUT}: {len(PROJECTS) + 2} windows')
