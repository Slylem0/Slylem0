"""Generate assets/year.svg and assets/year-narrow.svg: my year as `git log --graph`.

Run by hand after adding an entry: python scripts/gen_year.py assets
"""
import sys
from html import escape

OUT = sys.argv[1]
C = {'bg': '#1b1f27', 'edge': '#434c5e', 'text': '#d8dee9', 'snow': '#eceff4', 'dim': '#8a93a5',
     'blue': '#5faafa', 'yellow': '#ebcb8b', 'orange': '#e08a6d', 'green': '#a3be8c'}
LANE = {'build': (0, 'blue'), 'compete': (1, 'yellow'), 'community': (2, 'orange')}
FONT = ("'JetBrains Mono', 'JetBrainsMono Nerd Font', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, "
        "Consolas, 'DejaVu Sans Mono', monospace")
# newest first: date, lane, ref, title, detail
LOG = [
    ('Dec', 'community', 'HEAD', 'Leader, AWS Student Builder Group Univalle', '38 team events, 1,800+ registrations'),
    ('Dec 4', 'build', '', 're:Invent Watch & Build Tuluá goes live', '100+ people at once, 6,732 requests, 0 server errors'),
    ('Nov', 'compete', 'won', 'Think Big challenge', 'AWS Community Leadership Summit, Bogotá'),
    ('Nov 7', 'build', '', 'SEE YOU SPACE BUILDER', 'my portfolio, with a desktop hidden inside'),
    ('Nov 2', 'build', '', 'Ojo de Dios Cali', 'live aircraft over my city'),
    ('Oct', 'compete', 'won x3', 'Qollab × IonQ Quantum Hackathon', 'local round: Quantum Unlocked, Impact, Documentation'),
    ('Oct', 'build', '', "Grandma's Bouncer", 'AWS Agent Experience Hackathon'),
    ('Oct 3', 'community', 'talk', 'AWS Community Day Perú, Lima', 'CI/CD with GitHub Actions and AWS'),
    ('Sep 21', 'build', '', 'Shaggy Barber, first commit', 'freelance, for a barbershop in Buga'),
    ('Aug', 'build', 'cert', 'AWS Certified Cloud Practitioner', 'next: Solutions Architect Associate'),
    ('Jun', 'compete', '7th', 'AWS AI League', ''),
    ('Jan', 'community', '', 'Programming tutor at Univalle', 'until July: imperative, OOP, events, functional'),
]


def tx(x, y, s, col, size, bold=False):
    return (f'<text x="{x:.1f}" y="{y}" fill="{C[col]}" font-size="{size}"{" font-weight=\"700\"" if bold else ""} '
            f'xml:space="preserve">{escape(s)}</text>')


def draw(name, w, size, wrap):
    cw, gap = size * .6, 22 if not wrap else 14
    row = 58 if wrap else 46
    x0, top = 26 if not wrap else 20, 74
    gx = lambda lane: x0 + LANE[lane][0] * gap
    xd = x0 + 2 * gap + (24 if not wrap else 16)          # date column
    xt = xd + (7.5 * cw if not wrap else 0)
    ys = [top + i * row for i in range(len(LOG))]
    h = ys[-1] + row + 4
    o = [tx(x0 - 8, 34, '❯ ', 'green', size, True) + tx(x0 - 8 + 2 * cw, 34, 'git log --graph --since=2026' if wrap else 'git log --graph --author=pablo --since=2026', 'text', size)]
    # lanes: every branch leaves the trunk under its first commit and joins it again at the next build
    base = ys[-1] + row - 18
    o.append(f'<path d="M{gx("build")} {ys[0] + 24}V{base}" stroke="{C["blue"]}" stroke-width="2.4" fill="none"/>')
    for lane in ('compete', 'community'):
        idx = [i for i, e in enumerate(LOG) if e[1] == lane]
        a, b, col, g0, g1 = ys[idx[0]], ys[idx[-1]], C[LANE[lane][1]], gx('build'), gx(lane)
        o.append(f'<path d="M{g1} {a}V{b}C{g1} {b + 18} {g0} {b + 8} {g0} {b + 26}" stroke="{col}" stroke-width="2.4" fill="none"/>')
        if idx[0]:
            o.append(f'<path d="M{g1} {a}C{g1} {a - 20} {g0} {a - 10} {g0} {a - 28}" stroke="{col}" stroke-width="2.4" fill="none"/>')
        else:
            o.append(f'<path d="M{g0} {a + 26}C{g0} {a + 8} {g1} {a + 18} {g1} {a}" stroke="{C["blue"]}" stroke-width="2.4" fill="none"/>')
    for y, (date, lane, ref, title, detail) in zip(ys, LOG):
        col = LANE[lane][1]
        o.append(f'<circle cx="{gx(lane)}" cy="{y}" r="6" fill="{C[col] if ref else C["bg"]}" stroke="{C[col]}" stroke-width="2.4"/>')
        if wrap:
            o.append(tx(xd, y - 8, date, 'dim', size - 1.5))
            if ref:
                o.append(tx(xd + (len(date) + 1) * cw, y - 8, f'({ref})', col, size - 1.5, True))
            o.append(tx(xd, y + 9, title, 'snow', size, True) + tx(xd, y + 25, detail, 'dim', size - 2))
        else:
            o.append(tx(xd, y + 5, date, 'dim', size) + tx(xt, y + 5, title, 'snow', size, True))
            if ref:
                o.append(tx(xt + (len(title) + 1.2) * cw, y + 5, f'({ref})', col, size, True))
            o.append(tx(xt, y + 22, detail, 'dim', size - 2))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="My 2026 as a git log">'
           f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="10" fill="{C["bg"]}" stroke="{C["edge"]}" stroke-width="1.6"/>'
           f'<g font-family="{FONT}">{"".join(o)}</g></svg>\n')
    open(f'{OUT}/{name}.svg', 'w', encoding='utf-8').write(svg)


draw('year', 846, 15, False)
draw('year-narrow', 400, 12.5, True)
