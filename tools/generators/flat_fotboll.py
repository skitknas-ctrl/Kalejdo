# -*- coding: utf-8 -*-
"""Kategorin Fotboll (slug fotboll): fotbollsföremål och GAIS-saker i klubbens färger (grönt och svart),
i platt vektorstil som flat_kitchen.py: platta färger, inga konturer, ingen slagskugga, ingen bakgrund.
GAIS klubbmärke ritas INTE här (klubbens varumärke); bara ränder, färger och bokstäverna G A I S.
Kör: python flat_fotboll.py <utmapp>      (skriver även namn.json för import_namn.php)"""
import os, sys, math, json
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fotboll_svg'
os.makedirs(OUT, exist_ok=True)
F, NAMN = {}, {}

GR, GRL, GRD = '#0f8a43', '#35ad66', '#0a6731'      # GAIS-grönt
BK, BKL = '#1b1d20', '#3a3f45'                      # svart
WH, WHD, WHX = '#f3f5f6', '#d7dce1', '#aab2ba'      # vitt
ST, STL, STD, STX = '#c9ced4', '#eef0f2', '#8d949c', '#5f6873'   # stål
GO, GOL, GOD = '#e2b23a', '#f6dc85', '#b0802a'      # guld
RD, RDL, RDD = '#d9272e', '#ea5b60', '#ae1b22'
YE, YEL, YED = '#f6c915', '#fbe06a', '#d1a50b'

def r2(v): return ('%.2f' % v).rstrip('0').rstrip('.')
def rect(x, y, w, h, col): return f'<path d="M{r2(x)} {r2(y)}h{r2(w)}v{r2(h)}h{r2(-w)}Z" fill="{col}"/>'
def rrect(x, y, w, h, r, col, extra=''): return f'<rect x="{r2(x)}" y="{r2(y)}" width="{r2(w)}" height="{r2(h)}" rx="{r}" fill="{col}"{extra}/>'
def circ(x, y, r, col): return f'<circle cx="{r2(x)}" cy="{r2(y)}" r="{r2(r)}" fill="{col}"/>'
def ell(x, y, rx, ry, col, rot=0):
    t = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{col}"{t}/>'
def path(d, col, op=None): return f'<path d="{d}" fill="{col}"' + (f' opacity="{op}"' if op else '') + '/>'
def line(d, col, w, cap='round'): return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'
def poly(pts, col, op=None): return path('M' + 'L'.join(f'{r2(x)} {r2(y)}' for x, y in pts) + 'Z', col, op)
def ring(x, y, r, col, w): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}"/>'
def grp(body, t): return f'<g transform="{t}">{body}</g>'
def svg(body, rot=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" viewBox="0 0 100 100">'
            f'<g transform="rotate({rot} 50 50)">{body}</g></svg>')
def add(slug, namn, body, rot=0): F[slug] = svg(body, rot); NAMN[slug] = namn

# ============================================================ BOLLEN (stympad ikosaeder, rät projektion)
def boll(hexcol, pentcol, seamcol, seamw):
    phi = (1 + 5 ** .5) / 2
    V = []
    for a in (-1, 1):
        for b in (-phi, phi):
            V += [(0, a, b), (a, b, 0), (b, 0, a)]
    def nrm(p):
        l = math.sqrt(sum(c * c for c in p)); return tuple(c / l for c in p)
    V = [nrm(p) for p in V]
    ax, ay = 0.42, 0.30
    def rot(p):
        x, y, z = p
        y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
        x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
        return (x, y, z)
    V = [rot(p) for p in V]
    def dist(p, q): return math.sqrt(sum((a - b) ** 2 for a, b in zip(p, q)))
    dmin = min(dist(V[0], q) for q in V[1:])
    nb = {i: [j for j in range(12) if j != i and dist(V[i], V[j]) < dmin * 1.01] for i in range(12)}
    def mix(p, q, t): return nrm(tuple(a * (1 - t) + b * t for a, b in zip(p, q)))
    R = 44
    def scr(p):
        x, y, z = p
        if z < 0:
            l = math.hypot(x, y) or 1; x, y = x / l, y / l
        return (50 + R * x, 50 - R * y)
    def arc(p, q, n=6): return [mix(p, q, k / n) for k in range(n)]
    out = circ(50, 50, R, hexcol)
    seams = ''
    for i in range(12):
        for j in nb[i]:
            if j > i:
                a, b = mix(V[i], V[j], 1 / 3), mix(V[i], V[j], 2 / 3)
                if a[2] > -0.05 or b[2] > -0.05:
                    pts = [scr(p) for p in arc(a, b, 4) + [b]]
                    seams += line('M' + 'L'.join(f'{r2(x)} {r2(y)}' for x, y in pts), seamcol, seamw)
    pents = ''
    for i in range(12):
        c = V[i]
        # ordna grannarna runt hörnet
        u = nrm(tuple(a - b * sum(x * y for x, y in zip(V[nb[i][0]], c)) for a, b in zip(V[nb[i][0]], c)))
        w = (c[1] * u[2] - c[2] * u[1], c[2] * u[0] - c[0] * u[2], c[0] * u[1] - c[1] * u[0])
        def ang(j):
            p = V[j]; return math.atan2(sum(a * b for a, b in zip(p, w)), sum(a * b for a, b in zip(p, u)))
        order = sorted(nb[i], key=ang)
        P = [mix(c, V[j], 1 / 3) for j in order]
        if max(p[2] for p in P) < 0.02: continue
        pts = []
        for k in range(5): pts += arc(P[k], P[(k + 1) % 5])
        d = 'M' + 'L'.join(f'{r2(x)} {r2(y)}' for x, y in (scr(p) for p in pts)) + 'Z'
        pents += f'<path d="{d}" fill="{pentcol}" stroke="{seamcol}" stroke-width="{seamw}" stroke-linejoin="round"/>'
    # egenskugga: månskära nere till höger
    shade = path('M77.97 16.03A44 44 0 1 1 16.03 77.97A44 44 0 0 0 77.97 16.03Z', '#000', '0.13')
    return out + seams + pents + shade

