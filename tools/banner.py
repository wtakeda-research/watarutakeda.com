"""Hand-drawn style banner for every page (original illustration).

A stained-glass Tucson sunset over Mt. Lemmon (the Catalina Highway winding up to a cell tower on the peak), a sun drawn as a phononic crystal sending out sound waves,  a small red-tailed plane, and a dog and cat watching it all from a rock. Bold outlines, flat colours,
and a slight wobble so the lines feel drawn by hand.
"""
from __future__ import annotations

import math
import re

# Colour themes. "sunset" is the original drawing; others recolour it in one pass.
THEMES = {
    "sunset": {},
    "redblue": {
        "#1b1320": "#1b2a5e",  # outlines -> deep navy
        "#2f4fb5": "#ffffff",  # sky
        "#e8408f": "#e9eef9",
        "#f58a1f": "#ffffff",
        "#ffcf3f": "#f8e9e9",
        "#ffd93b": "#9e1b24",  # sun, road -> dark red
        "#f2702a": "#ffffff",  # sun lattice holes
        "#7b3fa8": "#2c4a9a",  # back ridge
        "#4c2a7a": "#1d2f6b",  # front ridge
        "#e0892f": "#f6ecea",  # desert floor
        "#3fa35b": "#ffffff",  # saguaros
        "#fff6e6": "#ffffff",  # clouds, observatory
        "#dff3f6": "#ffffff",  # flask glass
        "#e2231a": "#9e1b24",  # plane tail
        "#9b8aa3": "#c9d3ea",  # rock
        "#7b4a2c": "#9e1b24",  # coffee
        "#8e939c": "#7d8bb0",  # cat grey
        "#f2b8a8": "#e9b3b3",  # dog ear
        "#000000": "#2c4a9a",  # glass pane shading
    },
}


def recolour(svg_text: str, theme: str) -> str:
    m = THEMES.get(theme) or {}
    if not m:
        return svg_text
    pat = re.compile("|".join(re.escape(k) for k in m), re.IGNORECASE)
    return pat.sub(lambda x: m[x.group(0).lower()], svg_text)

W, H = 1440, 440
MOBILE_X0, MOBILE_W = 125, 815   # crop of the scene used on phones
INK = "#1b1320"
SW = 4  # outline width


def _wave_band(y0: float, amp: float, step: float, color: str, phase: float = 0) -> str:
    pts = [f"M0,{y0:.0f}"]
    x, k = 0.0, 0
    while x < W:
        cx = x + step / 2
        cy = y0 + (amp if (k + phase) % 2 else -amp)
        pts.append(f"Q{cx:.0f},{cy:.0f} {x + step:.0f},{y0:.0f}")
        x += step
        k += 1
    pts.append(f"L{W},{H} L0,{H} Z")
    return f'<path d="{" ".join(pts)}" fill="{color}" stroke="{INK}" stroke-width="{SW}"/>'


def _stained_glass() -> str:
    """Lead lines that turn the sky bands into panes of a stained-glass window."""
    xs = [0, 120, 250, 380, 470, 610, 730, 860, 960, 1120, 1250, 1350, 1440]
    lines, panes, glints = [], [], []
    for n, x in enumerate(xs[1:-1], start=1):
        tilt = 18 if n % 2 else -14
        lines.append(f'<path d="M{x},0 L{x + tilt},330" stroke="{INK}" stroke-width="3.5" fill="none"/>')
    for n in range(len(xs) - 1):
        x0, x1 = xs[n], xs[n + 1]
        t0 = (18 if n % 2 else -14) if 0 < n else 0
        t1 = (18 if (n + 1) % 2 else -14) if n + 1 < len(xs) - 1 else 0
        shade = "#ffffff" if n % 2 else "#000000"
        op = ".09" if n % 2 else ".07"
        panes.append(f'<path d="M{x0},0 L{x1},0 L{x1 + t1},330 L{x0 + t0},330 Z" fill="{shade}" opacity="{op}"/>')
    for x, y in [(60, 40), (300, 150), (545, 205), (690, 30), (905, 140), (1180, 190), (1300, 30)]:
        glints.append(f'<path d="M{x},{y} l14,-14 M{x + 7},{y + 8} l9,-9" stroke="#ffffff" stroke-width="3" '
                      f'stroke-linecap="round" opacity=".75"/>')
    return "".join(panes) + "".join(lines) + "".join(glints)


