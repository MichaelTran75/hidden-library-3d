# the summaries' figures (summaries/figs/<id>-<lang>.svg), drawn in the pages' ink on their paper; a summary's text calls one
# by a paragraph of its own, [[fig:<id>]] (build.py inlines them; ui/leaves.js sets them in the page)
import math, os, html, random, json
INK, MUTED, ACC, PAPER = '#2c241b', '#7d6c56', '#8a3b2a', '#e2d6c0'
F = "Georgia, 'Times New Roman', serif"
LANGS = ('en', 'vi')
T = {
 'en': dict(c='Causes · inputs · effort', r='Results · output · profit', few='the vital few', many='the trivial many',
            f1='Fig. 1 — A minority of causes brings most of the results',
            ya='cumulative profit', xa='products, most profitable first →', peak='the few earn it all, and more',
            fall='the many give part of it back', tot='100 % = the firm’s actual profit',
            f2='Fig. 2 — Where the money really comes from (illustrative)'),
 'vi': dict(c='Nguyên nhân · đầu vào · công sức', r='Kết quả · đầu ra · lợi nhuận', few='số ít trọng yếu', many='số đông vụn vặt',
            f1='Hình 1 — Số ít nguyên nhân tạo ra phần lớn kết quả',
            ya='lợi nhuận cộng dồn', xa='sản phẩm, lời nhất xếp trước →', peak='số ít làm ra hết, và hơn thế',
            fall='số đông trả lại một phần', tot='100 % = lợi nhuận thật của công ty',
            f2='Hình 2 — Tiền thực sự đến từ đâu (minh hoạ)'),
}
def hatch(id_, op=.55):
    return (f'<pattern id="{id_}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<line x1="0" y1="0" x2="0" y2="9" stroke="{MUTED}" stroke-width="1.6" opacity="{op}"/></pattern>')
def txt(x, y, s, size=22, fill=INK, anchor='start', style='', weight='normal', ls=0):
    return (f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" '
            f'font-style="{style or "normal"}" font-weight="{weight}" letter-spacing="{ls}">{html.escape(s)}</text>')

# ---- a figure that moves (ui/leaves.js figPlay): as written it is the figure at its end; a part marked with these runs
# from its start to that, from t0 for d seconds
def an(t0, d, tw=None, lin=False, draw=False, frames=None):
    return (f' data-t0="{t0:.3g}" data-d="{d:.3g}"' + (f' data-tw="{tw}"' if tw else '') + (' data-draw=""' if draw else '') + (' data-e="lin"' if lin else '')
            + ((f' data-chars="{html.escape("".join(frames), quote=True)}"' if all(len(f) == 1 for f in frames) else f' data-frames="{html.escape("|".join(frames), quote=True)}"') if frames else ''))
def wipe(id_, x0, x1, t0, d):   # a clip that opens from the left, at an even rate: what is drawn under it appears as time runs
    return f'<clipPath id="{id_}"><rect x="{x0 - 6:.1f}" y="-50" width="{x1 - x0 + 12:.1f}" height="2000"{an(t0, d, f"width:0:{x1 - x0 + 12:.1f}", lin=True)}/></clipPath>'
def fade(inner, t0, d=.5): return f'<g{an(t0, d, "opacity:0:1")}>{inner}</g>'
def fig1(L):
    t = T[L]; x0, x1, w = 60, 940, 880; a, b = x0 + w * .2, x0 + w * .8; y1, y2, h = 92, 372, 54
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 560"><defs>{hatch("h1")}{hatch("h2", .32)}</defs>']
    # row labels
    o += [txt(x0, y1 - 18, t['c'].upper(), 22, MUTED, ls=3), txt(x0, y2 + h + 42, t['r'].upper(), 22, MUTED, ls=3)]
    # bands between the bars (drawn first: the bars over their ends)
    def band(ta, tb, ba, bb, fill, op):
        ym = (y1 + h + y2) / 2
        return (f'<path d="M{ta},{y1+h} C{ta},{ym} {ba},{ym} {ba},{y2} L{bb},{y2} C{bb},{ym} {tb},{ym} {tb},{y1+h} Z" '
                f'fill="{fill}" opacity="{op}"/>')
    o += [band(x0, a, x0, b, ACC, .2), band(a, x1, b, x1, 'url(#h2)', 1)]
    for x in (x0, a, x1):   # the bands' edges, inked
        pass
    ym = (y1 + h + y2) / 2
    o += [f'<path d="M{a},{y1+h} C{a},{ym} {b},{ym} {b},{y2}" fill="none" stroke="{ACC}" stroke-width="1.6" opacity=".7"/>']
    # bars
    def bar(y, split):
        return (f'<rect x="{x0}" y="{y}" width="{split-x0}" height="{h}" fill="{ACC}" opacity=".88"/>'
                f'<rect x="{split}" y="{y}" width="{x1-split}" height="{h}" fill="url(#h1)"/>'
                f'<rect x="{x0}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="2"/>'
                f'<line x1="{split}" y1="{y}" x2="{split}" y2="{y+h}" stroke="{INK}" stroke-width="2"/>')
    o += [bar(y1, a), bar(y2, b)]
    o += [txt((x0 + a) / 2, y1 + 37, '20 %', 28, PAPER, 'middle', weight='bold'), txt((a + x1) / 2, y1 + 37, '80 %', 28, INK, 'middle'),
          txt((x0 + b) / 2, y2 + 37, '80 %', 28, PAPER, 'middle', weight='bold'), txt((b + x1) / 2, y2 + 37, '20 %', 28, INK, 'middle')]
    # side notes in the band
    o += [txt(250, 245, t['few'], 27, ACC, 'middle', 'italic'), txt(800, 245, t['many'], 27, MUTED, 'end', 'italic')]
    o += [txt(500, 540, t['f1'], 24, MUTED, 'middle', 'italic'), '</svg>']
    return ''.join(o)

def fig2(L):
    t = T[L]; X0, X1, Y0, Y1 = 130, 940, 480, 70; ymax = 300
    k = 4.3; a = 1 / k * (1 - math.exp(-k)) - math.exp(-0.4 * k); A = 100 / a; B = A * math.exp(-0.4 * k)
    C = lambda u: A / k * (1 - math.exp(-k * u)) - B * u
    px = lambda u: X0 + (X1 - X0) * u; py = lambda v: Y0 - (Y0 - Y1) * v / ymax
    pts = [(px(i / 120), py(C(i / 120))) for i in range(121)]
    path = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    pk = max(range(121), key=lambda i: C(i / 120)); up = pts[:pk + 1]; dn = pts[pk:]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 620"><defs>{hatch("h3", .45)}</defs>']
    # under the rise: the accent wash; under the fall, down to 100 %: hatched (what the many give back)
    o += [f'<path d="M{X0},{Y0} L' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in up) + f' L{up[-1][0]:.1f},{Y0} Z" fill="{ACC}" opacity=".16"/>']
    o += [f'<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in dn) + f' L{X1},{py(100):.1f} L{dn[0][0]:.1f},{py(100):.1f} Z" fill="url(#h3)"/>']
    # axes and grid
    for v in (100, 200, 300):
        y = py(v); dash = '' if v == 100 else ' stroke-dasharray="2 6"'
        o += [f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}" stroke="{INK if v == 100 else MUTED}" stroke-width="{1.6 if v == 100 else 1.2}"{dash} opacity="{.8 if v == 100 else .6}"/>',
              txt(X0 - 14, y + 8, f'{v} %', 23, MUTED, 'end')]
    o += [txt(X0 - 14, Y0 + 8, '0', 23, MUTED, 'end')]
    o += [f'<path d="M{X0},{Y1-10} L{X0},{Y0} L{X1+10},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>']
    for u in (.2, .4, .6, .8, 1):
        o += [f'<line x1="{px(u):.1f}" y1="{Y0}" x2="{px(u):.1f}" y2="{Y0+8}" stroke="{INK}" stroke-width="1.6"/>', txt(px(u), Y0 + 36, f'{int(u*100)} %', 22, MUTED, 'middle')]
    o += [f'<path d="{path}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>']
    x, y = pts[pk]; o += [f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{ACC}"/>', txt(x + 16, y - 16, t['peak'], 27, ACC, style='italic')]
    o += [txt(px(.66), py(122), t['fall'], 26, INK, 'middle', 'italic'), txt(X1, py(100) + 32, t['tot'], 22, MUTED, 'end')]
    o += [txt(X0 + 12, Y1 + 6, t['ya'].upper(), 20, MUTED, ls=2.5), txt(X1, Y0 + 72, t['xa'], 23, MUTED, 'end', 'italic')]
    o += [txt(500, 612, t['f2'], 24, MUTED, 'middle', 'italic'), '</svg>']
    return ''.join(o)

# ---- Vietnam's population by age group (tools/data/vn-pop-age.csv: UN WPP 2024 via Our World in Data, thousands)
OCHRE = '#a4733a'
def vnpop():
    rows = [l.split(',') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'vn-pop-age.csv')).read().splitlines() if l and l[0].isdigit()]
    return [dict(y=int(a), proj=b == '1', kid=int(c) / 1e3, work=int(d) / 1e3, old=int(e) / 1e3, tot=int(f) / 1e3) for a, b, c, d, e, f in rows]