add('football', 'Football', boll(WH, BK, '#8f979f', 0.9))
add('football_gais', 'Football green', boll(GR, BK, WH, 1.1))

# ============================================================ bokstäverna G A I S (egna streckformer, ruta 10 x 14)
LET = {'G': 'M9 3.5C7.5 0.3 1.6 0 1 7C0.6 14 7.4 14.6 9 11V7.6H5.6',
       'A': 'M0.8 14L5 0.6L9.2 14M2.4 9.6H7.6',
       'I': 'M5 0.6V14',
       'S': 'M8.8 3.2C7.4 0 1.6 0 1.6 3.9C1.6 7.6 8.8 6.6 8.8 10.5C8.8 14.6 2.2 14.6 1 11.2'}
def gais(x, y, s, col, w, gap=2.0):
    out, cx = '', x
    for ch in 'GAIS':
        wd = 6 if ch == 'I' else 10
        off = -2 if ch == 'I' else 0
        out += grp(line(LET[ch], col, w), f'translate({r2(cx + off * s)} {r2(y)}) scale({s})')
        cx += (wd + gap) * s
    return out
def gais_w(s, gap=2.0): return (36 + 3 * gap) * s

s = 2.15
x0 = 50 - gais_w(s, 2.6) / 2
add('gais_letters', 'GAIS', gais(x0, 35, s, BK, 4.0, 2.6) + gais(x0, 35, s, GR, 2.3, 2.6) + gais(x0 - 0.5, 34.5, s, GRL, 0.5, 2.6))

# ============================================================ GAIS-TRÖJAN (grön- och svartrandig)
def shirt_top(x):
    if x < 40: return 20 - (x - 22) / 3
    if x > 60: return 20 - (78 - x) / 3
    t = (x - 40) / 20
    return 14 + 24 * t * (1 - t)
def stripe(xa, xb, col, n=6):
    pts = [(xa + (xb - xa) * k / n, shirt_top(xa + (xb - xa) * k / n)) for k in range(n + 1)]
    return poly(pts + [(xb, 92), (xa, 92)], col)
body = ''
# ärmar
for sgn in (1, -1):
    def m(x): return 50 + sgn * (x - 50)
    body += poly([(m(22), 20), (m(7), 34), (m(16), 47), (m(30), 36), (m(30), 17.4)], GR)
    body += poly([(m(16.5), 25.5), (m(21), 22), (m(29), 33), (m(25.5), 39)], BK)
    body += poly([(m(7), 34), (m(16), 47), (m(18.6), 44.8), (m(9.6), 31.7)], BK)
edges = [28 + 44 * k / 7 for k in range(8)]
for k in range(7):
    body += stripe(edges[k], edges[k + 1] + (0.05 if k < 6 else 0), GR if k % 2 == 0 else BK)
body += line('M39.5 14.6Q50 27.5 60.5 14.6', BK, 3.2, 'butt')
body += rect(28, 89, 44, 3, BK)
body += poly([(65, 30), (72, 36), (72, 92), (66, 92)], '#000', '0.16')
add('gais_shirt', 'GAIS shirt', body)

# ============================================================ VITA SHORTS med grön och svart revär
body = (path('M28 20H72L82 74L55 80L50 54L45 80L18 74Z', WH)
        + path('M50 54L47.4 42L50 31L52.6 42Z', WHD)
        + path('M55 80L50 54L52 54L58.5 79.2Z', WHD)
        + poly([(28, 26), (31.6, 26), (22.6, 75), (18, 74)], GR) + poly([(31.6, 26), (33.4, 26), (24.6, 75.5), (22.6, 75)], BK)
        + poly([(72, 26), (68.4, 26), (77.4, 75), (82, 74)], GR) + poly([(68.4, 26), (66.6, 26), (75.4, 75.5), (77.4, 75)], BK)
        + rect(28, 20, 44, 6, WHD) + rect(28, 20, 44, 1.4, WHX)
        + line('M48 26.5L46.5 35', GR, 1.1) + line('M52 26.5L53.5 34', GR, 1.1))
add('shorts', 'Shorts', body)

# ============================================================ STRUMPAN (grön- och svartrandig)
body = path('M36 62V78C36 87 41 92 48 92H78C85 92 87 85 82 81L60 62Z', GR)
body += path('M36 72V78C36 87 41 92 48 92H54C47 90 43.5 84 43.5 72Z', BK)
body += path('M71 92H78C85 92 87 85 82 81L78.4 78.2C82 85 79 90 71 92Z', BK)
for k, y in enumerate(range(16, 64, 8)):
    body += rect(36, y, 24, 8.1, GR if k % 2 == 0 else BK)
body += rrect(34.5, 5, 27, 11.5, 2, BK) + rect(34.5, 12.5, 27, 1.4, GR)
body += poly([(55, 16), (60, 16), (60, 64), (80, 80), (77, 83), (55, 66)], '#000', '0.15')
add('gais_sock', 'GAIS sock', body, 8)

# ============================================================ HALSDUKEN
body = ''
for k in range(8):
    body += rect(10 + k * 10, 38, 10.05, 24, GR if k % 2 == 0 else BK)
for k in range(6):
    c = BK if k % 2 == 0 else GR
    body += rect(3, 38.6 + k * 4, 7.2, 2.6, c) + rect(89.8, 38.6 + k * 4, 7.2, 2.6, GR if c == BK else BK)