def _moon(cx: float, cy: float, r: float) -> str:
    """A full moon rising in the east, opposite the setting sun, drawn as a phononic crystal."""
    rings = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r + 18 + 16 * i}" fill="none" stroke="{INK}" '
        f'stroke-width="2.5" stroke-dasharray="{14 - 3 * i} {10 + 4 * i}" opacity="{0.55 - 0.12 * i:.2f}"/>'
        for i in range(3))
    holes = []
    a = 17.0
    dy = a * math.sqrt(3) / 2
    for j in range(-5, 6):
        for i in range(-5, 6):
            x = cx + i * a + (a / 2 if j % 2 else 0)
            y = cy + j * dy
            if (x - cx) ** 2 + (y - cy) ** 2 < (r - 10) ** 2:
                holes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/>')
    # Dim: at dusk the rising moon is pale and partly washed into the sky.
    # Dim but opaque: a muted, dusky moon colour rather than bright white.
    return (f'<g opacity=".45">{rings}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#d9c6dd" stroke="{INK}" stroke-width="3"/>'
            f'<g fill="#b8a4c6" stroke="{INK}" stroke-width="1.3">{"".join(holes)}</g>')


def _shadows() -> str:
    """Long shadows: the sun is setting behind the viewer (west), so shadows fall toward the mountains."""
    def sh(x, base, w, length):
        return (f'<path d="M{x - w / 2:.0f},{base} L{x + w / 2:.0f},{base} '
                f'L{x + w / 2 + length:.0f},{base - length * 0.28:.0f} L{x - w / 2 + length * 0.92:.0f},{base - length * 0.3:.0f} Z"/>')
    parts = [sh(600, 410, 18, 120), sh(1230, 408, 22, 140), sh(1380, 414, 12, 80), sh(470, 418, 10, 70),
             sh(880, 414, 74, 90)]
    return f'<g fill="#7a3d24" opacity=".35">{"".join(parts)}</g>'


def _sun(cx: float, cy: float, r: float) -> str:
    waves = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r + 26 + 24 * i}" fill="none" stroke="{INK}" '
        f'stroke-width="3" stroke-dasharray="{18 - 3 * i} {10 + 4 * i}"/>'
        for i in range(3)
    )
    holes = []
    a = 23.0
    dy = a * math.sqrt(3) / 2
    for j in range(-5, 6):
        for i in range(-5, 6):
            x = cx + i * a + (a / 2 if j % 2 else 0)
            y = cy + j * dy
            if (x - cx) ** 2 + (y - cy) ** 2 < (r - 14) ** 2:
                holes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5"/>')
    return (f'{waves}<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffd93b" stroke="{INK}" stroke-width="{SW}"/>'
            f'<g fill="#f2702a" stroke="{INK}" stroke-width="2">{"".join(holes)}</g>')


def _cloud(x: float, y: float, s: float = 1.0, bumps=None) -> str:
    bumps = bumps or [(0, 0, 26), (30, -14, 30), (64, -4, 26), (92, 6, 20), (-26, 8, 18)]
    outline = "".join(f'<circle cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{rr * s + SW / 2:.0f}" fill="{INK}"/>' for dx, dy, rr in bumps)
    body = "".join(f'<circle cx="{x + dx * s:.0f}" cy="{y + dy * s:.0f}" r="{rr * s - SW / 2:.0f}" fill="#fff6e6"/>' for dx, dy, rr in bumps)
    return outline + body