VT = {
 'en': dict(kid='0–14', work='15–64', old='65 +', tot='total', unit='MILLION PEOPLE', now='2023', share='working age peaked at 70 % (2012)',
            f1='Fig. — Vietnam by age group, 1950–2023', proj='projected →', peak='peak ≈ 110 million (2049)', cross='65 + outnumber 0–14 (2045)',
            f2='Fig. — Vietnam by age group to 2100 (UN medium scenario)', src='Source: UN World Population Prospects 2024', mil='million'),
 'vi': dict(kid='0–14', work='15–64', old='65 +', tot='tổng', unit='TRIỆU NGƯỜI', now='2023', share='tuổi lao động đỉnh 70 % (2012)',
            f1='Hình — Dân số Việt Nam theo nhóm tuổi, 1950–2023', proj='dự báo →', peak='đỉnh ≈ 110 triệu (2049)', cross='65 + vượt 0–14 (2045)',
            f2='Hình — Dân số Việt Nam theo nhóm tuổi tới 2100 (kịch bản trung bình của LHQ)', src='Nguồn: UN World Population Prospects 2024', mil='triệu'),
}
def axes(o, X0, X1, Y0, Y1, ymax, yticks, years, px, py, unit):
    for v in yticks:
        y = py(v); o.append(f'<line x1="{X0}" y1="{y:.1f}" x2="{X1}" y2="{y:.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".55"/>'); o.append(txt(X0 - 12, y + 8, f'{v}', 22, MUTED, 'end'))
    o.append(txt(X0 - 12, Y0 + 8, '0', 22, MUTED, 'end'))
    o.append(f'<path d="M{X0},{Y1-10} L{X0},{Y0} L{X1+8},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for yr in years: o.append(f'<line x1="{px(yr):.1f}" y1="{Y0}" x2="{px(yr):.1f}" y2="{Y0+8}" stroke="{INK}" stroke-width="1.6"/>'); o.append(txt(px(yr), Y0 + 34, str(yr), 21, MUTED, 'middle'))
    o.append(txt(X0 + 12, Y1 + 6, unit, 19, MUTED, ls=2.5))
def legend(o, x, y, items):
    for sw, label in items:
        o.append(sw(x, y - 15)); o.append(txt(x + 40, y, label, 23, INK)); x += 40 + len(label) * 12 + 34
def vnpop_now(L):
    t = VT[L]; D = [r for r in vnpop() if not r['proj']]; X0, X1, Y0, Y1, ymax = 110, 950, 470, 70, 110
    px = lambda yr: X0 + (X1 - X0) * (yr - 1950) / (2023 - 1950); py = lambda v: Y0 - (Y0 - Y1) * v / ymax
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 640"><defs>{hatch("hw", .5)}{wipe("vnw", X0, X1, .3, 4)}</defs>', '<g clip-path="url(#vnw)">']
    def band(lo, hi):   # an area between two running sums
        top = ' L'.join(f'{px(r["y"]):.1f},{py(hi(r)):.1f}' for r in D); bot = ' L'.join(f'{px(r["y"]):.1f},{py(lo(r)):.1f}' for r in reversed(D))
        return f'M{top} L{bot} Z'
    o.append(f'<path d="{band(lambda r: 0, lambda r: r["kid"])}" fill="{OCHRE}" opacity=".55"/>')
    o.append(f'<path d="{band(lambda r: r["kid"], lambda r: r["kid"] + r["work"])}" fill="url(#hw)"/>')
    o.append(f'<path d="{band(lambda r: r["kid"] + r["work"], lambda r: r["tot"])}" fill="{ACC}" opacity=".85"/>')
    o.append('<path d="M' + ' L'.join(f'{px(r["y"]):.1f},{py(r["tot"]):.1f}' for r in D) + f'" fill="none" stroke="{INK}" stroke-width="2.6"/>')
    for k in ('kid', 'work'):
        acc = (lambda r: r['kid']) if k == 'kid' else (lambda r: r['kid'] + r['work'])
        o.append('<path d="M' + ' L'.join(f'{px(r["y"]):.1f},{py(acc(r)):.1f}' for r in D) + f'" fill="none" stroke="{INK}" stroke-width="1.2" opacity=".6"/>')
    o.append('</g>'); T2 = lambda yr: .3 + 4 * (yr - 1950) / 73
    axes(o, X0, X1, Y0, Y1, ymax, (25, 50, 75, 100), (1950, 1970, 1990, 2010, 2023), px, py, t['unit'])
    e = D[-1]   # 2023, each band's size at its right edge
    num = lambda v: f'{v:.1f}'.replace('.', ',') if L == 'vi' else f'{v:.1f}'
    o.append(fade(txt(X1 - 12, py(e['kid'] / 2) + 8, num(e["kid"]), 24, INK, 'end', weight='bold')
        + txt(X1 - 12, py(e['kid'] + e['work'] / 2) + 8, num(e["work"]), 24, INK, 'end', weight='bold')
        + txt(X1 - 12, py(e['tot']) - 14, num(e["tot"]), 24, INK, 'end', weight='bold')
        + txt(X1 + 6, py(e['tot'] - e['old'] / 2) + 8, num(e["old"]), 22, ACC, weight='bold'), 4.2))
    w = max(D, key=lambda r: r['work'] / r['tot'])
    o.append(fade(f'<circle cx="{px(w["y"]):.1f}" cy="{py(w["kid"] + w["work"]):.1f}" r="6" fill="{INK}"/>' + txt(px(w['y']) - 14, py(w['kid'] + w['work']) - 16, t['share'], 23, INK, 'end', 'italic'), T2(w['y'])))
    legend(o, X0 + 10, 560, [(lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="{OCHRE}" opacity=".55" stroke="{INK}" stroke-width="1"/>', t['kid']),
                             (lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="url(#hw)" stroke="{INK}" stroke-width="1"/>', t['work']),
                             (lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="{ACC}" opacity=".85" stroke="{INK}" stroke-width="1"/>', t['old'])])
    o.append(txt(500, 628, t['f1'] + ' · ' + t['src'].split(': ')[1], 21, MUTED, 'middle', 'italic')); o.append('</svg>')
    return ''.join(o)
def vnpop_2100(L):
    t = VT[L]; D = vnpop(); X0, X1, Y0, Y1, ymax = 110, 950, 470, 70, 120
    px = lambda yr: X0 + (X1 - X0) * (yr - 1950) / 150; py = lambda v: Y0 - (Y0 - Y1) * v / ymax
    T0, DUR = .3, 7; T2 = lambda yr: T0 + DUR * (yr - 1950) / 150
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 640"><defs>{wipe("vnp", X0, X1, T0, DUR)}</defs>']
    xs = px(2024); o.append(fade(f'<rect x="{xs:.1f}" y="{Y1}" width="{X1 - xs:.1f}" height="{Y0 - Y1}" fill="{MUTED}" opacity=".1"/>'
        + f'<line x1="{xs:.1f}" y1="{Y1}" x2="{xs:.1f}" y2="{Y0}" stroke="{MUTED}" stroke-width="1.4"/>' + txt(xs + 12, Y0 - 16, t['proj'], 22, MUTED, style='italic'), T2(2024) - .3))
    axes(o, X0, X1, Y0, Y1, ymax, (25, 50, 75, 100), (1950, 1975, 2000, 2025, 2050, 2075, 2100), px, py, t['unit'])
    o.append('<g clip-path="url(#vnp)">')
    for k, col, wd in (('kid', OCHRE, 3), ('work', MUTED, 3), ('old', ACC, 3.4), ('tot', INK, 3)):
        for proj in (False, True):
            seg = [r for r in D if r['proj'] == proj or (not proj and r['y'] == 2024)]
            o.append('<path d="M' + ' L'.join(f'{px(r["y"]):.1f},{py(r[k]):.1f}' for r in seg) + f'" fill="none" stroke="{col}" stroke-width="{wd}" stroke-linejoin="round"' + (' stroke-dasharray="10 7"' if proj else '') + '/>')
    o.append('</g>')
    pk = max(D, key=lambda r: r['tot']); o.append(fade(f'<circle cx="{px(pk["y"]):.1f}" cy="{py(pk["tot"]):.1f}" r="6.5" fill="{INK}"/>' + txt(px(pk['y']), py(pk['tot']) - 18, t['peak'], 23, INK, 'middle', 'italic'), T2(pk['y'])))
    cr = next(r for r in D if r['old'] > r['kid']); o.append(fade(f'<circle cx="{px(cr["y"]):.1f}" cy="{py(cr["old"]):.1f}" r="6.5" fill="{ACC}"/>' + txt(px(cr['y']) - 10, py(cr['old']) - 48, t['cross'], 23, ACC, 'end', 'italic'), T2(cr['y'])))
    e = D[-1]
    o.append(fade(''.join(txt(X1 + 4, py(e[k]) + 7 + (6 if k == 'old' else 0), f'{e[k]:.0f}', 21, col) for k, col in (('tot', INK), ('work', MUTED), ('old', ACC), ('kid', OCHRE))), T0 + DUR))
    # the year's line and its reading (gone once the lines are drawn: not in the figure as it ends)
    num = lambda v: f'{v:.1f}'.replace('.', ',') if L == 'vi' else f'{v:.1f}'
    o.append(f'<g opacity="0"{an(T0 + DUR, .5, "opacity:1:0")}><g transform="translate({px(2100):.1f},0)"{an(T0, DUR, f"tx:{px(1950):.1f}:{px(2100):.1f}", lin=True)}>'
             f'<line x1="0" y1="{Y1}" x2="0" y2="{Y0}" stroke="{INK}" stroke-width="1.2" opacity=".55"/></g>'
             + txt(X1, Y1 - 26, '', 24, INK, 'end', weight='bold').replace('></text>', an(T0, DUR, lin=True, frames=[f'{r["y"]} · {num(r["tot"])} {t["mil"]}' for r in D]) + '></text>') + '</g>')
    def sw(col, dash=''): return lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{col}" stroke-width="3.4"{dash}/>'
    legend(o, X0 + 10, 560, [(sw(INK), t['tot']), (sw(OCHRE), t['kid']), (sw(MUTED), t['work']), (sw(ACC), t['old'])])
    o.append(txt(500, 628, t['f2'], 21, MUTED, 'middle', 'italic')); o.append('</svg>')
    return ''.join(o)

# ---- figures for other summaries (each a concept the book is known by; a model's numbers are computed here)
def svg(h, defs=''): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}">' + (f'<defs>{defs}</defs>' if defs else '')
def cap(o, y, s): o.append(txt(500, y, s, 22, MUTED, 'middle', 'italic'))
def arrow(x0, y0, x1, y1, col=INK, w=2):
    a = math.atan2(y1 - y0, x1 - x0); L = 13
    return (f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{col}" stroke-width="{w}"/>'
            f'<path d="M{x1:.1f},{y1:.1f} L{x1 - L * math.cos(a - .42):.1f},{y1 - L * math.sin(a - .42):.1f} L{x1 - L * math.cos(a + .42):.1f},{y1 - L * math.sin(a + .42):.1f} Z" fill="{col}"/>')

def disrupt(L):   # The Innovator's Dilemma: what a technology offers against what its buyers can use, over time
    t = dict(en=dict(y='PERFORMANCE', x='time →', hi='what the top of the market can use', lo='what the low end can use', sus='established technology', dis='disruptive technology',
                     a='overshoots its customers', b='good enough for the main market', f='Fig. — Technology improves faster than its buyers’ needs grow'),
             vi=dict(y='HIỆU NĂNG', x='thời gian →', hi='mức phân khúc cao dùng tới', lo='mức phân khúc thấp dùng tới', sus='công nghệ đang thống trị', dis='công nghệ đột phá',
                     a='vượt quá nhu cầu khách hàng', b='đủ tốt cho thị trường chính', f='Hình — Công nghệ tiến nhanh hơn nhu cầu của người mua'))[L]
    X0, X1, Y0, Y1 = 90, 930, 500, 60; o = [svg(600)]
    o.append(f'<path d="M{X0},{Y1 - 10} L{X0},{Y0} L{X1 + 10},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    o.append(txt(X0 + 12, Y1 + 4, t['y'], 19, MUTED, ls=2.5)); o.append(txt(X1, Y0 + 34, t['x'], 22, MUTED, 'end', 'italic'))
    # the market's needs: two gentle dashed lines; the technologies: two steep ones
    for (ya, yb, lab) in ((300, 215, t['hi']), (455, 385, t['lo'])):
        o.append(f'<line x1="{X0}" y1="{ya}" x2="{X1}" y2="{yb}" stroke="{MUTED}" stroke-width="2" stroke-dasharray="9 7"/>'); o.append(txt(X1, yb - 14, lab, 21, MUTED, 'end', 'italic'))
    o.append(arrow(X0 + 30, 395, 760, 80, INK, 3.2)); o.append(arrow(330, 492, X1 - 20, 235, ACC, 3.2))
    o.append(txt(430, 160, t['sus'], 24, INK, 'end', weight='bold')); o.append(txt(560, 474, t['dis'], 24, ACC, weight='bold'))
    # where each line crosses a need
    def cross(ax, ay, bx, by, na, nb):   # the line a-b against the need line from (X0, na) to (X1, nb)
        k1 = (by - ay) / (bx - ax); k2 = (nb - na) / (X1 - X0); x = (na - ay + k1 * ax - k2 * X0) / (k1 - k2); return x, ay + k1 * (x - ax)
    x, y = cross(X0 + 30, 395, 760, 80, 300, 215); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{INK}"/>'); o.append(txt(x + 18, y + 34, t['a'], 22, INK, style='italic'))
    x, y = cross(330, 492, X1 - 20, 235, 455, 385); o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{ACC}"/>'); o.append(txt(x - 16, y - 20, t['b'], 22, ACC, 'end', 'italic'))
    cap(o, 585, t['f']); o.append('</svg>'); return ''.join(o)

def maslow(L):   # Motivation and Personality: the five levels, the widest at the foot
    t = dict(en=dict(l=['Physiological', 'Safety', 'Belonging and love', 'Esteem', 'Self-actualisation'], n=['food · water · sleep · warmth', 'security · stability · order', 'friends · family · a group', 'respect · competence', 'one’s own potential'],
                     d='deficiency needs', g='growth', f='Fig. — The hierarchy of needs: a lower need, once met, gives way to the next'),
             vi=dict(l=['Sinh lý', 'An toàn', 'Gắn bó và yêu thương', 'Được tôn trọng', 'Tự hiện thực hoá'], n=['ăn · uống · ngủ · ấm', 'an ninh · ổn định · trật tự', 'bạn bè · gia đình · tập thể', 'được nể trọng · năng lực', 'tiềm năng của chính mình'],
                     d='nhu cầu thiếu hụt', g='phát triển', f='Hình — Tháp nhu cầu: nhu cầu dưới được đáp ứng thì nhu cầu trên nổi lên'))[L]
    cx, top, base, half = 440, 50, 520, 330; n = 5; hgt = (base - top) / n; o = [svg(600, hatch('hm', .4))]
    wAt = lambda y: half * (y - top) / (base - top)
    for k in range(n):   # k = 0 at the foot
        yb = base - k * hgt; ya = yb - hgt; wa, wb = wAt(ya), wAt(yb); top5 = k == n - 1
        o.append(f'<path d="M{cx - wb:.1f},{yb:.1f} L{cx + wb:.1f},{yb:.1f} L{cx + wa:.1f},{ya:.1f} L{cx - wa:.1f},{ya:.1f} Z" fill="{ACC if top5 else OCHRE}" fill-opacity="{.88 if top5 else (.5, .38, .26, .14)[k]}" stroke="{INK}" stroke-width="2"/>')
        ym = (ya + yb) / 2
        if top5: o.append(txt(cx + wb + 26, ym + 2, t['l'][k], 25, ACC, weight='bold')); o.append(txt(cx + wb + 26, ym + 30, t['n'][k], 20, MUTED, style='italic')); o.append(f'<line x1="{cx + wb * .5:.1f}" y1="{ym + 8:.1f}" x2="{cx + wb + 18:.1f}" y2="{ym - 4:.1f}" stroke="{ACC}" stroke-width="1.4"/>')
        else:
            if k >= 3: o.append(txt(cx + (wa + wb) / 2 + 26, ym + 2, t['l'][k], 25, INK, weight='bold')); o.append(txt(cx + (wa + wb) / 2 + 26, ym + 30, t['n'][k], 20, MUTED, style='italic')); o.append(f'<line x1="{cx + (wa + wb) / 4:.1f}" y1="{ym + 8:.1f}" x2="{cx + (wa + wb) / 2 + 18:.1f}" y2="{ym - 4:.1f}" stroke="{INK}" stroke-width="1.4"/>')
            else: o.append(txt(cx, ym - 2, t['l'][k], 25, INK, 'middle', weight='bold')); o.append(txt(cx, ym + 24, t['n'][k], 19, MUTED, 'middle', 'italic'))
    # the four lower levels bracketed: what is missed when it is missing; the top: growth
    bx = cx - half - 34; o.append(f'<path d="M{bx + 14},{top + hgt + 6:.1f} L{bx},{top + hgt + 6:.1f} L{bx},{base} L{bx + 14},{base}" fill="none" stroke="{MUTED}" stroke-width="1.6"/>')
    o.append(f'<text transform="translate({bx - 14},{(top + hgt + base) / 2:.1f}) rotate(-90)" font-family="{F}" font-size="21" font-style="italic" fill="{MUTED}" text-anchor="middle">{html.escape(t["d"])}</text>')
    o.append(txt(cx - wAt(top + hgt) - 16, top + hgt * .62, t['g'], 21, ACC, 'end', 'italic'))
    cap(o, 585, t['f']); o.append('</svg>'); return ''.join(o)

def compound(L):   # The Psychology of Money: one unit growing 8 % a year for fifty years (computed)
    t = dict(en=dict(y='VALUE OF 1 INVESTED', x='years →', a='after 40 years: {a:.0f}×', b='after 50 years: {b:.0f}×', n='the last 10 years add more than the first 40',
                     f='Fig. — Compounding: 1 growing 8 % a year (illustrative rate)'),
             vi=dict(y='GIÁ TRỊ CỦA 1 ĐỒNG ĐẦU TƯ', x='năm →', a='sau 40 năm: {a:.0f} lần', b='sau 50 năm: {b:.0f} lần', n='10 năm cuối thêm nhiều hơn 40 năm đầu',
                     f='Hình — Lãi kép: 1 đồng tăng 8 % mỗi năm (lãi suất minh hoạ)'))[L]
    X0, X1, Y0, Y1, ymax = 110, 930, 470, 70, 50; v = lambda yr: 1.08 ** yr; px = lambda yr: X0 + (X1 - X0) * yr / 50; py = lambda val: Y0 - (Y0 - Y1) * val / ymax
    o = [svg(580, hatch('hc', .45))]
    pts = [(px(i / 4), py(v(i / 4))) for i in range(201)]; line = ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    o.append(f'<path d="M{X0},{Y0} L{line} L{X1},{Y0} Z" fill="{ACC}" opacity=".13"/>')
    late = [(x, y) for x, y in pts if x >= px(40) - .01]; o.append('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in late) + f' L{X1},{py(v(40)):.1f} Z" fill="url(#hc)"/>')
    for val in (10, 20, 30, 40):
        o.append(f'<line x1="{X0}" y1="{py(val):.1f}" x2="{X1}" y2="{py(val):.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".55"/>'); o.append(txt(X0 - 12, py(val) + 8, f'{val}×', 22, MUTED, 'end'))
    o.append(txt(X0 - 12, py(1) + 8, '1×', 22, MUTED, 'end'))
    o.append(f'<path d="M{X0},{Y1 - 10} L{X0},{Y0} L{X1 + 8},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for yr in (0, 10, 20, 30, 40, 50): o.append(f'<line x1="{px(yr):.1f}" y1="{Y0}" x2="{px(yr):.1f}" y2="{Y0 + 8}" stroke="{INK}" stroke-width="1.6"/>'); o.append(txt(px(yr), Y0 + 34, str(yr), 21, MUTED, 'middle'))
    o.append(f'<path d="M{line}" fill="none" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>')
    o.append(f'<line x1="{px(40):.1f}" y1="{py(v(40)):.1f}" x2="{X1}" y2="{py(v(40)):.1f}" stroke="{INK}" stroke-width="1.3"/>')
    o.append(f'<circle cx="{px(40):.1f}" cy="{py(v(40)):.1f}" r="6.5" fill="{INK}"/>'); o.append(txt(px(40) - 14, py(v(40)) - 14, t['a'].format(a=v(40)), 23, INK, 'end', 'italic'))
    o.append(f'<circle cx="{px(50):.1f}" cy="{py(v(50)):.1f}" r="7" fill="{ACC}"/>'); o.append(txt(px(50) - 16, py(v(50)) + 2, t['b'].format(b=v(50)), 23, ACC, 'end', 'italic'))
    assert v(50) - v(40) > v(40) - 1
    o.append(txt(X0 + 16, Y1 + 6, t['y'], 19, MUTED, ls=2.5)); o.append(txt(X0 + 30, py(37), t['n'], 24, INK, style='italic')); o.append(txt(X1, Y0 + 66, t['x'], 22, MUTED, 'end', 'italic'))
    cap(o, 572, t['f']); o.append('</svg>'); return ''.join(o)

def disc(L):   # The DISC model: two axes, four styles
    t = dict(en=dict(up='outgoing · fast-paced', dn='reserved · steady-paced', lf='task', rt='people', n=['Dominance', 'Influence', 'Steadiness', 'Conscientiousness'],
                     w=[['direct · decisive', 'driven by results'], ['enthusiastic · persuasive', 'moved by recognition'], ['patient · loyal', 'values harmony'], ['careful · analytical', 'values quality']],
                     f='Fig. — The four DISC styles; most people blend two or three'),
             vi=dict(up='hướng ngoại · nhịp nhanh', dn='dè dặt · nhịp chậm', lf='công việc', rt='con người', n=['Thống trị', 'Ảnh hưởng', 'Kiên định', 'Tận tâm'],
                     w=[['thẳng thắn · quyết đoán', 'hướng tới kết quả'], ['nhiệt tình · thuyết phục', 'cần được ghi nhận'], ['kiên nhẫn · trung thành', 'trọng sự hài hoà'], ['cẩn thận · phân tích', 'trọng chất lượng']],
                     f='Hình — Bốn phong cách DISC; phần lớn mọi người pha hai hoặc ba'))[L]
    cx, cy, R = 500, 300, 215; o = [svg(640, hatch('hd', .3))]
    o.append(f'<path d="M{cx},{cy} L{cx},{cy - R} A{R},{R} 0 0 0 {cx - R},{cy} Z" fill="{ACC}" opacity=".85"/>')   # D: the accent
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    o.append(f'<line x1="{cx - R - 30}" y1="{cy}" x2="{cx + R + 30}" y2="{cy}" stroke="{INK}" stroke-width="2"/><line x1="{cx}" y1="{cy - R - 30}" x2="{cx}" y2="{cy + R + 30}" stroke="{INK}" stroke-width="2"/>')
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):   # D, I, S, C clockwise from the top left
        lx, ly = cx + sx * R * .40, cy + sy * R * .36; col = PAPER if k == 0 else INK
        o.append(txt(lx, ly + 22, 'DISC'[k], 84, col, 'middle', weight='bold'))
        ox = cx + sx * (R + 44); an = 'end' if sx < 0 else 'start'; oy = cy + sy * R * .62
        o.append(txt(ox, oy - 26, t['n'][k], 25, ACC if k == 0 else INK, an, weight='bold')); o.append(txt(ox, oy + 2, t['w'][k][0], 20, MUTED, an, 'italic')); o.append(txt(ox, oy + 28, t['w'][k][1], 20, MUTED, an, 'italic'))
    o.append(txt(cx, cy - R - 42, t['up'], 22, MUTED, 'middle', 'italic')); o.append(txt(cx, cy + R + 58, t['dn'], 22, MUTED, 'middle', 'italic'))
    o.append(txt(cx - R - 40, cy + 8, t['lf'], 22, MUTED, 'end', 'italic')); o.append(txt(cx + R + 40, cy + 8, t['rt'], 22, MUTED, 'start', 'italic'))
    cap(o, 625, t['f']); o.append('</svg>'); return ''.join(o)

def lightcone(L):   # A Brief History of Time: an event's light cones
    t = dict(en=dict(tm='time', sp='space', ev='the event (here, now)', fu='future light cone', fu2='what the event can affect', pa='past light cone', pa2='what can have affected it',
                     el='elsewhere', el2='beyond reach: nothing outruns light', ray='path of a light ray', f='Fig. — Space-time around one event'),
             vi=dict(tm='thời gian', sp='không gian', ev='sự kiện (ở đây, lúc này)', fu='nón ánh sáng tương lai', fu2='những gì sự kiện có thể tác động', pa='nón ánh sáng quá khứ', pa2='những gì có thể đã tác động tới nó',
                     el='vùng “nơi khác”', el2='ngoài tầm với của ánh sáng', ray='đường đi của một tia sáng', f='Hình — Không-thời gian quanh một sự kiện'))[L]
    cx, cy, w, h, ry = 400, 300, 200, 215, 36; o = [svg(640, hatch('hl', .42))]
    o.append(arrow(cx, cy + h + 48, cx, cy - h - 48, MUTED, 1.6)); o.append(txt(cx + 12, cy - h - 34, t['tm'], 22, MUTED, style='italic'))
    o.append(arrow(cx - w - 110, cy, cx + w + 120, cy, MUTED, 1.6)); o.append(txt(cx + w + 118, cy - 14, t['sp'], 22, MUTED, 'end', 'italic'))
    o.append(f'<path d="M{cx},{cy} L{cx - w},{cy + h} A{w},{ry} 0 0 0 {cx + w},{cy + h} Z" fill="url(#hl)" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')   # the past
    o.append(f'<path d="M{cx - w},{cy + h} A{w},{ry} 0 0 1 {cx + w},{cy + h}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-dasharray="6 6"/>')
    o.append(f'<path d="M{cx},{cy} L{cx - w},{cy - h} A{w},{ry} 0 0 0 {cx + w},{cy - h} Z" fill="{ACC}" opacity=".2"/>')   # the future
    o.append(f'<ellipse cx="{cx}" cy="{cy - h}" rx="{w}" ry="{ry}" fill="{ACC}" opacity=".3" stroke="{INK}" stroke-width="2.2"/>')
    o.append(f'<path d="M{cx - w},{cy - h} L{cx},{cy} L{cx + w},{cy - h}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="8" fill="{ACC}" stroke="{INK}" stroke-width="1.5"/>')
    X = 660
    o.append(txt(X, cy - h * .62, t['fu'], 25, ACC, weight='bold')); o.append(txt(X, cy - h * .62 + 28, t['fu2'], 20, MUTED, style='italic')); o.append(f'<line x1="{cx + w * .5}" y1="{cy - h * .66:.1f}" x2="{X - 10}" y2="{cy - h * .62 - 8:.1f}" stroke="{ACC}" stroke-width="1.3"/>')
    o.append(txt(X, cy + h * .62, t['pa'], 25, INK, weight='bold')); o.append(txt(X, cy + h * .62 + 28, t['pa2'], 20, MUTED, style='italic')); o.append(f'<line x1="{cx + w * .5}" y1="{cy + h * .58:.1f}" x2="{X - 10}" y2="{cy + h * .62 - 8:.1f}" stroke="{INK}" stroke-width="1.3"/>')
    o.append(txt(X, cy + 40, t['el'], 23, MUTED, weight='bold')); o.append(txt(X, cy + 66, t['el2'], 19, MUTED, style='italic'))
    o.append(txt(cx - 16, cy + 44, t['ev'], 21, INK, 'end', 'italic')); o.append(f'<line x1="{cx - 12}" y1="{cy + 30}" x2="{cx - 4}" y2="{cy + 8}" stroke="{INK}" stroke-width="1.2"/>')
    o.append(f'<text transform="translate({cx - w * .62 - 20:.1f},{cy - h * .62 + 22:.1f}) rotate({math.degrees(math.atan2(h, w)):.1f})" font-family="{F}" font-size="19" font-style="italic" fill="{MUTED}" text-anchor="middle">{html.escape(t["ray"])}</text>')
    cap(o, 625, t['f']); o.append('</svg>'); return ''.join(o)

def lorenz(L):   # Deep Simplicity: Lorenz's three equations (1963) run twice, the starts 0.001 apart (computed: RK4)
    t = dict(en=dict(y='X', x='time →', a='the two runs agree…', b='…then part for good', s1='first run', s2='the same, started 0.001 away',
                     f='Fig. — The butterfly effect: two runs of Lorenz’s equations (computed)'),
             vi=dict(y='X', x='thời gian →', a='hai lần chạy trùng nhau…', b='…rồi tách hẳn', s1='lần chạy đầu', s2='lần hai, điểm đầu lệch 0,001',
                     f='Hình — Hiệu ứng cánh bướm: hai lần chạy hệ phương trình Lorenz (tính thật)'))[L]
    def run(x, y, z, n, dt=0.005, s=10, r=28, b=8 / 3):
        f = lambda x, y, z: (s * (y - x), x * (r - z) - y, x * y - b * z); out = []
        for i in range(n):
            if i % 8 == 0: out.append(x)
            k1 = f(x, y, z); k2 = f(x + dt / 2 * k1[0], y + dt / 2 * k1[1], z + dt / 2 * k1[2]); k3 = f(x + dt / 2 * k2[0], y + dt / 2 * k2[1], z + dt / 2 * k2[2]); k4 = f(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2])
            x += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); y += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]); z += dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        return out
    N = 6400; A = run(1, 1, 20, N); B = run(1.001, 1, 20, N); n = len(A); X0, X1, Y0, Y1 = 90, 940, 470, 80
    px = lambda i: X0 + (X1 - X0) * i / (n - 1); py = lambda v: (Y0 + Y1) / 2 - v * (Y0 - Y1) / 44
    split = next(i for i in range(n) if abs(A[i] - B[i]) > 3)
    T0, DUR = .4, 8; ts = T0 + DUR * split / (n - 1)
    o = [svg(600, wipe('lzw', X0, X1, T0, DUR))]
    o.append(fade(f'<rect x="{px(split):.1f}" y="{Y1}" width="{X1 - px(split):.1f}" height="{Y0 - Y1}" fill="{MUTED}" opacity=".1"/>', ts - .2))
    o.append(f'<line x1="{X0}" y1="{(Y0 + Y1) / 2}" x2="{X1}" y2="{(Y0 + Y1) / 2}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".6"/>')
    o.append(f'<path d="M{X0},{Y1 - 10} L{X0},{Y0} L{X1 + 8},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    o.append('<g clip-path="url(#lzw)">')
    o.append('<path d="M' + ' L'.join(f'{px(i):.1f},{py(v):.1f}' for i, v in enumerate(B)) + f'" fill="none" stroke="{ACC}" stroke-width="2.6" stroke-linejoin="round"/>')
    o.append('<path d="M' + ' L'.join(f'{px(i):.1f},{py(v):.1f}' for i, v in enumerate(A)) + f'" fill="none" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')
    o.append('</g>')
    o.append(txt(X1, Y0 + 34, t['x'], 22, MUTED, 'end', 'italic'))
    o.append(fade(txt((X0 + px(split)) / 2 + 10, Y1 - 22, t['a'], 23, INK, 'middle', 'italic'), T0 + .4)); o.append(fade(txt((px(split) + X1) / 2, Y1 - 22, t['b'], 23, ACC, 'middle', 'italic'), ts))
    lx = X0 + 10; o.append(f'<line x1="{lx}" y1="528" x2="{lx + 34}" y2="528" stroke="{INK}" stroke-width="2.4"/>'); o.append(txt(lx + 44, 536, t['s1'], 22, INK))
    lx2 = lx + 64 + len(t['s1']) * 12; o.append(f'<line x1="{lx2}" y1="528" x2="{lx2 + 34}" y2="528" stroke="{ACC}" stroke-width="3"/>'); o.append(txt(lx2 + 44, 536, t['s2'], 22, INK))
    cap(o, 588, t['f']); o.append('</svg>'); return ''.join(o)

# ---- figures that move, for four more summaries
MONO = "'Courier New', Courier, monospace"
def alt(i, n, inner): return f'<g data-alt="{i}/{n}"' + (' display="none"' if i else '') + f'>{inner}</g>'   # one of n versions: another each time it plays (as written: the first)
def weasel(L):   # The Blind Watchmaker: Dawkins's program, run here (100 copies a generation, 1 letter in 20 miscopied, the closest kept)
    t = dict(en=dict(a='Cumulative selection: the closest copy is kept, then copied again', b='Single-step selection: a new line at random each time',
                     g='generation', y='letters right', done='all 28 right after {} generations', rnd='by chance alone: {} of 28',
                     f='Fig. — Dawkins’s weasel program, really run (by chance alone: 1 try in about 10⁴⁰)'),
             vi=dict(a='Chọn lọc tích luỹ: giữ bản gần nhất, rồi chép tiếp từ nó', b='Chọn lọc một bước: mỗi lần một dòng ngẫu nhiên mới',
                     g='thế hệ', y='số chữ đúng', done='đúng cả 28 chữ sau {} thế hệ', rnd='chỉ nhờ may rủi: {} trên 28',
                     f='Hình — Chương trình “con chồn” của Dawkins, chạy thật (may rủi: 1 lần trong khoảng 10⁴⁰)'))[L]
    TG = 'METHINKS IT IS LIKE A WEASEL'; AB = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '; n = len(TG); score = lambda s: sum(a == b for a, b in zip(s, TG))
    def run(seed):
        rng = random.Random(seed); rs = lambda: ''.join(rng.choice(AB) for _ in TG); cur = rs(); gens = [cur]; rnd = [rs()]
        while cur != TG and len(gens) < 160:
            cur = max((''.join(c if rng.random() > .05 else rng.choice(AB) for c in cur) for _ in range(100)), key=score); gens.append(cur); rnd.append(rs())
        return gens, rnd
    runs = [run(s) for s in (3, 11, 29)]; gmax = 10 * math.ceil(max(len(g) - 1 for g, _ in runs) / 10)
    X0, CW, T0 = 80, 30, .5; CX0, CX1, CY0, CY1 = 110, 930, 500, 300
    px = lambda g: CX0 + (CX1 - CX0) * g / gmax; py = lambda v: CY0 - (CY0 - CY1) * v / n
    o = [svg(616, ''.join(wipe(f'wz{k}', CX0, px(len(g) - 1), T0, min(9, max(4, (len(g) - 1) * .14))) for k, (g, _) in enumerate(runs)))]
    for y, lab, col in ((38, t['a'], INK), (158, t['b'], MUTED)):
        o.append(txt(X0, y, lab, 22, col, style='italic'))
        o.append(''.join(f'<rect x="{X0 + i * CW + 1.5}" y="{y + 14}" width="{CW - 3}" height="42" fill="none" stroke="{MUTED}" stroke-width="1" opacity=".55"/>' for i in range(n)))
    for v in (7, 14, 21, 28):
        o.append(f'<line x1="{CX0}" y1="{py(v):.1f}" x2="{CX1}" y2="{py(v):.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".55"/>'); o.append(txt(CX0 - 12, py(v) + 7, str(v), 20, MUTED, 'end'))
    o.append(txt(CX0 - 12, CY0 + 7, '0', 20, MUTED, 'end')); o.append(f'<path d="M{CX0},{CY1 - 14} L{CX0},{CY0} L{CX1 + 8},{CY0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for g in range(0, gmax + 1, 10): o.append(f'<line x1="{px(g):.1f}" y1="{CY0}" x2="{px(g):.1f}" y2="{CY0 + 7}" stroke="{INK}" stroke-width="1.5"/>'); o.append(txt(px(g), CY0 + 30, str(g), 20, MUTED, 'middle'))
    o.append(txt(CX0 + 12, CY1 - 4, t['y'].upper(), 17, MUTED, ls=2.5)); o.append(txt(CX1, CY0 + 56, t['g'] + ' →', 20, MUTED, 'end', 'italic'))
    for k, (gens, rnd) in enumerate(runs):
        G = len(gens) - 1; d = min(9, max(4, G * .14)); tg = lambda g: T0 + d * g / max(1, G); p = []
        for y, rows, col in ((52, gens, INK), (172, rnd, MUTED)):
            p.append(f'<g font-family="{MONO}" font-size="27" font-weight="bold" text-anchor="middle" fill="{col}">'
                     + ''.join(f'<text x="{X0 + i * CW + CW / 2}" y="{y + 30}"{an(T0, d, lin=True, frames=[r[i] for r in rows])}>{html.escape(rows[-1][i])}</text>' for i in range(n)) + '</g>')
        for i in range(n):   # a mark under a letter from when it is right for good
            g0 = next(g for g in range(G + 1) if all(r[i] == TG[i] for r in gens[g:]))
            p.append(f'<rect x="{X0 + i * CW + 4}" y="112" width="{CW - 8}" height="3" fill="{ACC}"{an(tg(g0), .3, "opacity:0:1")}/>')
        p.append(txt(X0 + n * CW, 38, '', 21, MUTED, 'end').replace('></text>', an(T0, d, lin=True, frames=[f'{t["g"]} {g}' for g in range(G + 1)]) + f'>{t["g"]} {G}</text>'))
        p.append(f'<g clip-path="url(#wz{k})">'
                 + '<path d="M' + ' L'.join(f'{px(g):.1f},{py(score(s)):.1f}' for g, s in enumerate(rnd)) + f'" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linejoin="round"/>'
                 + '<path d="M' + ' L'.join(f'{px(g):.1f},{py(score(s)):.1f}' for g, s in enumerate(gens)) + f'" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/></g>')
        right = px(G) > (CX0 + CX1) / 2
        p.append(fade(f'<circle cx="{px(G):.1f}" cy="{py(n):.1f}" r="6" fill="{ACC}"/>' + txt(px(G) + (-14 if right else 14), py(n) - 14, t['done'].format(G), 22, ACC, 'end' if right else 'start', 'italic')
                      + txt(px(G) + (-14 if right else 14), py(7) - 9, t['rnd'].format(score(rnd[-1])), 21, MUTED, 'end' if right else 'start', 'italic'), T0 + d))
        o.append(alt(k, len(runs), ''.join(p)))
    cap(o, 598, t['f']); o.append('</svg>'); return ''.join(o)

def decoy(L):   # Predictably Irrational: The Economist's three offers, and the same without the one nobody takes (Ariely's 100 students)
    t = dict(en=dict(o=('Web only', 'Print only', 'Print + web'), p=('$59', '$125', '$125'), dec='the decoy', no='not offered', l1='three offers', l2='the decoy removed',
                     y='students choosing it, of 100', f='Fig. — A useless third offer changes the choice between the other two'),
             vi=dict(o=('Chỉ bản web', 'Chỉ báo in', 'Báo in + web'), p=('59 USD', '125 USD', '125 USD'), dec='mồi nhử', no='không chào', l1='ba gói', l2='bỏ gói mồi',
                     y='số sinh viên chọn, trên 100', f='Hình — Một gói thừa làm đổi lựa chọn giữa hai gói còn lại'))[L]
    A, B = (16, 0, 84), (68, None, 32); Y0, K, BW = 440, 3.1, 78; CX = (230, 510, 790); T1, T2 = .4, 3.6
    o = [svg(640, hatch('dh', .6))]
    for v in (25, 50, 75, 100):
        o.append(f'<line x1="90" y1="{Y0 - v * K:.1f}" x2="930" y2="{Y0 - v * K:.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".55"/>'); o.append(txt(78, Y0 - v * K + 7, str(v), 20, MUTED, 'end'))
    o.append(txt(102, Y0 - 100 * K - 14, t['y'].upper(), 17, MUTED, ls=2.5)); o.append(f'<line x1="90" y1="{Y0}" x2="930" y2="{Y0}" stroke="{INK}" stroke-width="2"/>')
    def bar(x, v, fill, t0, col):
        h = v * K
        return (f'<rect x="{x}" y="{Y0 - h:.1f}" width="{BW}" height="{h:.1f}" fill="{fill}" stroke="{INK}" stroke-width="1.4"{an(t0, 1.1, f"y:{Y0}:{Y0 - h:.1f};height:0:{h:.1f}")}/>'
                + fade(txt(x + BW / 2, Y0 - h - 12, str(v), 27, col, 'middle', weight='bold'), t0 + .9, .4))
    for i, cx in enumerate(CX):
        o.append(txt(cx, Y0 + 36, t['o'][i], 24, INK, 'middle', weight='bold')); o.append(txt(cx, Y0 + 66, t['p'][i], 22, MUTED, 'middle'))
        o.append(bar(cx - BW - 6, A[i], 'url(#dh)', T1 + i * .25, INK) if A[i] else fade(txt(cx - BW / 2 - 6, Y0 - 12, '0', 27, INK, 'middle', weight='bold'), T1 + i * .25 + .9, .4))
        if B[i] is not None: o.append(bar(cx + 6, B[i], ACC, T2 + .5 + (i > 0) * .25, ACC).replace(f'fill="{ACC}" stroke', f'fill="{ACC}" fill-opacity=".85" stroke'))
    cx = CX[1]; o.append(fade(txt(cx, Y0 - 150, t['dec'], 24, ACC, 'middle', 'italic') + arrow(cx, Y0 - 138, cx, Y0 - 52, ACC, 1.8), T1 + 1.6))
    o.append(f'<line x1="{cx - 78}" y1="{Y0 + 28}" x2="{cx + 78}" y2="{Y0 + 28}" stroke="{ACC}" stroke-width="2.4"{an(T2, .5, f"x2:{cx - 78}:{cx + 78}")}/>')
    o.append(fade(txt(cx + BW / 2 + 6, Y0 - 12, t['no'], 19, ACC, 'middle', 'italic'), T2 + .5))
    legend(o, 250, 572, [(lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="url(#dh)" stroke="{INK}" stroke-width="1"/>', t['l1']),
                         (lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="{ACC}" fill-opacity=".85" stroke="{INK}" stroke-width="1"/>', t['l2'])])
    cap(o, 624, t['f']); o.append('</svg>'); return ''.join(o)

def gpu(L):   # The Nvidia Way: one picture's pixels worked out by a few strong cores in turn, or by a small core each at once
    t = dict(en=dict(a='CPU', a2='4 strong cores, pixel after pixel', b='GPU', b2='a small core for every pixel, all at once', px='pixels done',
                     f='Fig. — Why a graphics chip suits work made of many small equal sums (schematic)'),
             vi=dict(a='CPU', a2='4 lõi mạnh, lần lượt từng điểm ảnh', b='GPU', b2='mỗi điểm ảnh một lõi nhỏ, cùng lúc', px='điểm ảnh đã xong',
                     f='Hình — Vì sao chip đồ hoạ hợp với việc gồm rất nhiều phép tính nhỏ giống nhau (sơ đồ)'))[L]
    NX, NY, C = 28, 16, 15; GW, GH = NX * C, NY * C; XA, XB, Y = 55, 525, 96; T0, DUR = .5, 8
    mix = lambda a, b, k: '#' + ''.join(f'{round(int(a[i:i + 2], 16) * (1 - k) + int(b[i:i + 2], 16) * k):02x}' for i in (1, 3, 5))
    def tone(i, j):   # a small landscape: a sun, two ranges of hills, a sky paling to the horizon
        x, y = (i + .5) / NX, (j + .5) / NY; h1 = .62 + .13 * math.sin(x * 5.2 + .6); h2 = .78 + .09 * math.sin(x * 8.1 + 2.2)
        if y > h2: return mix(ACC, INK, .25 + .4 * (y - h2))
        if y > h1: return mix(OCHRE, ACC, .35)
        if ((x - .72) * NX) ** 2 + ((y - .3) * NY) ** 2 < 2.7 ** 2: return mix(OCHRE, PAPER, .1)
        return mix(PAPER, MUTED, .06 + .34 * (1 - y / h1) ** 1.4)
    pic = ''
    for j in range(NY):   # (a row's cells of one tone: one rectangle)
        i = 0
        while i < NX:
            k = i
            while k < NX and tone(k, j) == tone(i, j): k += 1
            pic += f'<rect x="{i * C}" y="{j * C}" width="{(k - i) * C + .4}" height="{C + .4}" fill="{tone(i, j)}"/>'; i = k
    band = NY // 4; dr = DUR / band   # the CPU's four cores: a band of rows each, a row at a time
    clip = ''.join(f'<rect x="0" y="{j * C - .6}" width="{GW}" height="{C + 1.2}"{an(T0 + (j % band) * dr, dr, f"width:0:{GW}", lin=True)}/>' for j in range(NY))
    o = [svg(480, f'<g id="gpic">{pic}</g><clipPath id="gcl">{clip}</clipPath>')]
    grid = ''.join(f'<line x1="{i * C}" y1="0" x2="{i * C}" y2="{GH}" stroke="{INK}" stroke-width=".7" opacity=".16"/>' for i in range(NX + 1)) + ''.join(f'<line x1="0" y1="{j * C}" x2="{GW}" y2="{j * C}" stroke="{INK}" stroke-width=".7" opacity=".16"/>' for j in range(NY + 1))
    tot = NX * NY
    for x, name, sub, body, frames in ((XA, t['a'], t['a2'], '<g clip-path="url(#gcl)"><use href="#gpic"/></g>', [f'{round(tot * k / 80)} / {tot}' for k in range(81)]),
                                       (XB, t['b'], t['b2'], f'<g{an(T0, .45, "opacity:0:1")}><use href="#gpic"/></g>', None)):
        o.append(txt(x, 46, name, 30, INK, weight='bold')); o.append(txt(x + 78, 46, sub, 21, MUTED, style='italic'))
        o.append(f'<g transform="translate({x},{Y})">{body}{grid}<rect x="0" y="0" width="{GW}" height="{GH}" fill="none" stroke="{INK}" stroke-width="1.6"/></g>')
        o.append(txt(x, Y + GH + 34, t['px'] + ':', 21, MUTED))
        num = txt(x + GW, Y + GH + 34, f'{tot} / {tot}', 23, INK, 'end', weight='bold')
        o.append(num.replace('<text', '<text' + (an(T0, DUR, lin=True, frames=frames) if frames else an(T0, .45, lin=True, frames=[f'0 / {tot}', f'{tot} / {tot}'])), 1))
    for k in range(4): o.append(f'<path d="M{XA - 16},{Y + (k + .5) * band * C - 7} l10,7 l-10,7 Z" fill="{ACC}"/>')   # a core at each band
    cap(o, 458, t['f']); o.append('</svg>'); return ''.join(o)

def axes_map(L):   # Guns, Germs, and Steel: the continents' axes, and how fast crops and livestock spread along them (Diamond's rates, ch. 10; coasts: Natural Earth)
    t = dict(en=dict(ea='Eurasia runs east–west', am='the Americas run north–south', af='Africa runs north–south', tr='the tropics',
                     r1='Fertile Crescent crops: about 1.1 km a year', r2='Mexico’s crops, northward: under 0.8 km a year', r3='the llama, northward: 0.3 km a year',
                     yr='year', f='Fig. — Along a latitude a crop keeps its climate; across them it does not (rates: Diamond)'),
             vi=dict(ea='Á-Âu trải theo hướng đông–tây', am='châu Mỹ trải theo hướng bắc–nam', af='châu Phi trải theo hướng bắc–nam', tr='vùng nhiệt đới',
                     r1='cây trồng Lưỡi liềm Màu mỡ: khoảng 1,1 km mỗi năm', r2='cây trồng Mexico, lên phía bắc: dưới 0,8 km mỗi năm', r3='lạc đà llama, lên phía bắc: 0,3 km mỗi năm',
                     yr='năm', f='Hình — Đi cùng vĩ độ, cây giữ nguyên khí hậu; đổi vĩ độ thì không (tốc độ: Diamond)'))[L]
    S = 1000 / 352; X = lambda lon: (lon + 170) * S; Yq = lambda lat: 24 + (76 - lat) * S; MB = Yq(-57)
    o = [svg(560, f'<clipPath id="axC"><rect x="0" y="0" width="1000" height="{MB:.1f}"/></clipPath>')]
    y1, y2 = Yq(23.4), Yq(-23.4)
    o.append(f'<rect x="0" y="{y1:.1f}" width="1000" height="{y2 - y1:.1f}" fill="{OCHRE}" opacity=".1"/>')
    for y in (y1, y2): o.append(f'<line x1="0" y1="{y:.1f}" x2="1000" y2="{y:.1f}" stroke="{OCHRE}" stroke-width="1.1" stroke-dasharray="3 6" opacity=".8"/>')
    o.append(txt(X(-150), Yq(0) + 7, t['tr'], 20, OCHRE, style='italic'))
    o.append(f'<path d="{land_d(lambda lon, lat: (X(lon), Yq(lat)), (0, 0, 1000, MB), .5, 6)}" clip-path="url(#axC)" fill="{MUTED}" fill-opacity=".3" fill-rule="evenodd" stroke="{INK}" stroke-width="1" stroke-opacity=".6" stroke-linejoin="round"/>')
    two = lambda x0, y0, x1, y1: arrow(x0, y0, x1, y1, INK, 2.2) + arrow(x1, y1, x0, y0, INK, 2.2)   # an axis: an arrow both ways
    o.append(two(X(-8), Yq(54), X(138), Yq(54))); o.append(txt(X(66), Yq(54) - 12, t['ea'], 23, INK, 'middle', 'italic'))
    o.append(two(X(-118), Yq(62), X(-62), Yq(-46))); o.append(txt(X(-58), Yq(-50) + 4, t['am'], 23, INK, 'start', 'italic'))
    o.append(two(X(22), Yq(30), X(26), Yq(-30))); o.append(txt(X(30), Yq(-40), t['af'], 23, INK, 'start', 'italic'))
    # the spreads, each at its rate on one clock (a degree of latitude 111 km; of longitude at 36° N, 90 km)
    YRS = 3800; T0, DUR = .6, 9; tt = lambda yrs: DUR * yrs / YRS; kmx = S / 90; kmy = S / 111; yb = Yq(36)
    xo = X(40); w = 4200 * kmx; e = 2700 * kmx   # west to the Atlantic, east to the Indus
    o.append(f'<rect x="{xo - w:.1f}" y="{yb - 9:.1f}" width="{w:.1f}" height="18" rx="3" fill="{ACC}" fill-opacity=".8"{an(T0, tt(4200 / 1.13), f"x:{xo:.1f}:{xo - w:.1f};width:0:{w:.1f}", lin=True)}/>')
    o.append(f'<rect x="{xo:.1f}" y="{yb - 9:.1f}" width="{e:.1f}" height="18" rx="3" fill="{ACC}" fill-opacity=".8"{an(T0, tt(2700 / 1.13), f"width:0:{e:.1f}", lin=True)}/>')
    for lon, la0, la1, rate in ((-104, 19, 33, .8), (-77, -13, -2, .32)):
        h = (la1 - la0) * S; yy = Yq(la0)
        o.append(f'<rect x="{X(lon) - 9:.1f}" y="{yy - h:.1f}" width="18" height="{h:.1f}" rx="3" fill="{ACC}" fill-opacity=".8"{an(T0, tt((la1 - la0) * 111 / rate), f"y:{yy:.1f}:{yy - h:.1f};height:0:{h:.1f}", lin=True)}/>')
    for x, y in ((xo, yb), (X(-104), Yq(19)), (X(-77), Yq(-13))): o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{INK}" stroke="{PAPER}" stroke-width="1.5"/>')
    o.append(txt(X(-166), MB + 34, '', 23, INK, weight='bold').replace('></text>', an(T0, DUR, lin=True, frames=[f'{t["yr"]} {y:,}'.replace(',', '.' if L == 'vi' else ',') for y in range(0, YRS + 1, 50)]) + f'>{t["yr"]} {YRS:,}</text>'.replace(',', '.' if L == 'vi' else ',')))
    for k, s in enumerate((t['r1'], t['r2'], t['r3'])): o.append(f'<rect x="{X(-90):.1f}" y="{MB + 19 + k * 30:.1f}" width="22" height="12" rx="2" fill="{ACC}" fill-opacity=".8"/>'); o.append(txt(X(-90) + 32, MB + 31 + k * 30, s, 21, INK))
    cap(o, 548, t['f']); o.append('</svg>'); return ''.join(o)

# ---- maps: Natural Earth 1:110m land (tools/data/land-110m.json: world-atlas 2.0.2, TopoJSON; public domain), projected
# per figure and simplified to a fraction of a pixel
LAND_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'land-110m.json')
_LAND = []
def land_rings(mid=0):   # every ring (lon, lat) of the land, the holes (the Caspian) among them; each whole near the longitude mid
    if not _LAND:
        T = json.load(open(LAND_PATH, encoding='utf-8')); sc, tr = T['transform']['scale'], T['transform']['translate']; arcs = []
        for a in T['arcs']:
            x = y = 0; p = []
            for dx, dy in a: x += dx; y += dy; p.append((x * sc[0] + tr[0], y * sc[1] + tr[1]))
            arcs.append(p)
        def ring(ix):
            out = []
            for i in ix: q = arcs[i] if i >= 0 else arcs[~i][::-1]; out.extend(q[1:] if out else q)
            return out
        _LAND.extend(ring(r) for g in T['objects']['land']['geometries'] for poly in g['arcs'] for r in poly)
    # (a ring that crosses the 180th meridian, Russia's and Fiji's, jumps from one edge of the plane to the other: its
    # longitudes are made continuous, then the ring moved by whole turns to lie as near the figure's middle as it can)
    out = []
    for r in _LAND:
        q = [r[0]]
        for a, b in r[1:]:
            a += 360 * round((q[-1][0] - a) / 360); q.append((a, b))
        k = 360 * round((mid - sorted(v[0] for v in q)[len(q) // 2]) / 360); out.append([(a + k, b) for a, b in q])
    return out
def simplify(p, tol):   # Douglas-Peucker, in pixels
    if len(p) < 4: return p
    keep = [False] * len(p); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        i, j = st.pop(); (ax, ay), (bx, by) = p[i], p[j]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy; best, k = 0, -1
        for m in range(i + 1, j):
            x, y = p[m]
            if L2: t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / L2)); d = (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2
            else: d = (x - ax) ** 2 + (y - ay) ** 2
            if d > best: best, k = d, m
        if k >= 0 and best > tol * tol: keep[k] = True; st += [(i, k), (k, j)]
    return [q for q, kk in zip(p, keep) if kk]
def land_d(P, box, tol=.6, mid=0):   # the land's outline in a figure (P: lon, lat → x, y); rings outside box left out
    x0, y0, x1, y1 = box; out = []
    for r in land_rings(mid):
        q = [P(a, b) for a, b in r]; xs = [v[0] for v in q]; ys = [v[1] for v in q]
        if max(xs) < x0 or min(xs) > x1 or max(ys) < y0 or min(ys) > y1: continue
        # (points far outside held on a frame 40 px out: the coast's points are closer together than that, so no edge that
        # crosses the figure is moved, and what lies beyond collapses into a few points)
        q = simplify([(min(max(x, x0 - 40), x1 + 40), min(max(y, y0 - 40), y1 + 40)) for x, y in q], tol)
        if len(q) >= 4: out.append('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in q[:-1]) + ' Z')
    return ''.join(out)
_LAND_EU = []
def on_land(lon, lat):
    if not _LAND_EU: _LAND_EU.extend(land_rings(27))
    c = False
    for r in _LAND_EU:
        for (x1, y1), (x2, y2) in zip(r, r[1:]):
            if (y1 > lat) != (y2 > lat) and lon < x1 + (lat - y1) * (x2 - x1) / (y2 - y1): c = not c
    return c   # (even-odd over every ring: a hole counts as water)
def km(a, b):   # great-circle distance, km
    (l1, p1), (l2, p2) = [(math.radians(x), math.radians(y)) for x, y in (a, b)]
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))
def coast_at(lon, lat_from, lat_to, step=.02):   # the first latitude from lat_from towards lat_to where land meets water
    s = 1 if lat_to > lat_from else -1; lat = lat_from; was = on_land(lon, lat)
    while (lat - lat_to) * s < 0:
        lat += s * step
        if on_land(lon, lat) != was: return lat
    return None
def path_d(pts): return 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
def head(x1, y1, x0, y0, col, L=14):   # an arrow's head at (x1, y1), coming from (x0, y0)
    a = math.atan2(y1 - y0, x1 - x0)
    return f'<path d="M{x1:.1f},{y1:.1f} L{x1 - L * math.cos(a - .42):.1f},{y1 - L * math.sin(a - .42):.1f} L{x1 - L * math.cos(a + .42):.1f},{y1 - L * math.sin(a + .42):.1f} Z" fill="{col}"/>'
def ridge_d(q, step=15, h=4.5):   # a mountain range: small peaks along its line
    out = []; acc = step / 2
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        L = math.hypot(bx - ax, by - ay)
        while acc <= L:
            x, y = ax + (bx - ax) * acc / L, ay + (by - ay) * acc / L; out.append(f'M{x - h:.1f},{y + h * .75:.1f} L{x:.1f},{y - h * .75:.1f} L{x + h:.1f},{y + h * .75:.1f}'); acc += step
        acc -= L
    return ''.join(out)
def num_l(v, L, d=0):   # a number as each language writes it
    s = f'{v:,.{d}f}'
    return s.replace(',', ' ').replace('.', ',').replace(' ', '.') if L == 'vi' else s

def plain_map(L):   # Prisoners of Geography: the North European Plain, Russia's open side to the west (outlines: Natural Earth; distances computed)
    t = dict(en=dict(plain='the North European Plain', mos='Moscow', sev='Sevastopol', warm='warm-water route', i1='1812 · Napoleon', i2='1941 · Germany',
                     mts=('Urals', 'Carpathians', 'Alps', 'Pyrenees', 'Caucasus'), l1='the plain (schematic)', l2='mountains', l3='invasions from the west', l4='distance (computed)',
                     f='Fig. — Russia’s open side: nothing on the plain from Poland to Moscow (coasts: Natural Earth)'),
             vi=dict(plain='Đồng bằng Bắc Âu', mos='Moskva', sev='Sevastopol', warm='đường ra biển ấm', i1='1812 · Napoléon', i2='1941 · Đức',
                     mts=('Ural', 'Carpath', 'Alps', 'Pyrénées', 'Kavkaz'), l1='đồng bằng (sơ đồ)', l2='núi', l3='xâm lược từ phía tây', l4='khoảng cách (tính)',
                     f='Hình — Sườn hở của Nga: không gì chắn từ Ba Lan tới Moskva (bờ biển: Natural Earth)'))[L]
    LON0, LON1, LAT0, LAT1, KX = -10, 64, 40.6, 70, math.cos(math.radians(52)); S = 1000 / ((LON1 - LON0) * KX)
    P = lambda lon, lat: ((lon - LON0) * KX * S, (LAT1 - lat) * S + 6); H = P(0, LAT0)[1]; pp = lambda pts: [P(*p) for p in pts]
    PLAIN = [(-1.6, 43.4), (.5, 44.6), (2.4, 46.6), (4.5, 48.6), (6.2, 50.2), (9, 50.6), (12.3, 50.7), (15.5, 50.5), (18.5, 49.8), (21, 49.5), (23.5, 49.1), (25.5, 48.5), (28, 47.6),
             (30.6, 46.4), (33, 46.2), (35.5, 46.9), (38, 46.6), (40, 45.6), (42.5, 44.6), (45.5, 44.3), (47.5, 44.6), (50, 46.3), (53, 47.3), (55.5, 49.5), (57.8, 51.2), (58.6, 54),
             (58.8, 57), (59, 60), (59.8, 63), (61.5, 66), (63.5, 68.6), (66, 69.6), (45, 69.6), (41, 66.5), (35.5, 64), (31.5, 61.5), (29.5, 60.3), (24, 59.6), (21, 57.8),
             (18.5, 55.3), (14.2, 55), (11.5, 55.4), (9.8, 57.6), (7, 56), (4, 53.8), (2.6, 51.2), (0, 50.2), (-4.8, 48.8)]
    RIDGES = {'Urals': [(58.6, 51.5), (59.3, 54), (59.4, 56.5), (59.2, 58.5), (59.6, 61), (60.3, 63), (61.5, 65.2), (63.8, 67.5), (65.5, 68.6)],
              'Carpathians': [(17.2, 48.6), (18.8, 49.4), (20.5, 49.35), (22.5, 49.1), (24.3, 48.1), (25.3, 47.3), (26, 46), (25.3, 45.5), (23.5, 45.4), (22.3, 45)],
              'Alps': [(5.8, 44.2), (6.8, 45.4), (7.6, 46), (9.5, 46.4), (11.5, 46.9), (13.5, 47.2), (15.5, 47.5)],
              'Pyrenees': [(-1.7, 43), (.5, 42.7), (2.5, 42.5)],
              'Caucasus': [(37.6, 44.7), (40, 43.6), (42.5, 43.1), (44.5, 42.6), (46.5, 41.8), (49.2, 40.7)],
              None: [(6.5, 59), (7.5, 61), (10, 62.5), (13, 64.5), (15, 66.5), (17.5, 68.3), (20, 69.2)]}
    land = land_d(P, (0, 0, 1000, H), .6, 27)
    o = [svg(round(H + 92), f'<clipPath id="pmL"><path d="{land}" clip-rule="evenodd"/></clipPath><clipPath id="pmB"><rect x="0" y="0" width="1000" height="{H:.1f}"/></clipPath>' + wipe('pmW', 0, 1000, .4, 2.2))]
    o.append(f'<g clip-path="url(#pmB)"><path d="{land}" fill-rule="evenodd" fill="{MUTED}" fill-opacity=".22" stroke="{INK}" stroke-width="1.1" stroke-opacity=".6" stroke-linejoin="round"/>')
    o.append(f'<g clip-path="url(#pmL)"><g clip-path="url(#pmW)"><path d="{path_d(pp(PLAIN))} Z" fill="{OCHRE}" fill-opacity=".42"/></g></g>')
    o.append(f'<path d="{"".join(ridge_d(pp(r)) for r in RIDGES.values())}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-opacity=".7" stroke-linejoin="round"/></g>')
    for (lon, lat, anc), name in zip(((58.2, 61, 'end'), (24.4, 46.9, 'end'), (10.5, 45.4, 'middle'), (.2, 41.05, 'middle'), (45.4, 41.05, 'end')), t['mts']):
        x, y = P(lon, lat); o.append(txt(round(x, 1), round(y + 6, 1), name, 18, MUTED, anc, 'italic'))
    x, y = P(38, 59.3); o.append(txt(round(x, 1), round(y, 1), t['plain'], 24, INK, 'middle', 'italic', ls=.5))
    # the plain's width: at Poland, the Baltic's shore to the Carpathians' crest; in Russia, the Arctic shore to the Caspian's (each shore found on the outline)
    def measure(lon, la, lb, t0, side):   # side: the distance's place, 1 right of the line, 0 above its top
        a, b = (lon, la), (lon, lb); (xa, ya), (xb, yb) = P(*a), P(*b); d = round(km(a, b), -1); g = []
        g.append(f'<path d="M{xa:.1f},{ya:.1f} L{xb:.1f},{yb:.1f}" fill="none" stroke="{INK}" stroke-width="2.2"{an(t0, .8, draw=True)}/>')
        g.append(fade(f'<path d="M{xa - 7:.1f},{ya:.1f} h14 M{xb - 7:.1f},{yb:.1f} h14" stroke="{INK}" stroke-width="2.2"/>'
                      + (txt(round(xa + 12, 1), round((ya + yb) / 2 + 8, 1), '≈ ' + num_l(d, L) + ' km', 22, INK, 'start', weight='bold') if side else txt(round(xa, 1), round(ya - 14, 1), '≈ ' + num_l(d, L) + ' km', 22, INK, 'middle', weight='bold')), t0 + .8, .4))
        return ''.join(g)
    ridge_at = lambda lon, r: next(a[1] + (b[1] - a[1]) * (lon - a[0]) / (b[0] - a[0]) for a, b in zip(r, r[1:]) if a[0] <= lon <= b[0])
    o.append(measure(19, coast_at(19, 51, 60), ridge_at(19, RIDGES['Carpathians']), 2.8, 0))
    o.append(measure(50, coast_at(50, 60, 75), coast_at(50, 55, 40), 3.8, 1))
    # two invasions along it (the routes drawn coarsely)
    for k, (pts, lab, t0, at, anc) in enumerate(((([2.35, 48.85], [8.7, 50.1], [13.4, 52.5], [21, 53.6], [23.9, 54.9], [25.3, 54.7], [30.2, 55.2], [32.05, 54.8], [35.8, 55.55], [37.2, 55.72]), t['i1'], 4.8, (31, 57.1), 'end'),
                                                 (([21, 52.2], [23.7, 52.1], [27.56, 53.9], [32.05, 54.6], [34.3, 55.1], [36.5, 55.45]), t['i2'], 5.8, (32.6, 53.3), 'start'))):
        q = pp(pts); o.append(f'<path d="{path_d(q)}" fill="none" stroke="{ACC}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"{an(t0, 2, draw=True)}/>')
        x, y = P(*at); o.append(fade(head(*q[-1], *q[-2], ACC) + txt(round(x, 1), round(y, 1), lab, 21, ACC, anc, 'italic', 'bold'), t0 + 2, .4))
    mx, my = P(37.62, 55.75); o.append(f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="6.5" fill="{INK}" stroke="{PAPER}" stroke-width="1.6"/>'); o.append(txt(round(mx + 12, 1), round(my + 6, 1), t['mos'], 22, INK, weight='bold'))
    q = pp([(33.52, 44.6), (32, 43.2), (29.6, 41.55), (29.05, 41.15)]); sx, sy = q[0]
    o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="5.5" fill="{INK}" stroke="{PAPER}" stroke-width="1.4"/>'); o.append(txt(round(sx + 11, 1), round(sy + 5, 1), t['sev'], 19, INK))
    o.append(f'<path d="{path_d(q)}" fill="none" stroke="{INK}" stroke-width="1.8"{an(8.2, .8, draw=True)}/>')
    x, y = P(29.1, 42.7); o.append(fade(head(*q[-1], *q[-2], INK, 11) + txt(round(x, 1), round(y, 1), t['warm'], 18, INK, 'end', 'italic'), 9, .4))
    o.append(f'<rect x=".5" y=".5" width="999" height="{H - 1:.1f}" fill="none" stroke="{MUTED}" stroke-width="1" opacity=".5"/>')
    legend(o, 14, H + 34, [(lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="{OCHRE}" fill-opacity=".42" stroke="{INK}" stroke-width=".8"/>', t['l1']),
                           (lambda x, y: f'<path d="{ridge_d([(x, y + 12), (x + 30, y + 12)], 10, 4)}" fill="none" stroke="{INK}" stroke-width="1.4"/>', t['l2']),
                           (lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{ACC}" stroke-width="3"/>', t['l3']),
                           (lambda x, y: f'<path d="M{x},{y + 2} v14 M{x},{y + 9} h30 M{x + 30},{y + 2} v14" stroke="{INK}" stroke-width="2" fill="none"/>', t['l4'])])
    cap(o, H + 76, t['f']); o.append('</svg>'); return ''.join(o)

def hold(L):   # Paths to Wealth: a great company kept, or sold to lock in a gain (illustrative; simulated, the runs shown are 3 of 1,000)
    t = dict(en=dict(h='kept the shares', tr='sold at +30 %, waited for a 10 % dip to buy back', v='the business’s value', y='value of 1 invested', x='years',
                     he='kept: ×{}', te='traded: ×{}', s='sell', b='buy', f='Fig. — Selling a great company to lock in a gain (illustrative)',
                     n='a business compounding 15 % a year, its price swinging round its value;', n2='the holder ended ahead in {} of 1,000 simulated runs (3 of them shown, one at a time)', a='after 20 years'),
             vi=dict(h='giữ cổ phiếu', tr='bán khi lời 30 %, chờ giảm 10 % mới mua lại', v='giá trị doanh nghiệp', y='giá trị của 1 đồng bỏ vào', x='năm',
                     he='giữ: ×{}', te='mua bán: ×{}', s='bán', b='mua', f='Hình — Bán một công ty tốt để chốt lời (minh hoạ)',
                     n='doanh nghiệp tăng giá trị 15 %/năm, giá dao động quanh giá trị;', n2='người giữ hơn ở {} trên 1.000 lần mô phỏng (hiện 3 lần, mỗi lượt một lần)', a='sau 20 năm'))[L]
    def run(seed):
        r = random.Random(seed); m = 0; V = [1.0]; P = [1.0]; g = 1.15 ** (1 / 12)
        for k in range(240): m = m * .95 + .07 * r.gauss(0, 1); V.append(V[-1] * g); P.append(V[-1] * math.exp(m))
        cash, sh, paid, sold, W, ev = 0., 1., 1., None, [1.], []
        for k in range(1, 241):
            p = P[k]
            if sh and p >= paid * 1.3: cash, sh, sold = sh * p, 0, p; ev.append((k, 's'))
            elif not sh:
                cash *= 1.04 ** (1 / 12)
                if p <= sold * .9: sh, cash, paid = cash / p, 0, p; ev.append((k, 'b'))
            W.append(sh * p + cash)
        return V, P, W, ev
    R = sorted((run(s)[1][-1] / run(s)[2][-1], s) for s in range(1000)); ahead = sum(1 for q, _ in R if q > 1)
    shown = [run(R[q][1]) for q in (250, 500, 750)]   # (the quartiles of the holder's lead: neither the best runs nor the worst)
    ymax = 5 * math.ceil(max(max(P) for _, P, _, _ in shown) / 5); X0, X1, Y0, Y1, T0, DUR = 100, 930, 450, 70, .4, 7
    px = lambda k: X0 + (X1 - X0) * k / 240; py = lambda v: Y0 - (Y0 - Y1) * v / ymax
    o = [svg(640, wipe('hdW', X0, X1, T0, DUR))]
    for v in range(5, ymax + 1, 5):
        o.append(f'<line x1="{X0}" y1="{py(v):.1f}" x2="{X1}" y2="{py(v):.1f}" stroke="{MUTED}" stroke-width="1.1" stroke-dasharray="2 6" opacity=".55"/>'); o.append(txt(X0 - 12, round(py(v) + 7, 1), f'×{v}', 20, MUTED, 'end'))
    o.append(txt(X0 - 12, Y0 + 7, '×0', 20, MUTED, 'end')); o.append(f'<path d="M{X0},{Y1 - 14} L{X0},{Y0} L{X1 + 8},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for yr in range(0, 21, 5): o.append(f'<line x1="{px(yr * 12):.1f}" y1="{Y0}" x2="{px(yr * 12):.1f}" y2="{Y0 + 7}" stroke="{INK}" stroke-width="1.5"/>'); o.append(txt(round(px(yr * 12), 1), Y0 + 30, str(yr), 20, MUTED, 'middle'))
    o.append(txt(X0 + 12, Y1 - 4, t['y'].upper(), 17, MUTED, ls=2.5)); o.append(txt(X1, Y0 + 56, t['x'] + ' →', 20, MUTED, 'end', 'italic'))
    for k, (V, P, W, ev) in enumerate(shown):
        g = [f'<g clip-path="url(#hdW)">', f'<path d="{path_d([(px(i), py(v)) for i, v in enumerate(V)])}" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-dasharray="3 5"/>',
             f'<path d="{path_d([(px(i), py(v)) for i, v in enumerate(P)])}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>',
             f'<path d="{path_d([(px(i), py(v)) for i, v in enumerate(W)])}" fill="none" stroke="{ACC}" stroke-width="2.8" stroke-linejoin="round"/></g>']
        for i, e in ev:   # each sale and each buying back, when it happens
            x, y = px(i), py(W[i]); tri = f'M{x - 7:.1f},{y - 16:.1f} h14 l-7,10 Z' if e == 's' else f'M{x - 7:.1f},{y + 16:.1f} h14 l-7,-10 Z'
            g.append(fade(f'<path d="{tri}" fill="{ACC}"/>', T0 + DUR * i / 240, .25))
        g.append(fade(txt(X0 + 26, Y1 + 40, t['a'], 20, MUTED, style='italic') + txt(X0 + 26, Y1 + 72, t['he'].format(num_l(P[-1], L, 1)), 24, INK, weight='bold')
                      + txt(X0 + 26, Y1 + 102, t['te'].format(num_l(W[-1], L, 1)), 24, ACC, weight='bold'), T0 + DUR, .4))
        o.append(alt(k, 3, ''.join(g)))
    legend(o, X0 - 60, 540, [(lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{INK}" stroke-width="2.6"/>', t['h']),
                             (lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{ACC}" stroke-width="3"/>', t['tr'])])
    legend(o, X0 - 60, 574, [(lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{MUTED}" stroke-width="1.8" stroke-dasharray="3 5"/>', t['v']),
                             (lambda x, y: f'<path d="M{x + 4},{y + 2} h14 l-7,10 Z M{x + 22},{y + 16} h14 l-7,-10 Z" fill="{ACC}"/>', t['s'] + ' / ' + t['b'])])
    cap(o, 614, t['f']); o.append(txt(500, 642, t['n'], 19, MUTED, 'middle', 'italic')); o.append(txt(500, 666, t['n2'].format(num_l(ahead, L)), 19, MUTED, 'middle', 'italic')); o.append('</svg>')
    return ''.join(o).replace('viewBox="0 0 1000 640"', 'viewBox="0 0 1000 676"', 1)

def mos(L):   # Money Masters: Graham's margin of safety (illustrative: a price swinging round a cautious estimate of value)
    t = dict(en=dict(v='a cautious estimate of value', b='buy below this: a third under the value', p='the price', z='bought here', m='margin of safety', pes='maximum pessimism',
                     y='price', x='years', f='Fig. — Graham’s margin of safety: buy only well below what it is worth (illustrative)'),
             vi=dict(v='ước tính thận trọng về giá trị', b='mua dưới mức này: thấp hơn giá trị một phần ba', p='giá', z='vùng mua', m='biên an toàn', pes='lúc bi quan nhất',
                     y='giá', x='năm', f='Hình — Biên an toàn của Graham: chỉ mua khi giá thấp hẳn dưới giá trị (minh hoạ)'))[L]
    def run(seed):   # the mood of the market: a swing of five years round a little below value (lows at years 3.5 and 8.5), with noise; the value 7 % a year
        r = random.Random(seed); n = 0; V, P = [], []
        for k in range(145):
            y = k / 12; n = n * .8 + .035 * r.gauss(0, 1); V.append(1.07 ** y); P.append(V[-1] * math.exp(-.12 + .45 * math.sin(2 * math.pi * (y + .25) / 5) + n))
        return V, P
    def spells(V, P):
        out, cur = [], None
        for k, (v, p) in enumerate(zip(V, P)):
            if p < v * 2 / 3:
                if out and k - out[-1][1] <= 4 and not cur: cur = out.pop()   # (a dip back over the line for a few months: the same spell)
                cur = cur or [k, k]; cur[1] = k
            elif cur: out.append(cur); cur = None
        return out + ([cur] if cur else [])
    seed = next(s for s in range(1, 999) if len(spells(*run(s))) == 2)   # (noise that leaves two clean spells under the line, not many short ones)
    V, P = run(seed); S = spells(V, P); X0, X1, Y0, Y1, T0, DUR = 90, 930, 440, 70, .4, 7
    ymax = .5 * math.ceil(max(P) * 1.08 / .5); px = lambda k: X0 + (X1 - X0) * k / 144; py = lambda v: Y0 - (Y0 - Y1) * v / ymax
    o = [svg(560, wipe('msW', X0, X1, T0, DUR))]
    o.append(f'<path d="M{X0},{Y1 - 14} L{X0},{Y0} L{X1 + 8},{Y0}" fill="none" stroke="{INK}" stroke-width="2"/>')
    for yr in range(0, 13, 2): o.append(f'<line x1="{px(yr * 12):.1f}" y1="{Y0}" x2="{px(yr * 12):.1f}" y2="{Y0 + 7}" stroke="{INK}" stroke-width="1.5"/>'); o.append(txt(round(px(yr * 12), 1), Y0 + 30, str(yr), 20, MUTED, 'middle'))
    o.append(txt(X0 + 12, Y1 - 4, t['y'].upper(), 17, MUTED, ls=2.5)); o.append(txt(X1, Y0 + 56, t['x'] + ' →', 20, MUTED, 'end', 'italic'))
    o.append(f'<path d="{path_d([(px(i), py(v)) for i, v in enumerate(V)])}" fill="none" stroke="{MUTED}" stroke-width="2.6"/>')
    o.append(f'<path d="{path_d([(px(i), py(v * 2 / 3)) for i, v in enumerate(V)])}" fill="none" stroke="{ACC}" stroke-width="1.6" stroke-dasharray="7 6"/>')
    zones = ''.join(f'<path d="{path_d([(px(i), py(V[i] * 2 / 3)) for i in range(a, b + 1)] + [(px(i), py(min(P[i], V[i] * 2 / 3))) for i in range(b, a - 1, -1)])} Z" fill="{ACC}" fill-opacity=".3"/>' for a, b in S)
    o.append(f'<g clip-path="url(#msW)">{zones}<path d="{path_d([(px(i), py(p)) for i, p in enumerate(P)])}" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/></g>')
    k = min(range(145), key=lambda i: P[i] / V[i]); x, yv, yp = px(k), py(V[k]), py(P[k])   # the deepest fall below value: the margin at its widest
    o.append(fade(f'<path d="M{x:.1f},{yv + 4:.1f} L{x:.1f},{yp - 4:.1f}" stroke="{INK}" stroke-width="1.6"/>' + head(x, yv + 2, x, yv + 20, INK, 10) + head(x, yp - 2, x, yp - 20, INK, 10)
                  + txt(round(x, 1), round(yv - 24, 1), t['m'], 21, INK, 'middle', weight='bold') + f'<circle cx="{x:.1f}" cy="{yp:.1f}" r="5" fill="{ACC}"/>'
                  + txt(round(x, 1), round(yp + 26, 1), t['pes'], 18, ACC, 'middle', 'italic'), T0 + DUR * k / 144, .4))
    legend(o, X0 - 50, 516, [(lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{MUTED}" stroke-width="2.6"/>', t['v']),
                             (lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{INK}" stroke-width="2.4"/>', t['p'])])
    legend(o, X0 - 50, 548, [(lambda x, y: f'<line x1="{x}" y1="{y + 9}" x2="{x + 30}" y2="{y + 9}" stroke="{ACC}" stroke-width="1.8" stroke-dasharray="7 6"/>', t['b']),
                             (lambda x, y: f'<rect x="{x}" y="{y}" width="28" height="18" fill="{ACC}" fill-opacity=".3" stroke="{ACC}" stroke-width=".8"/>', t['z'])])
    cap(o, 590, t['f']); o.append('</svg>'); return ''.join(o).replace('viewBox="0 0 1000 560"', 'viewBox="0 0 1000 604"', 1)

def lolla(L):   # Poor Charlie's Almanack: the lollapalooza effect (schematic: three tendencies pulling one way, after Munger's auction example)
    t = dict(en=dict(r=(('Social proof', 'others are bidding'), ('Consistency', 'I have already bid'), ('Deprival', 'it is about to go to someone else')),
                     tog=('Together', 'an open-outcry auction'), add='if they only added up', lol='lollapalooza', band='far above what it is worth', ax='pull on the bid (schematic)',
                     f='Fig. — The lollapalooza effect: tendencies pulling one way feed each other (after Munger)'),
             vi=dict(r=(('Hiệu ứng đám đông', 'người khác đang trả giá'), ('Nhất quán', 'mình đã trả giá rồi'), ('Sợ mất', 'nó sắp về tay người khác')),
                     tog=('Cùng lúc', 'một phiên đấu giá công khai'), add='nếu chỉ cộng lại', lol='lollapalooza', band='vượt xa giá trị thật', ax='sức kéo lên giá trả (sơ đồ)',
                     f='Hình — Hiệu ứng lollapalooza: các khuynh hướng cùng chiều nuôi nhau (theo Munger)'))[L]
    BX, BW, BH = 400, 540, 28; v = (.16, .14, .18); tog = .93; o = [svg(540, hatch('lzh', .5))]
    bx = BX + .8 * BW; o.append(f'<rect x="{bx:.1f}" y="44" width="{BW * .2:.1f}" height="400" fill="url(#lzh)"/>'); o.append(txt(round(bx + BW * .1, 1), 34, t['band'], 18, ACC, 'middle', 'italic'))
    o.append(f'<line x1="{BX}" y1="44" x2="{BX}" y2="444" stroke="{INK}" stroke-width="2"/>')
    for k, ((a, b), w) in enumerate(zip(t['r'], v)):
        y = 74 + k * 82; o.append(txt(40, y + 12, a, 23, INK, weight='bold')); o.append(txt(40, y + 40, b, 19, MUTED, style='italic'))
        o.append(f'<rect x="{BX}" y="{y}" width="{BW * w:.1f}" height="{BH}" fill="url(#lzh)" stroke="{INK}" stroke-width="1.4"{an(.4 + k * .55, .6, f"width:0:{BW * w:.1f}")}/>')
    y = 74 + 3 * 82 + 40; o.append(f'<line x1="40" y1="{y - 24}" x2="{BX + BW}" y2="{y - 24}" stroke="{MUTED}" stroke-width="1" opacity=".5"/>')
    o.append(txt(40, y + 12, t['tog'][0], 23, ACC, weight='bold')); o.append(txt(40, y + 40, t['tog'][1], 19, MUTED, style='italic'))
    sx = BX + BW * sum(v); o.append(fade(f'<line x1="{sx:.1f}" y1="{y - 12}" x2="{sx:.1f}" y2="{y + BH + 12}" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>'
                                         + txt(round(sx, 1), y + BH + 34, t['add'], 18, INK, 'middle', 'italic'), 2.3, .4))
    o.append(f'<rect x="{BX}" y="{y}" width="{BW * tog:.1f}" height="{BH}" fill="{ACC}" fill-opacity=".85" stroke="{INK}" stroke-width="1.4"{an(3, 2.2, f"width:0:{BW * tog:.1f}")}/>')
    o.append(fade(txt(round(BX + BW * tog - 12, 1), y + 21, t['lol'], 20, PAPER, 'end', 'italic', 'bold'), 5.2, .4))
    o.append(txt(BX, 470, t['ax'], 18, MUTED, style='italic')); cap(o, 520, t['f']); o.append('</svg>'); return ''.join(o)

here = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(here, '..', 'summaries', 'figs'); os.makedirs(out, exist_ok=True)
FIGS = {'8020-split': fig1, '8020-profit': fig2, 'vn-pop-now': vnpop_now, 'vn-pop-2100': vnpop_2100, 'disrupt': disrupt, 'maslow': maslow, 'compound': compound, 'disc': disc, 'light-cone': lightcone, 'lorenz': lorenz,
        'weasel': weasel, 'decoy': decoy, 'gpu': gpu, 'axes': axes_map, 'plain': plain_map, 'hold': hold, 'mos': mos, 'lolla': lolla}
for name, make in FIGS.items():
    for L in T:
        s = make(L); open(os.path.join(out, f'{name}-{L}.svg'), 'w', encoding='utf-8').write(s); print(f'{name}-{L}.svg', len(s), 'B')