body += rect(10, 38, 80, 1.6, WH) + rect(10, 60.4, 80, 1.6, WH)
sc = 1.05
body += gais(50 - gais_w(sc, 3.2) / 2, 42.6, sc, WH, 2.5, 3.2)
add('gais_scarf', 'GAIS scarf', body, -20)

# ============================================================ vajande flaggor
def flagga(x0, y0, w, h, rows, cols, colfn, amp=3.2, vag=1.25, n=14):
    def pt(u, v):
        return (x0 + w * u, y0 + h * v + amp * math.sin(2 * math.pi * vag * u + 0.4) * min(1, u * 2.2))
    out = ''
    for r in range(rows):
        for c in range(cols):
            ua, ub = c / cols, (c + 1) / cols + (0.004 if c < cols - 1 else 0)
            va, vb = r / rows, (r + 1) / rows + (0.006 if r < rows - 1 else 0)
            top = [pt(ua + (ub - ua) * k / n, va) for k in range(n + 1)]
            bot = [pt(ua + (ub - ua) * k / n, vb) for k in range(n, -1, -1)]
            out += poly(top + bot, colfn(r, c))
    # veck: en mörkare remsa i vågdalen
    ua, ub = 0.42, 0.62
    top = [pt(ua + (ub - ua) * k / 6, 0) for k in range(7)]
    bot = [pt(ua + (ub - ua) * k / 6, 1) for k in range(6, -1, -1)]
    return out + poly(top + bot, '#000', '0.13')

def stang(x, y0, y1, w, col, light, dark):
    return rrect(x, y0, w, y1 - y0, w / 2, col) + rect(x + 0.5, y0 + 2, w * 0.28, y1 - y0 - 4, light) + rect(x + w * 0.68, y0 + 2, w * 0.24, y1 - y0 - 4, dark)

body = flagga(21, 10, 70, 42, 6, 1, lambda r, c: GR if r % 2 == 0 else BK) + stang(17, 5, 97, 4.4, '#c9a26a', '#e6c794', '#987343') + circ(19.2, 5.5, 3.2, GO)
add('gais_flag', 'GAIS flag', body, 10)

body = flagga(22, 12, 46, 40, 2, 2, lambda r, c: YE if (r + c) % 2 == 0 else RD, 2.4, 1.1) + stang(18, 10, 62, 4.2, ST, STL, STD) + rrect(17, 60, 6.2, 34, 3, BK) + rect(18, 63, 1.4, 28, BKL)
add('linesman_flag', "Assistant referee's flag", body, 14)

# fjäderfot: stången sitter i en spiralfjäder på en gummifot, så att den viker sig om en spelare springer på den
body = (flagga(34.5, 6, 46, 30, 1, 1, lambda r, c: RD, 2.6, 1.05) + flagga(34.5, 6, 46, 6, 1, 1, lambda r, c: RDL, 2.6, 1.05)
        + stang(30.5, 4, 80, 4.2, YE, YEL, YED) + circ(32.6, 4.6, 2.9, YED)
        + rect(30.2, 79, 4.8, 9, STX) + ''.join(rrect(29, y, 7.2, 1.5, 0.75, ST) for y in (79.4, 81.8, 84.2, 86.6))
        + path('M24 96L27.5 88.5H37.7L41.2 96Z', BK) + path('M27.5 88.5H30L27.2 96H24Z', BKL))
add('corner_flag', 'Corner flag', body, 6)

# ============================================================ MÖSSAN (randig, med tofs)
def dome_w(y): return 31 * math.sqrt(max(0, 1 - ((70 - y) / 50) ** 2))
body = circ(50, 14, 9.5, GR) + circ(46.5, 11, 4.2, GRL) + circ(54, 17.5, 4, GRD)
ys = [20, 30, 40, 50, 60, 70]
for k in range(5):
    ya, yb = ys[k], ys[k + 1] + 0.1
    L = [(50 - dome_w(ya + (yb - ya) * i / 8), ya + (yb - ya) * i / 8) for i in range(9)]
    Rr = [(50 + dome_w(ya + (yb - ya) * i / 8), ya + (yb - ya) * i / 8) for i in range(8, -1, -1)]
    body += poly(L + Rr, GR if k % 2 == 0 else BK)
Rr = [(50 + dome_w(20 + 50 * i / 16), 20 + 50 * i / 16) for i in range(17)]
body += poly(Rr + [(50 + dome_w(20 + 50 * i / 16) - 7 * math.sin(math.pi * i / 32), 20 + 50 * i / 16) for i in range(16, -1, -1)], '#000', '0.15')
body += rrect(16, 68, 68, 19, 6, GR) + ''.join(rect(x, 70, 1.3, 15, GRD) for x in range(22, 80, 5)) + rrect(16, 68, 68, 3, 1.5, GRL)
add('gais_beanie', 'GAIS beanie', body)

# ============================================================ MAKRILLEN (Gais kallas Makrillarna)
# Detaljerad (Dick 2026-12-05): toningar, tigerränder klippta mot kroppen, fenstrålar. Scomber scombrus i sidovy:
# spetsig nos, stort öga, två åtskilda ryggfenor, fem småfenor uppe och nere, djupt kluven stjärt.
def _spline(pts, closed=False, n=8):
    P, out, m = list(pts), [], len(pts)
    for i in (range(m) if closed else range(m - 1)):
        p0 = P[(i - 1) % m] if closed or i > 0 else P[0]
        p1, p2 = P[i], P[(i + 1) % m]
        p3 = P[(i + 2) % m] if closed or i + 2 < m else P[-1]
        for k in range(n):
            t = k / n; t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in (0, 1)))
    if not closed: out.append(P[-1])
    return out
def _interp(prof, x):
    for (xa, ya), (xb, yb) in zip(prof, prof[1:]):
        if min(xa, xb) <= x <= max(xa, xb) and xa != xb: return ya + (yb - ya) * (x - xa) / (xb - xa)
    return prof[-1][1]