def _plane(x: float, y: float) -> str:
    return (f'<g stroke="{INK}" stroke-width="3" stroke-linejoin="round">'
            f'<path d="M{x},{y} q30,-8 70,-2 q8,2 0,8 q-40,6 -70,0 Z" fill="#fff"/>'
            f'<path d="M{x + 2},{y + 1} l-6,-20 l14,0 l10,16 Z" fill="#e2231a"/>'
            f'<path d="M{x + 28},{y + 2} l14,16 l10,0 l-6,-16 Z" fill="#fff"/></g>')


def _cell_tower(x: float, base: float, h: float) -> str:
    """A lattice telecom tower with antenna panels and radio waves (RF / wireless)."""
    top = base - h
    lw, tw = 17, 5  # half-width at base and top
    legs = (f'<path d="M{x - lw},{base} L{x - tw},{top + 12} M{x + lw},{base} L{x + tw},{top + 12}" '
            f'stroke="{INK}" stroke-width="3.5" fill="none" stroke-linecap="round"/>')
    braces = []
    n = 5
    for i in range(n):
        y0 = base - i * (h - 12) / n
        y1 = base - (i + 1) * (h - 12) / n
        w0 = lw - (lw - tw) * i / n
        w1 = lw - (lw - tw) * (i + 1) / n
        braces.append(f'M{x - w0:.1f},{y0:.1f} L{x + w1:.1f},{y1:.1f} M{x + w0:.1f},{y0:.1f} L{x - w1:.1f},{y1:.1f} '
                      f'M{x - w1:.1f},{y1:.1f} L{x + w1:.1f},{y1:.1f}')
    brace = f'<path d="{" ".join(braces)}" stroke="{INK}" stroke-width="2" fill="none"/>'
    panels = "".join(
        f'<rect x="{x + dx - 2.5}" y="{top + 5}" width="5" height="12" rx="1.2" fill="#ffffff" stroke="{INK}" stroke-width="2"/>'
        for dx in (-8, 0, 8))
    mast = f'<path d="M{x},{top + 5} V{top - 8}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>'
    light = f'<circle class="tower-light" cx="{x}" cy="{top - 10}" r="3.5" fill="#e2231a" stroke="{INK}" stroke-width="2"/>'
    waves = []
    for r in (16, 27, 38):
        for side in (-1, 1):
            a0, a1 = math.radians(-40), math.radians(40)
            sx, sy = x + side * r * math.cos(a0), top + 10 + r * math.sin(a0)
            ex, ey = x + side * r * math.cos(a1), top + 10 + r * math.sin(a1)
            sweep = 1 if side == 1 else 0
            waves.append(f'<path d="M{sx:.1f},{sy:.1f} A{r},{r} 0 0 {sweep} {ex:.1f},{ey:.1f}" '
                         f'stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    return legs + brace + panels + mast + light + f'<g class="rf-waves">{"".join(waves)}</g>'


def _phone(x: float, base: float) -> str:
    """A phone standing in the desert. Its screen shows a surface acoustic wave travelling
    between two interdigital (comb) electrodes, as in the RF filters inside every phone."""
    w, h = 74, 112
    x0, y0 = x - w / 2, base - h
    sx0, sy0, sx1, sy1 = x0 + 6, y0 + 10, x0 + w - 6, base - 10
    cy = (sy0 + sy1) / 2 + 2
    gold = "#e0a92a"

    def idt(xl: float) -> str:
        top, bot = cy - 16, cy + 16
        fingers = []
        for i, fx in enumerate((xl + 1.5, xl + 4, xl + 6.5, xl + 9)):
            fingers.append(f"M{fx},{top} V{cy + 9}" if i % 2 == 0 else f"M{fx},{bot} V{cy - 9}")
        return (f'<path d="M{xl},{top} H{xl + 10.5} M{xl},{bot} H{xl + 10.5} {" ".join(fingers)}" '
                f'stroke="{gold}" stroke-width="1.8" fill="none" stroke-linecap="round"/>')

    lam = 7.0
    wx0, wx1 = sx0 + 16, sx1 - 16
    pts = [f"M{wx0 - 2 * lam:.1f},{cy:.1f}"]
    xx = wx0 - 2 * lam
    while xx < wx1 + 2 * lam:
        pts.append(f"q{lam / 4:.1f},{-8} {lam / 2:.1f},0 q{lam / 4:.1f},8 {lam / 2:.1f},0")
        xx += lam
    wave = (f'<clipPath id="saw-clip"><rect x="{wx0}" y="{cy - 12}" width="{wx1 - wx0}" height="24"/></clipPath>'
            f'<g clip-path="url(#saw-clip)"><path class="saw-wave" d="{" ".join(pts)}" stroke="#2f4fb5" '
            f'stroke-width="2.6" fill="none" stroke-linecap="round"/></g>')
    # Incoming-signal arcs, opening toward the tower on the peak (up and to the left).
    tower_x, tower_y = 797, 110
    cxs, cys = x - 6, y0 + 2
    ang = math.atan2(tower_y - cys, tower_x - cxs)
    arcs = []
    for r in (12, 21, 30):
        a0, a1 = ang - math.radians(34), ang + math.radians(34)
        sx, sy = cxs + r * math.cos(a0), cys + r * math.sin(a0)
        ex, ey = cxs + r * math.cos(a1), cys + r * math.sin(a1)
        arcs.append(f'<path d="M{sx:.1f},{sy:.1f} A{r},{r} 0 0 1 {ex:.1f},{ey:.1f}" '
                    f'stroke="{INK}" stroke-width="3" fill="none" stroke-linecap="round"/>')
    signal = "".join(arcs)
    return (f'<rect x="{x0 + 4}" y="{base - 4}" width="{w - 8}" height="6" rx="3" fill="{INK}" opacity=".25"/>'
            f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="11" fill="#2b2d42" stroke="{INK}" stroke-width="{SW}"/>'
            f'<rect x="{sx0}" y="{sy0}" width="{sx1 - sx0}" height="{sy1 - sy0}" rx="5" fill="#eaf3ff" stroke="{INK}" stroke-width="2"/>'
            f'<rect x="{x - 8}" y="{y0 + 4}" width="16" height="3" rx="1.5" fill="#55586e"/>'
            f'<rect x="{sx0 + 4}" y="{cy - 20}" width="{sx1 - sx0 - 8}" height="40" rx="3" fill="#ffffff" stroke="#b9c3d6" stroke-width="1.5"/>'
            f'{idt(sx0 + 4)}{idt(sx1 - 14.5)}{wave}'
            f'<g class="rf-waves">{signal}</g>')


def _mountains() -> str:
    back = ("M0,300 L80,282 L170,290 L250,262 L330,272 L420,232 L500,246 L580,214 L660,222 L740,182 "
            "L800,168 L860,186 L930,206 L1010,236 L1100,228 L1190,250 L1290,240 L1440,266 L1440,440 L0,440 Z")
    front = ("M0,338 L110,318 L220,330 L330,306 L450,322 L560,298 L680,316 L800,294 L930,314 L1060,302 "
             "L1180,322 L1320,308 L1440,326 L1440,440 L0,440 Z")
    road = (f'<path d="M640,300 Q700,282 660,262 Q620,244 700,230 Q770,216 730,200 Q700,188 780,176" fill="none" '
            f'stroke="#ffd93b" stroke-width="4" stroke-dasharray="10 8" stroke-linecap="round"/>')
    return (f'<path d="{back}" fill="#7b3fa8" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'
            f'{road}{_cell_tower(797, 174, 74)}'
            f'<path d="{front}" fill="#4c2a7a" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>')


def _desert() -> str:
    return _wave_band(372, 10, 180, "#e0892f", phase=1)


def _saguaro(x: float, base: float, h: float, flip: bool = False) -> str:
    s = -1 if flip else 1
    w = h * 0.16
    g = "#3fa35b"
    arm1 = f"M{x},{base - h * 0.5:.0f} h{s * h * 0.24:.0f} v{-h * 0.26:.0f}"
    arm2 = f"M{x},{base - h * 0.36:.0f} h{-s * h * 0.2:.0f} v{-h * 0.2:.0f}"
    parts = []
    for d, ww in [(arm1, w * 0.85), (arm2, w * 0.75)]:
        parts.append(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{ww + 2 * SW:.0f}" stroke-linecap="round" stroke-linejoin="round"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{g}" stroke-width="{ww:.0f}" stroke-linecap="round" stroke-linejoin="round"/>')
    parts.append(f'<rect x="{x - w / 2:.0f}" y="{base - h:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{w / 2:.0f}" '
                 f'fill="{g}" stroke="{INK}" stroke-width="{SW}"/>')
    parts.append(f'<path d="M{x:.0f},{base - h + 10:.0f} v{h - 20:.0f}" stroke="{INK}" stroke-width="1.5" opacity=".5"/>')
    return "".join(parts)


def _pets() -> str:
    # Drawn from Wataru's pets: a fluffy cream-white dog with upright pointed ears and a
    # curled tail, and a long-haired grey-and-white cat with a big fluffy tail.
    dog, dog_shade, ear_in = "#f6efe0", "#e4d6bc", "#f2b8a8"
    cat, white = "#8e939c", "#fbf8f2"
    return f'''
<g stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round" stroke-linecap="round">
  <path d="M150 440 Q148 392 200 382 Q262 372 316 384 Q352 396 350 440 Z" fill="#9b8aa3"/>
  <!-- cat: white with grey patches on head, ears, back and tail -->
  <path d="M268 380 q-30 0 -24 -30 q3 -12 -9 -16" fill="none" stroke="{INK}" stroke-width="15"/>
  <path d="M268 380 q-30 0 -24 -30 q3 -12 -9 -16" fill="none" stroke="{cat}" stroke-width="8" stroke-linecap="round"/>
  <path d="M252 368 q-6 -8 -6 -16" fill="none" stroke="{white}" stroke-width="3" stroke-linecap="round"/>
  <circle cx="235" cy="334" r="5" fill="{white}" stroke="none"/>
  <ellipse cx="282" cy="360" rx="18" ry="22" fill="{white}"/>
  <path d="M269 350 q6 -10 14 -8 q10 0 14 10 q-2 12 -12 14 q-4 -8 -10 -6 q-6 2 -6 -10 Z" fill="{cat}" stroke="none"/>
  <path d="M274 372 q4 -6 10 -2" fill="none" stroke="{cat}" stroke-width="4" stroke-linecap="round"/>
  <ellipse cx="282" cy="360" rx="18" ry="22" fill="none"/>
  <path d="M271 330 l1 -16 l9 10 l9 -10 l1 16 Z" fill="{cat}"/>
  <circle cx="281" cy="333" r="12" fill="{white}"/>
  <path d="M270 330 q2 -10 11 -10 q9 0 11 10 q-5 -3 -11 -2 q-6 -1 -11 2 Z" fill="{cat}" stroke="none"/>
  <circle cx="281" cy="333" r="12" fill="none"/>
</g>'''


def _dog_close_up() -> str:
    """Wataru's fluffy cream dog seen from behind, watching the phone, with its curled tail
    (drawing supplied by Wataru: takeda-soft-tufts-curled-tail.svg)."""
    return f'''
<g id="dog-rear-view" transform="translate(920 263)" stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"><path d="M 25 198 Q 19 184 15 169 L 7 171 Q 12 163 13 153 L 4 157 Q 9 146 10 131 Q 11 105 29 86 Q 26 57 44 31 Q 48 27 55 23 Q 61 19 70 31 Q 85 48 93 70 Q 105 66 112 68 L 118 63 L 117 68 Q 124 65 136 69 Q 150 43 170 29 Q 177 25 181 34 Q 188 52 182 94 Q 203 113 205 141 L 212 152 L 204 152 Q 208 164 212 168 L 203 166 Q 202 182 193 198 Z" fill="#fbf8ee"/><path d="M 36 81 Q 33 57 46 36 Q 49 30 54 28 Q 45 51 53 68 Q 46 70 36 81 Z" fill="#e1caa5" stroke="none"/><path d="M 162 72 Q 175 55 177 36 Q 182 48 178 84 Z" fill="#e1caa5" stroke="none"/><path d="M 25 143 Q 28 156 38 163 L 32 163 Q 39 176 48 183 Q 31 177 23 160 Z" fill="#e1caa5" stroke="none"/></g>
<g id="curled-tail" transform="translate(1081 358)" stroke="{INK}" stroke-width="4" stroke-linejoin="round" stroke-linecap="round">
  <path fill="#fbf8ee" d="M 1 92 C 3 79 10 69 20 59 C 11 39 18 22 33 13 L 28 13 Q 42 0 59 4 L 56 0 Q 78 3 88 17 Q 99 30 97 44 L 101 40 Q 101 63 85 76 L 91 75 Q 78 89 59 91 Z"/>
  <path fill="#e1caa5" stroke="none" d="M 22 61 Q 37 73 52 61 Q 68 49 60 33 Q 77 49 63 66 Q 50 80 33 74 L 36 78 Q 25 75 18 69 Z"/>
  <path fill="none" stroke-width="3.6" d="M 20 59 C 29 74 53 74 61 57 C 70 38 54 25 42 34 Q 33 41 39 48"/>
</g>
'''


def svg(slim: bool = False, mobile: bool = False, theme: str = "sunset") -> str:
    return recolour(_svg(slim, mobile), theme)


def _svg(slim: bool = False, mobile: bool = False) -> str:
    if slim:
        vb = f"0 190 {W} 230"
    elif mobile:
        vb = f"{MOBILE_X0} 0 {MOBILE_W} {H}"   # cat, cacti and the antenna on the peak
    else:
        vb = f"0 0 {W} {H}"
    par = ("xMinYMid slice" if mobile else "xMidYMid slice") if slim else ("xMidYMax slice" if mobile else "xMidYMax slice")
    sky = (f'<rect width="{W}" height="{H}" fill="#2f4fb5"/>'
           + _wave_band(118, 12, 160, "#e8408f")
           + _wave_band(178, 10, 140, "#f58a1f", phase=1)
           + _wave_band(232, 8, 120, "#ffcf3f"))
    return f'''<svg class="banner-art{' banner-mobile' if mobile else ' banner-desktop'}" viewBox="{vb}" preserveAspectRatio="{par}" aria-hidden="true" focusable="false">
<defs>
  <filter id="wobble" x="-2%" y="-2%" width="104%" height="104%">
    <feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="7"/>
    <feDisplacementMap in="SourceGraphic" scale="5"/>
  </filter>
</defs>
<g filter="url(#wobble)">
{sky}
{_stained_glass()}
{_moon(1150, 118, 50)}
{_cloud(250, 70)}{_cloud(1205, 60, 1.0, bumps=[(-22, 8, 15), (0, 2, 20), (24, -8, 24), (50, -2, 21), (74, -10, 19), (96, 0, 18), (116, 8, 13), (40, 10, 16), (80, 10, 15)])}
{_plane(520, 78)}
{_mountains()}
{_desert()}
{_shadows()}
{_saguaro(600, 410, 104)}{_saguaro(1230, 408, 130, flip=True)}{_saguaro(1380, 414, 74)}{_saguaro(470, 418, 60, flip=True)}
{_pets()}
{_phone(880, 414)}
{_dog_close_up()}
</g>
</svg>'''
