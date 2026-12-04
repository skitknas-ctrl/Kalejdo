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

body = flagga(51, 9, 32, 24, 1, 1, lambda r, c: RD, 2.0, 1.0) + stang(47.5, 6, 96, 3.8, YE, YEL, YED) + circ(49.4, 6.4, 2.6, YED)
add('corner_flag', 'Corner flag', body, -8)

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
def mh(x):
    t = (x - 6) / 74
    return 12.5 * math.sin(math.pi * t ** 0.75) ** 0.9 + 1.7 * t
xs = [6 + 74 * k / 40 for k in range(41)]
top = [(x, 50 - mh(x)) for x in xs]
bot = [(x, 50 + mh(x) * 0.95) for x in reversed(xs)]
mid = [(x, 50 - mh(x) * 0.12 + 0.9 * math.sin(x * 0.55)) for x in reversed(xs)]
MB, MBD, MS, MSD = '#1f8f96', '#0f3f49', '#e6edf1', '#b8c5cd'
body = path('M78 50L95 35L90.5 50L95 65Z', MBD)
body += poly([(33, 50 - mh(33) + 1.5), (37, 50 - mh(37) - 7.5), (46, 50 - mh(46) + 1.5)], MBD)
body += poly([(58, 50 - mh(58) + 1), (61, 50 - mh(61) - 4.5), (66, 50 - mh(66) + 1)], MBD)
body += poly([(58, 50 + mh(58) * 0.95 - 1), (61, 50 + mh(61) * 0.95 + 4), (66, 50 + mh(66) * 0.95 - 1)], MSD)
for x in (68, 71, 74, 77):
    body += poly([(x, 50 - mh(x) + 0.6), (x + 1.2, 50 - mh(x) - 2), (x + 2.4, 50 - mh(x + 2.4) + 0.6)], MBD)
    body += poly([(x, 50 + mh(x) * 0.95 - 0.6), (x + 1.2, 50 + mh(x) * 0.95 + 2), (x + 2.4, 50 + mh(x + 2.4) * 0.95 - 0.6)], MSD)
body += poly(top + bot, MS)
body += poly([(x, 50 + mh(x) * 0.55) for x in xs[4:]] + [(x, 50 + mh(x) * 0.95) for x in reversed(xs[4:])], MSD, '0.55')
body += poly(top + mid, MB)
x = 21.0
while x < 76:
    ya, yb = 50 - mh(x) + 1.2, 50 - mh(x) * 0.2
    d = yb - ya
    body += line(f'M{r2(x)} {r2(ya)}q2.4 {r2(d * 0.25)} 0.4 {r2(d * 0.5)}q-2 {r2(d * 0.25)} 0.8 {r2(d * 0.5)}', MBD, 1.25)
    x += 3.7
body += poly([(24, 52.5), (33, 54), (30, 58.5), (25.5, 56.5)], MBD, '0.8')
body += line('M20.5 42.5Q23.5 50 20.5 57', MSD, 0.9) + line('M6.5 50.6L12 52', MBD, 0.8)
body += circ(14, 48.2, 2.5, WH) + circ(14, 48.2, 1.4, BK)
add('mackerel', 'Mackerel', body, -12)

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
body += grp(rrect(11.8, 42.8, 12.4, 29.4, 6.2, GR) + rrect(13, 44, 10, 27, 5, WH), 'translate(9 1) rotate(-24 24 72)')
body += ''.join(rrect(x - 1.2, y - 1.2, w + 2.4, h + 2.4, 6.3, GR) for x, y, w, h in fing) + rrect(25.8, 40.8, 47.6, 39.4, 9, GR)
body += ''.join(rrect(x, y, w, h, 5.1, WH) for x, y, w, h in fing) + rrect(27, 42, 45.2, 37, 8, WH)
body += ''.join(rect(x + 1.6, y + h * 0.42, w - 3.2, 0.9, WHD) for x, y, w, h in fing)
body += ''.join(rect(x, 42, 0.9, 9, WHD) for x in (37.6, 49.3, 61.2))
body += line('M31 60Q42 52 50 66', WHD, 1.1) + line('M33 70Q50 62 68 54', WHD, 1.1)
body += poly([(66, 44), (72.2, 48), (72.2, 72), (66, 78)], '#000', '0.08')
add('goalkeeper_glove', 'Goalkeeper glove', body, 10)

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