def _dp(pts, close=True): return 'M' + 'L'.join(f'{r2(x)} {r2(y)}' for x, y in pts) + ('Z' if close else '')

def makrill():
    import random
    rnd = random.Random(7)
    T = [(3.5, 50.6), (9, 46.9), (17, 43.4), (29, 40.9), (43, 40.2), (57, 41.6), (69, 44.9), (78, 47.9), (84.5, 49.3)]
    B = [(84.5, 51.3), (78, 52.7), (69, 55.5), (57, 58.6), (43, 59.9), (29, 59.2), (17, 56.8), (9, 54.2)]
    kropp = _spline(T + B, closed=True, n=8)
    d = _dp(kropp)
    Ts, Bs = _spline(T, n=8), _spline(B, n=8)[::-1]
    ink = '#0b1a20'
    defs = ('<defs>'
            '<linearGradient id="mkb" gradientUnits="userSpaceOnUse" x1="0" y1="40" x2="0" y2="60">'
            '<stop offset="0" stop-color="#0c3440"/><stop offset=".16" stop-color="#136a78"/><stop offset=".33" stop-color="#2fa59a"/>'
            '<stop offset=".47" stop-color="#9fd6cc"/><stop offset=".58" stop-color="#e3ecef"/><stop offset=".8" stop-color="#ffffff"/>'
            '<stop offset="1" stop-color="#c3ced5"/></linearGradient>'
            '<linearGradient id="mkf" gradientUnits="userSpaceOnUse" x1="84" y1="0" x2="97" y2="0">'
            '<stop offset="0" stop-color="#3b6670"/><stop offset="1" stop-color="#17343c"/></linearGradient>'
            '<radialGradient id="mke" gradientUnits="userSpaceOnUse" cx="11.4" cy="47.8" r="3">'
            '<stop offset="0" stop-color="#f6f1d2"/><stop offset=".7" stop-color="#cfc79a"/><stop offset="1" stop-color="#8d8a66"/></radialGradient>'
            f'<clipPath id="mkc"><path d="{d}"/></clipPath>'
            '<filter id="mkbl" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="1.1"/></filter>'
            '<filter id="mkb2" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="0.5"/></filter>'
            '</defs>')

    def fena(pd, fill, rays, op=.95, rop=.32):
        s = f'<path d="{pd}" fill="{fill}" fill-opacity="{op}" stroke="{ink}" stroke-opacity=".5" stroke-width=".4" stroke-linejoin="round"/>'
        if rays: s += f'<path d="{rays}" fill="none" stroke="{ink}" stroke-opacity="{rop}" stroke-width=".3" stroke-linecap="round"/>'
        return s
    def stralar(bas, kant, n):
        """n strålar från baslinjen (två punkter) ut mot en kantlinje (lista av punkter)"""
        out = ''
        for k in range(1, n + 1):
            t = k / (n + 1)
            bx, by = bas[0][0] + (bas[1][0] - bas[0][0]) * t, bas[0][1] + (bas[1][1] - bas[0][1]) * t
            i = t * (len(kant) - 1); a = int(min(i, len(kant) - 2)); u = i - a
            kx, ky = kant[a][0] + (kant[a + 1][0] - kant[a][0]) * u, kant[a][1] + (kant[a + 1][1] - kant[a][1]) * u
            out += f'M{r2(bx)} {r2(by)}L{r2(bx + (kx - bx) * .93)} {r2(by + (ky - by) * .93)}'
        return out

    b = defs
    # --- stjärten: djupt kluven, smala spetsiga flikar
    b += fena('M83.6 49.3C88.5 46.2 92.8 40.6 96.8 33.6C94.6 42.2 93.2 47.2 90.6 50.3C93.2 53.4 94.6 58.4 96.8 67C92.8 60 88.5 54.4 83.6 51.3Z', 'url(#mkf)',
              'M84.5 49.8L95.6 36.2M84.8 50L94.6 39.6M85 50.1L93.4 43.2M85.2 50.2L92 46.6M85.2 50.4L92 54M85 50.5L93.4 57.4M84.8 50.6L94.6 61M84.5 50.8L95.6 64.4', rop=.4)
    # --- första ryggfenan (taggstrålar), andra ryggfenan, analfenan, småfenorna, bukfenan
    b += fena('M29.6 41.1L32.6 31.4C36.4 33.2 40.6 36.8 43.8 40.5Z', '#2f6570',
              stralar([(30.4, 40.9), (43.2, 40.4)], [(32.7, 32), (35.5, 33.6), (38.5, 35.9), (41.2, 38.2), (43.4, 40.2)], 10))
    b += fena('M58.6 42.1C60 38.8 62.2 36.6 64.2 36.2C63.8 38.8 64.8 41.6 67.6 44.6Z', '#2f6570',
              stralar([(59.4, 42.1), (66.8, 44.1)], [(61, 38.6), (63.8, 36.8), (64.3, 40), (66.6, 43.4)], 6))
    b += fena('M58.6 58.1C60 61.4 62.2 63.6 64.2 64C63.8 61.4 64.8 58.8 67.6 55.8Z', '#cfd9dd',
              stralar([(59.4, 58.1), (66.8, 56.3)], [(61, 61.6), (63.8, 63.4), (64.3, 60.2), (66.6, 57)], 6), rop=.25)
    for x in (69.4, 72, 74.6, 77.2, 79.8):
        yt, yb = _interp(Ts, x), _interp(Bs, x)
        b += fena(f'M{r2(x)} {r2(yt + .5)}l1.3 -2.7c.5 1 .9 2 1.5 3.4z', '#2f6570', '')
        b += fena(f'M{r2(x)} {r2(yb - .5)}l1.3 2.7c.5 -1 .9 -2 1.5 -3.4z', '#cfd9dd', '')
    b += fena('M27 59L29.4 65C31.2 63.4 32.8 61.4 33.8 59.5Z', '#d3dce0', 'M28.2 59.4L29.6 63.8M29.8 59.5L30.6 62.9M31.4 59.5L31.6 61.9', rop=.25)
    # --- kroppen
    b += f'<path d="{d}" fill="url(#mkb)"/>'
    b += '<g clip-path="url(#mkc)">'
    # små fjäll på sidan
    fj, row, y = '', 0, 47.5
    while y < 58.5:
        x = 20 + (0.9 if row % 2 else 0)
        while x < 82:
            fj += f'M{r2(x)} {r2(y)}a.9 .8 0 0 0 1.8 0'
            x += 1.8
        y += 1.35; row += 1
    b += f'<path d="{fj}" fill="none" stroke="#35505c" stroke-opacity=".16" stroke-width=".22"/>'
    # skimmer: guld och rosa längs sidan, silverblänk på buken
    b += '<path d="M18 50.6H80V52.6H18Z" fill="#e9d98a" fill-opacity=".38" filter="url(#mkbl)"/>'
    b += '<path d="M22 53.4H74V55.2H22Z" fill="#e7a9cd" fill-opacity=".3" filter="url(#mkbl)"/>'
    b += '<path d="M14 56.4H66V57.6H14Z" fill="#ffffff" fill-opacity=".7" filter="url(#mkbl)"/>'
    # tigerränderna: mörka vågiga band från ryggen ner strax under sidolinjen
    x, i = 20.5, 0
    while x < 82.5:
        yt = _interp(Ts, x)
        slut = min(51.4 + rnd.uniform(-1.3, 1.1), _interp(Bs, x) - 1.6) if x < 74 else (yt + _interp(Bs, x)) / 2 + .4
        h = slut - (yt - .6)
        if h > 1.2:
            seg = 3 if h > 6 else 2
            pd, sgn = f'M{r2(x)} {r2(yt - .6)}', (1 if i % 2 else -1)
            for s_ in range(seg):
                a = rnd.uniform(.8, 1.45) * sgn
                pd += f'q{r2(a)} {r2(h / seg / 2)} {r2(.55 + rnd.uniform(-.25, .25))} {r2(h / seg)}'
                sgn = -sgn
            w = rnd.uniform(.95, 1.4) * (1 if x < 70 else .75)
            b += f'<path d="{pd}" fill="none" stroke="#061820" stroke-opacity=".88" stroke-width="{r2(w)}" stroke-linecap="round" stroke-linejoin="round"/>'
            if i % 5 == 2 and x < 72:      # en kort mellanrand som inte når ända ner
                b += f'<path d="M{r2(x + 1.15)} {r2(yt - .4)}q.9 {r2(h * .16)} .1 {r2(h * .34)}" fill="none" stroke="#061820" stroke-opacity=".75" stroke-width=".7" stroke-linecap="round"/>'
        x += rnd.uniform(1.95, 2.45); i += 1
    # mörk bruten linje under ränderna och sidolinjen
    b += f'<path d="{_dp([(xx, 52.7 + .5 * math.sin(xx * .21) - max(0, xx - 62) * .05) for xx in [21 + k * 1.5 for k in range(40)]], False)}" fill="none" stroke="#1d3d47" stroke-opacity=".5" stroke-width=".55" stroke-dasharray="2.4 1.3" stroke-linecap="round"/>'
    # huvudet: mörk hjässa, ljust gällock
    b += '<path d="M2 44H21V47.3H2Z" fill="#0a2a34" fill-opacity=".55" filter="url(#mkbl)"/>'
    b += '<path d="M13.5 50C17 49.4 19.6 51 20.2 54C17.4 55.6 14.4 55.2 12.6 53.4Z" fill="#ffffff" fill-opacity=".6" filter="url(#mkb2)"/>'
    # ljus rygglinje och mörk bukkant ger rundning
    b += f'<path d="{_dp([(px, py + 1.5) for px, py in Ts[8:-6]], False)}" fill="none" stroke="#bfeee6" stroke-opacity=".5" stroke-width=".8" filter="url(#mkbl)"/>'
    b += f'<path d="{_dp([(px, py - .3) for px, py in Bs[4:-4]], False)}" fill="none" stroke="#5f7480" stroke-opacity=".55" stroke-width="1.5" filter="url(#mkbl)"/>'
    b += '</g>'
    b += f'<path d="{d}" fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width=".45" stroke-linejoin="round"/>'
    # stjärtspolens två små kölar
    b += f'<path d="M81.2 49.5L85.4 49.7M81.2 51.1L85.4 50.9" fill="none" stroke="{ink}" stroke-opacity=".55" stroke-width=".45" stroke-linecap="round"/>'
    # gällock, förlock, mun, underkäke, näsborre
    b += f'<path d="M19.4 43.3C23.4 46.6 23.9 52.8 19.8 57.4" fill="none" stroke="{ink}" stroke-opacity=".5" stroke-width=".55" stroke-linecap="round"/>'
    b += f'<path d="M15.6 45.6C18 48.4 18 53 15.6 56" fill="none" stroke="{ink}" stroke-opacity=".28" stroke-width=".4" stroke-linecap="round"/>'
    b += f'<path d="M3.7 50.9C6.4 51 9.4 51.6 12 52.8" fill="none" stroke="{ink}" stroke-opacity=".75" stroke-width=".5" stroke-linecap="round"/>'
    b += f'<path d="M4.6 51.9C7.6 53.9 11.4 54.7 14.6 54.5" fill="none" stroke="{ink}" stroke-opacity=".25" stroke-width=".4" stroke-linecap="round"/>'
    b += f'<circle cx="6.9" cy="48.9" r=".32" fill="{ink}" fill-opacity=".6"/>'
    # bröstfenan (ligger utanpå kroppen)
    b += fena('M21.6 50.3C26 48.4 31.4 49.8 34.2 53.2C29.8 54.2 24.6 53.4 21.6 50.3Z', '#1f4a54',
              'M22.6 50.5L32.6 52.8M22.6 50.6L31 53.3M22.8 50.4L32.4 51.6M22.8 50.3L30.6 50.4', op=.92, rop=.4)
    # ögat: ljus iris, stor pupill, blänk, och ögonlockets genomskinliga hinna fram och bak
    b += '<circle cx="11.6" cy="48.2" r="2.75" fill="url(#mke)" stroke="#0b1a20" stroke-opacity=".6" stroke-width=".35"/>'
    b += '<circle cx="11.6" cy="48.2" r="1.6" fill="#07090b"/><circle cx="10.95" cy="47.5" r=".55" fill="#fff" fill-opacity=".92"/>'
    b += '<path d="M9 47.2A2.75 2.75 0 0 0 9.2 49.6A4 4 0 0 1 9 47.2ZM14.2 47.2A2.75 2.75 0 0 1 14 49.6A4 4 0 0 0 14.2 47.2Z" fill="#dfe9ec" fill-opacity=".55"/>'
    return b
add('mackerel', 'Mackerel', makrill(), -10)

# ============================================================ MÅLET
net = '#dfe6eb'
body = ''
for k in range(11): body += line(f'M{20 + k * 6} 34V74', net, 0.55)
for k in range(9): body += line(f'M20 {34 + k * 5}H80', net, 0.55)
for k in range(9):
    body += line(f'M8 {r2(22 + k * 7.5)}L20 {34 + k * 5}', net, 0.55) + line(f'M92 {r2(22 + k * 7.5)}L80 {34 + k * 5}', net, 0.55)
for k in range(1, 4):
    xa, xb = 8 + 3 * k, 92 - 3 * k
    body += line(f'M{xa} {22 + 3 * k}V{r2(82 - 2 * k)}', net, 0.55) + line(f'M{xb} {22 + 3 * k}V{r2(82 - 2 * k)}', net, 0.55)
    body += line(f'M{xa} {22 + 3 * k}H{xb}', net, 0.55)
for k in range(1, 14): body += line(f'M{r2(8 + k * 6)} 22L{r2(20 + k * 60 / 14)} 34', net, 0.55)
body += line('M8 82L20 74H80L92 82', WHX, 1.6)
body += line('M8 82V22H92V82', WH, 4.6, 'butt') + line('M9.6 82V23.6H90.4V82', WHD, 1.2, 'butt')
add('goal', 'Goal', body)

# ============================================================ PLANEN (uppifrån)
body = ''
for k in range(8): body += rect(4 + k * 11.5, 20, 11.55, 60, '#2f9b4e' if k % 2 == 0 else '#27873f')
W = 0.9
def wl(d): return line(d, WH, W, 'butt')
body += f'<path d="M7 23H93V77H7Z" fill="none" stroke="{WH}" stroke-width="{W}"/>'
body += wl('M50 23V77') + ring(50, 50, 7.5, WH, W) + circ(50, 50, 1, WH)
body += wl('M7 34H20.5V66H7') + wl('M93 34H79.5V66H93') + wl('M7 42.8H11.5V57.2H7') + wl('M93 42.8H88.5V57.2H93')
body += circ(16, 50, 0.9, WH) + circ(84, 50, 0.9, WH) + wl('M20.5 44A7.5 7.5 0 0 1 20.5 56') + wl('M79.5 44A7.5 7.5 0 0 0 79.5 56')
body += wl('M8.8 23A1.8 1.8 0 0 1 7 24.8') + wl('M91.2 23A1.8 1.8 0 0 0 93 24.8') + wl('M7 75.2A1.8 1.8 0 0 1 8.8 77') + wl('M93 75.2A1.8 1.8 0 0 0 91.2 77')
body += rect(4.6, 46.4, 2.4, 7.2, WH) + rect(93, 46.4, 2.4, 7.2, WH)
add('pitch', 'Pitch', body)

# ============================================================ VISSELPIPAN
body = (ring(15, 40, 6.5, STD, 2.2) + rect(19, 38.5, 8, 4, STX)
        + path('M34 38H90V50L52 57Z', ST) + rect(34, 38, 56, 3.2, STL) + path('M60 55.7L90 50V46.8L60 52Z', STD)
        + rect(50, 38, 10, 5.4, STX)
        + circ(36, 60, 22, ST) + path('M36 38A22 22 0 0 0 14 60A22 22 0 0 0 17.5 72A26 26 0 0 1 36 43Z', STL)
        + path('M58 60A22 22 0 0 1 36 82A22 22 0 0 1 24 78.4A26 26 0 0 0 54 58Z', STD)
        + circ(36, 60, 6, STX) + circ(36, 60, 3.4, STD))
add('whistle', 'Whistle', body, -14)

# ============================================================ GULT OCH RÖTT KORT
def kort(c, l, d):
    return (rrect(31, 17, 38, 60, 4.5, c) + path('M35.5 17H52L31 46V21.5Q31 17 35.5 17Z', l)
            + path('M31 71.5V72.5Q31 77 35.5 77H64.5Q69 77 69 72.5V71.5Q69 74.5 64.5 74.5H35.5Q31 74.5 31 71.5Z', d))
add('yellow_card', 'Yellow card', kort(YE, YEL, YED), 14)
add('red_card', 'Red card', kort(RD, RDL, RDD), -12)

# ============================================================ FOTBOLLSSKON (sidovy, dobbar)
body = ''.join(path(f'M{x} 71.5h6.4l-1.2 6.5h-4z', WHX) for x in (16, 26, 55, 65, 75, 84))
body += path('M30 27L36 19.5L42.5 23.5L45 40Z', BKL)
body += path('M14 66C12 54 14 40 18 30L34 26C36 34 40 38 46 40C58 45 74 50 84 56C90 59 92 63 92 66Z', BK)
body += path('M16.5 61C30 50.5 45 52.5 60.5 64.5H51C42 57.5 30 57.5 15.2 65Z', GR)
body += path('M70 52.5C76 55 81 57.5 84 59.5C88.5 62 91 64 92 66H78C78 60 75 56 70 52.5Z', BKL)
body += path('M18 30L34 26L34.6 28.6L18.8 33Z', BKL)
for k in range(5):
    x, y = 39 + k * 5.6, 34.2 + k * 2.9
    body += line(f'M{r2(x)} {r2(y + 5.2)}L{r2(x + 3.4)} {r2(y - 1.4)}', WH, 1.5)
body += path('M12 66H92V68.5Q92 72 88 72H16Q12 72 12 68Z', WH) + rect(12, 66, 80, 1.3, WHD)
add('boot', 'Football boot', body, -10)

# ============================================================ MÅLVAKTSHANDSKEN (handflatan)
fing = [(27, 21, 10.2, 28), (38.4, 12, 10.6, 36), (50.2, 14, 10.6, 34), (62, 23, 10.2, 27)]
body = rrect(31.5, 73, 39, 23, 4, BK) + rect(31.5, 80, 39, 6.5, GR) + rrect(57, 79, 16, 8.5, 2, BKL)
body += grp(rrect(11.8, 42.8, 12.4, 29.4, 6.2, GR) + rrect(13, 44, 10, 27, 5, WH), 'translate(11 2) rotate(-24 24 72)')
body += ''.join(rrect(x - 1.2, y - 1.2, w + 2.4, h + 2.4, 6.3, GR) for x, y, w, h in fing) + rrect(25.8, 40.8, 47.6, 39.4, 9, GR)
body += ''.join(rrect(x, y, w, h, 5.1, WH) for x, y, w, h in fing) + rrect(27, 42, 45.2, 37, 8, WH)
body += ''.join(rect(x + 1.6, y + h * 0.42, w - 3.2, 0.9, WHD) for x, y, w, h in fing)
body += ''.join(rect(x, 42, 0.9, 9, WHD) for x in (37.6, 49.3, 61.2))
body += line('M31 60Q42 52 50 66', WHD, 1.1) + line('M33 70Q50 62 68 54', WHD, 1.1)
body += poly([(66, 44), (72.2, 48), (72.2, 72), (66, 78)], '#000', '0.08')
# ett par (Dick 2026-12-05): samma handske två gånger, den högra spegelvänd, tummarna utåt
par = (grp(body, 'translate(29.5 51) rotate(-9) scale(0.63) translate(-43 -54)')
       + grp(body, 'translate(70.5 51) rotate(9) scale(-0.63 0.63) translate(-43 -54)'))
add('goalkeeper_glove', 'Goalkeeper gloves', par)

# ============================================================ BENSKYDDET
body = (path('M36 8C44 5 56 5 64 8C68 30 68 60 62 90C56 94 44 94 38 90C32 60 32 30 36 8Z', WH)
        + path('M36 8C38.5 7 41 6.4 43.5 6.1C40 30 40 62 44.5 92.4C42 92 39.8 91.2 38 90C32 60 32 30 36 8Z', STL)
        + path('M57 6.2C59.5 6.6 62 7.2 64 8C68 30 68 60 62 90C60.4 91 58.6 91.8 56.6 92.3C60.5 62 60.5 30 57 6.2Z', WHD)
        + path('M45 15C48 14 52 14 55 15C57 36 57 60 54 83C51.5 84.5 48.5 84.5 46 83C43 60 43 36 45 15Z', GR)
        + path('M52.5 14.4C53.4 14.5 54.2 14.7 55 15C57 36 57 60 54 83C53.3 83.4 52.6 83.7 51.8 83.9C54.6 60 54.6 36 52.5 14.4Z', GRD)
        + ''.join(rrect(46.5, y, 7, 2.6, 1.3, BK) for y in (26, 38, 50, 62)))
add('shin_guard', 'Shin guard', body, 22)

# ============================================================ POKALEN
body = (line('M30 18C13 15 13 39 35 41', GOD, 4.2) + line('M70 18C87 15 87 39 65 41', GOD, 4.2)
        + path('M30 12H70C70 36 62 50 54 54H46C38 50 30 36 30 12Z', GO)
        + path('M34 12H40.5C40.5 32 44 45 49.5 53H46C39.6 48 34 34 34 12Z', GOL)
        + path('M62 12H70C70 36 62 50 54 54H52C58 47 62 34 62 12Z', GOD)
        + rrect(27.5, 9, 45, 4.6, 2.3, GOL)
        + path('M46 54H54L55.5 71H44.5Z', GO) + path('M51.5 54H54L55.5 71H52.5Z', GOD) + ell(50, 61.5, 7.5, 3.2, GOD) + ell(48.5, 60.8, 4, 1.3, GOL)
        + path('M38 70H62L66 82H34Z', GO) + path('M57 70H62L66 82H60Z', GOD) + path('M38 70H41.5L38.5 82H34Z', GOL)
        + rrect(27, 82, 46, 11, 2, BKL) + rect(27, 82, 46, 2, '#565c63') + rrect(41, 85.2, 18, 5, 1, GO))
add('cup', 'Cup', body)

# ============================================================ MEDALJEN (grönt och svart band)
def band(ax, bx, cols):
    out, n = '', len(cols)
    for k, c in enumerate(cols):
        ta, tb = ax[0] + (ax[1] - ax[0]) * k / n, ax[0] + (ax[1] - ax[0]) * (k + 1) / n
        ba, bb = bx[0] + (bx[1] - bx[0]) * k / n, bx[0] + (bx[1] - bx[0]) * (k + 1) / n
        out += poly([(ta, 4), (tb, 4), (bb, 60), (ba, 60)], c)
    return out
body = band((60, 79), (41, 60), [GRD, '#101214', GRD]) + band((21, 40), (40, 59), [GR, BK, GR])
body += circ(50, 72, 22.5, GOD) + circ(50, 72, 19.5, GO) + path('M50 52.5A19.5 19.5 0 0 0 30.5 72A19.5 19.5 0 0 0 33 81.5A22 22 0 0 1 50 56Z', GOL)
st = []
for k in range(10):
    rr = 11 if k % 2 == 0 else 4.6
    a = -math.pi / 2 + k * math.pi / 5
    st.append((50 + rr * math.cos(a), 72.6 + rr * math.sin(a)))
body += poly(st, GOL) + poly([st[0], st[1], (50, 72.6)], GOD, '0.45') + poly([st[4], st[5], (50, 72.6)], GOD, '0.45') + poly([st[2], st[3], (50, 72.6)], GOD, '0.45')
add('medal', 'Medal', body)

# ============================================================ KONEN
OR, ORL, ORD = '#f26b21', '#f89455', '#c9521a'
def cl(y): return 44 - 16 * (y - 12) / 70
def cr(y): return 56 + 16 * (y - 12) / 70
body = (path('M44 12Q50 9 56 12L72 82H28Z', OR) + poly([(44, 12), (48, 11), (38.5, 82), (28, 82)], ORL) + poly([(53, 11.2), (56, 12), (72, 82), (63.5, 82)], ORD)
        + poly([(cl(36), 36), (cr(36), 36), (cr(50), 50), (cl(50), 50)], WH) + poly([(cr(36) - 3.2, 36), (cr(36), 36), (cr(50), 50), (cr(50) - 3.6, 50)], WHD)
        + rrect(14, 81, 72, 10, 2.5, ORD) + rrect(14, 81, 72, 3.4, 1.7, OR))
add('cone', 'Training cone', body)

# ============================================================ TIDTAGARURET
body = (grp(rrect(46.5, 14, 7, 10, 2, STD), 'rotate(-38 50 56)') + grp(rrect(46.5, 14, 7, 10, 2, STD), 'rotate(38 50 56)')
        + rect(46, 13, 8, 10, STD) + rrect(41.5, 6, 17, 8, 2.5, ST) + rect(41.5, 6, 17, 2.4, STL)
        + circ(50, 57, 35, BK) + path('M50 22A35 35 0 0 0 15 57A35 35 0 0 0 19 73A38 38 0 0 1 50 26Z', BKL)
        + circ(50, 57, 28.5, WH) + path('M78.5 57A28.5 28.5 0 0 1 50 85.5A28.5 28.5 0 0 1 36 81.8A30 30 0 0 0 75.5 50Z', WHD))
for k in range(12):
    a = k * math.pi / 6
    r0 = 22 if k % 3 == 0 else 24.5
    body += line(f'M{r2(50 + r0 * math.sin(a))} {r2(57 - r0 * math.cos(a))}L{r2(50 + 27 * math.sin(a))} {r2(57 - 27 * math.cos(a))}', BK, 1.6 if k % 3 == 0 else 0.9, 'butt')
body += line('M50 57L63.5 39', RD, 1.8) + line('M50 57L46.5 62', RD, 1.8) + circ(50, 57, 3, BK) + circ(50, 57, 1.2, ST)
add('stopwatch', 'Stopwatch', body)

# ============================================================ KAPTENSBINDELN
body = (rrect(7, 35, 86, 30, 5, GR) + rect(7, 39.5, 86, 3, BK) + rect(7, 57.5, 86, 3, BK)
        + line('M56.2 45A7.2 7.2 0 1 0 56.2 55', WH, 3.6, 'butt')
        + rrect(78, 35, 15, 30, 5, GRD) + rect(78, 35, 3, 30, GRD) + ''.join(rect(81.5, y, 9, 1, GR) for y in (44, 48, 52))
        + rect(7, 35, 71, 1.6, GRL))
add('captain_armband', "Captain's armband", body, -12)

# ============================================================ VATTENFLASKAN
body = (rrect(46.2, 2.5, 7.6, 10, 2.4, WH) + rect(50.8, 4, 1.8, 7, WHD)
        + rrect(41, 10.5, 18, 9.5, 2.2, BK) + rect(41, 12, 18, 1.2, BKL) + rect(41, 15, 18, 1.2, BKL)
        + path('M34 38C34 27 42 26 43.5 19.5H56.5C58 26 66 27 66 38Z', GR)
        + rrect(34, 30, 32, 64, 7, GR) + rect(34, 52, 32, 15, GRD) + rect(34, 52, 32, 1.4, '#085226')
        + rrect(37.6, 34, 3.6, 16, 1.8, GRL) + rrect(37.6, 69, 3.6, 20, 1.8, GRL)
        + path('M61 30.6C64 31.8 66 34.4 66 38V87C66 90.9 62.9 94 59 94H58.5C60.2 92.6 61 90.4 61 87Z', '#000', '0.16')
        + rect(34, 74, 32, 8, WH) + rect(61, 74, 5, 8, WHD))
add('water_bottle', 'Water bottle', body, -16)

for slug, s_ in F.items():
    with open(os.path.join(OUT, slug + '.svg'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(s_)
with open(os.path.join(OUT, 'namn.json'), 'w', encoding='utf-8', newline='\n') as f:
    json.dump(NAMN, f, ensure_ascii=False, indent=1)
print(len(F), 'objekt ->', OUT, ' storst:', max(len(v) for v in F.values()), 'tecken')
