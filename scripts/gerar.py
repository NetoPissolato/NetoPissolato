#!/usr/bin/env python3
"""Gera os SVGs do perfil (tema Aizen, roxo e preto, composicao de Bleach).

Topo: a cena do trono racha e se quebra em cacos (Kyoka Suigetsu), revela outra por
baixo e se recompoe. Ficha: painel claro e escuro cortado na diagonal. Projetos:
faixas numeradas em kanji, alternando o lado. Contribuicoes: anel de um ano em volta
da lua, um traco por dia.

Os paineis fixos saem iguais toda vez (aleatoriedade com semente). O anel depende do
calendario de contribuicoes e a ficha usa o avatar atual, os dois lidos do GitHub, por
isso a Action roda este script todo dia. Sem GITHUB_TOKEN o anel e pulado e o arquivo
que ja existe fica como esta. Kanji novo aqui: rodar scripts/kanji.py.
"""
import json
import math
import os
import random
import sys
import urllib.request
from datetime import date

from tela import (APAGADO, LILAS, LINHA, MAGENTA, PRETO, SUAVE, TEXTO, USUARIO, VIOLETA, Tela, avatar, brasas, brilho,
                  cruz, imagem, largura, mascara_x, petalas, quebrar)

W = 1200
PAPEL = "#ece4f7"
TINTA = "#140b22"
TINTA_SUAVE = "#5e4d7c"
NUM = "壱弐参肆伍"


def forma(t, pts, nome="forma"):
    d = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + "Z"
    t.defs.append(f'<clipPath id="{nome}"><path d="{d}"/></clipPath>')
    return d


def faixa_forma(t, lado):
    """Pontas cortadas na diagonal; lado inverte a inclinacao."""
    h, inc = t.h, 36
    return forma(t, [(inc, 0), (W, 0), (W - inc, h), (0, h)] if lado == 0 else [(0, 0), (W - inc, 0), (W, h), (inc, h)])


def luz_na_borda(t, d, dur, atraso=0):
    t.css.append("@keyframes corre{to{stroke-dashoffset:-100}}")
    t.add(f'<path d="{d}" fill="none" stroke="{LILAS}" stroke-width="2" pathLength="100" stroke-dasharray="7 93" '
          f'style="animation:corre {dur}s linear -{atraso}s infinite"/>')


def grad_num(t):
    t.defs.append(f'<linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/>'
                  f'<stop offset=".45" stop-color="{MAGENTA}"/><stop offset="1" stop-color="{VIOLETA}" stop-opacity=".5"/></linearGradient>')
    t.css.append("@keyframes resp{0%,100%{opacity:.7}50%{opacity:1}}")


# ---------------------------------------------------------------- topo: o espelho quebra
CICLO = 12  # segundos: inteiro, racha, quebra, mostra o que tem por baixo, recompoe
QUEBRA = 44  # % do ciclo


def cabecalho():
    rnd = random.Random(11)
    H = 560
    t = Tela(W, H, "José Pissolato, dev full-stack",
             "Aizen no trono em roxo e preto. A cena racha e se quebra em cacos como vidro, revelando por baixo o olhar "
             "com a cruz de luz, e depois se recompõe. Ao lado, o nome José Pissolato e os kanji de Kyoka Suigetsu.")
    g = QUEBRA
    P = (830, 225)  # onde o espelho racha: o rosto
    e2, x2, y2 = 1.36, 286, -40  # olhar.webp: 736x414
    d = forma(t, [(0, 0), (W, 0), (W, H - 34), (0, H)])
    brilho(t, "mag", MAGENTA)
    t.defs.append(
        f'<image id="cena" href="{imagem("trono.webp")}" x="-66" y="0" width="{1199 * 1.4:.0f}" height="{H}"/>'
        f'<linearGradient id="esq" x1="0" y1="0" x2="1" y2="0"><stop offset=".3" stop-color="{PRETO}"/>'
        f'<stop offset=".6" stop-color="{PRETO}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="pe" x1="0" y1="0" x2="0" y2="1"><stop offset=".62" stop-color="{PRETO}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{PRETO}" stop-opacity=".9"/></linearGradient>'
        f'<linearGradient id="kg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>'
        f'<linearGradient id="nomeg" x1="0" y1="0" x2="0" y2="1"><stop offset=".25" stop-color="#fff"/><stop offset="1" stop-color="{LILAS}"/></linearGradient>')
    t.css.append(
        ".caco{transform-box:view-box}"
        f"@keyframes inteira{{0%,{g}%{{opacity:1}}{g + .5}%,95.5%{{opacity:0}}96%,100%{{opacity:1}}}}"
        f".inteira{{animation:inteira {CICLO}s steps(1,end) infinite}}"
        f"@keyframes aresta{{0%,{g - 6}%{{opacity:0}}{g - 4}%{{opacity:1}}86%{{opacity:.9}}96%,100%{{opacity:0}}}}"
        f".aresta{{opacity:0;animation:aresta {CICLO}s linear infinite}}"
        f"@keyframes clarao{{0%,{g - 1}%{{opacity:0}}{g}%{{opacity:.35}}{g + 5}%,100%{{opacity:0}}}}"
        f".f{{opacity:0;animation:clarao {CICLO}s ease-out infinite}}"
        "@keyframes arde{0%,100%{opacity:.3;transform:scale(.85)}45%{opacity:.9;transform:scale(1.1)}70%{opacity:1;transform:scale(1.04)}}"
        ".a{transform-box:fill-box;transform-origin:center;mix-blend-mode:screen;animation:arde 4.5s ease-in-out infinite}"
        f"@keyframes cheio{{0%,{g}%{{opacity:0}}{g + 4}%,84%{{opacity:1}}94%,100%{{opacity:0}}}}"
        f".cheio{{opacity:0;animation:cheio {CICLO}s ease-in-out infinite}}"
        "@keyframes grava{0%,100%{opacity:.45}50%{opacity:1}}")
    t.add('<g clip-path="url(#forma)">', f'<rect width="{W}" height="{H}" fill="{PRETO}"/>')

    # o que esta por baixo da ilusao
    t.add(f'<image href="{imagem("olhar.webp")}" x="{x2}" y="{y2}" width="{736 * e2:.0f}" height="{414 * e2:.0f}"/>')
    for cx, cy, rx, ry, atraso in [(583, 305, 200, 64, 0), (583, 305, 50, 180, 0), (290, 290, 140, 140, 2)]:
        t.add(f'<ellipse class="a" style="animation-delay:-{atraso}s" cx="{x2 + cx * e2:.0f}" cy="{y2 + cy * e2:.0f}" '
              f'rx="{rx}" ry="{ry}" fill="url(#mag)"/>')

    # a cena inteira cobre as emendas dos cacos enquanto nada quebrou
    t.add('<use class="inteira" href="#cena"/>')
    angs = [i * 30 + rnd.uniform(-10, 10) for i in range(12)]
    raios = [0, 100, 225, 400, 1000]
    pts = [[P] * 12]
    for k in range(1, 5):
        linha = []
        for a in angs:
            r = raios[k] * (1 + (rnd.uniform(-.16, .16) if k < 4 else 0))
            linha.append((P[0] + r * math.cos(math.radians(a)), P[1] + r * math.sin(math.radians(a))))
        pts.append(linha)
    n = 0
    for k in range(4):
        for j in range(12):
            q = [pts[k][j], pts[k][(j + 1) % 12], pts[k + 1][(j + 1) % 12], pts[k + 1][j]]
            cx = min(max(sum(p[0] for p in q) / 4, 0), W)
            cy = min(max(sum(p[1] for p in q) / 4, 0), H)
            dx, dy = cx - P[0], cy - P[1]
            dist = math.hypot(dx, dy) or 1
            voo = (70 + 80 * k) * rnd.uniform(.8, 1.3)
            tx, ty = dx / dist * voo, dy / dist * voo + 40 * k  # os de fora caem mais
            rot = rnd.uniform(-28, 28) * (1.5 - k * .3)
            ini = g + k * 1.5 + rnd.uniform(0, 1)
            caminho = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in q) + "Z"
            t.defs.append(f'<clipPath id="c{n}"><path d="{caminho}"/></clipPath>')
            t.css.append(f"@keyframes c{n}{{0%,{ini:.1f}%{{transform:none;opacity:1}}{ini + 16:.1f}%,84%"
                         f"{{transform:translate({tx:.0f}px,{ty:.0f}px) rotate({rot:.0f}deg);opacity:0}}96%,100%{{transform:none;opacity:1}}}}")
            t.add(f'<g class="caco" style="transform-origin:{cx:.0f}px {cy:.0f}px;animation:c{n} {CICLO}s cubic-bezier(.3,.7,.4,1) infinite">'
                  f'<g clip-path="url(#c{n})"><use href="#cena"/></g>'
                  f'<path class="aresta" d="{caminho}" fill="none" stroke="#f3e6ff" stroke-width="1.3"/></g>')
            n += 1

    t.add(f'<rect width="{W}" height="{H}" fill="url(#esq)"/>', f'<rect width="{W}" height="{H}" fill="url(#pe)"/>',
          f'<rect class="f clarao" width="{W}" height="{H}" fill="{LILAS}"/>')
    brasas(t, rnd, 12, 700, 1180)

    # kanji em coluna, como titulo de capitulo
    t.add(f'<path d="M122 96V470" stroke="{LILAS}" stroke-opacity=".35"/>')
    for i, k in enumerate("鏡花水月"):
        t.txt(76, 150 + i * 92, k, 64, "kanji", "url(#kg)", anchor="middle",
              extra=f'style="animation:grava 5s ease-in-out {i * .6 - 5:.1f}s infinite"')

    t.txt(160, 96, "DEV FULL-STACK · BRASIL", 15, "forte", LILAS, ls=5)
    t.txt(158, 190, "JOSÉ", 46, "corte", TEXTO, ls=20)
    tam = min(100, 640 / largura("PISSOLATO", 1, "corte", 0))
    t.add(t.t(152, 296, "PISSOLATO", round(tam), "corte", "none", extra=f'stroke="{TEXTO}" stroke-width="1.6"'),
          '<g class="cheio">' + t.t(152, 296, "PISSOLATO", round(tam), "corte", "url(#nomeg)") + '</g>')
    t.add(f'<path d="M158 322H600L590 326H158Z" fill="{MAGENTA}"/>')
    t.txt(158, 358, "desktop · web · bots · tempo real · IA", 18, "mono", SUAVE)
    t.txt(158, 432, "o que você vê na tela", 23, "leve", TEXTO)
    t.txt(158, 464, "é só o que eu deixei você ver.", 23, "leve", LILAS)
    petalas(t, rnd, 18, 200, 1400)
    t.add('</g>')
    luz_na_borda(t, d, 10)
    return t


# ---------------------------------------------------------------- ficha: registro e habilidades
HABILIDADES = [("BACKEND", "Python / FastAPI", .95), ("BOTS", "automação", .9), ("DESKTOP", "Electron / C++", .85),
               ("TEMPO REAL", "WebRTC / LiveKit", .84), ("FRONT", "React / Next.js", .8), ("IA", "MCP / agentes", .78)]


def ficha(foto):
    rnd = random.Random(1998)
    H = 340
    D0, D1 = 700, 610  # a diagonal que separa o claro do escuro: x no topo e embaixo
    t = Tela(W, H, "Registro e habilidades",
             "À esquerda, em papel claro: José I. Pissolato Neto, dev full-stack, quinta divisão, no GitHub desde 20/05/2019, "
             "Brasil, ativo. À direita, no escuro, as habilidades em barras: backend, bots, desktop, tempo real, front e IA.")
    quadro = "M60 60H230V252L206 280H60Z"
    papel = f"M0 0H{D0}L{D1} {H}H0Z"
    t.defs.append(
        f'<clipPath id="papel"><path d="{papel}"/></clipPath><clipPath id="foto"><path d="{quadro}"/></clipPath>'
        '<filter id="duo" color-interpolation-filters="sRGB"><feColorMatrix values=".3 .59 .11 0 0 .3 .59 .11 0 0 .3 .59 .11 0 0 0 0 0 1 0"/>'
        '<feComponentTransfer><feFuncR type="table" tableValues=".05 .55 .98"/><feFuncG type="table" tableValues=".02 .28 .9"/>'
        '<feFuncB type="table" tableValues=".1 .85 1"/></feComponentTransfer></filter>'
        f'<linearGradient id="bar"><stop offset="0" stop-color="{VIOLETA}"/><stop offset="1" stop-color="{MAGENTA}"/></linearGradient>')
    t.css.append(
        "@keyframes barra{0%{transform:scaleX(0);opacity:1}16%,94%{transform:scaleX(1);opacity:1}100%{transform:scaleX(1);opacity:0}}"
        ".barra{transform-box:fill-box;transform-origin:0 50%;animation:barra 8s cubic-bezier(.2,.8,.2,1) infinite}"
        "@keyframes ponta{0%,14%{opacity:0}18%,94%{opacity:1}100%{opacity:0}}.ponta{opacity:0;animation:ponta 8s linear infinite}"
        "@keyframes risco{0%{stroke-dashoffset:22}25%,100%{stroke-dashoffset:-100}}"
        "@keyframes vivo{50%{opacity:.25}}.vivo{animation:vivo 2.2s ease-in-out infinite}"
        "@keyframes varre{0%{transform:translateY(-60px)}60%,100%{transform:translateY(240px)}}")
    t.add(f'<rect width="{W}" height="{H}" fill="{PRETO}"/>', f'<path d="{papel}" fill="{PAPEL}"/>')
    t.add('<g clip-path="url(#papel)">' + t.t(520, 318, "五", 300, "kanji", VIOLETA, anchor="middle", extra='opacity=".09"') + '</g>')

    # registro, no claro
    t.add('<g clip-path="url(#foto)">', f'<rect x="60" y="60" width="170" height="220" fill="{TINTA}"/>')
    if foto:
        t.add(f'<image href="{foto}" x="35" y="60" width="220" height="220" preserveAspectRatio="xMidYMid slice" filter="url(#duo)"/>')
    else:
        t.txt(145, 220, "五", 110, "kanji", VIOLETA, anchor="middle")
    t.add(f'<rect style="animation:varre 5s ease-in-out infinite" x="60" y="60" width="170" height="50" fill="{LILAS}" opacity=".25"/></g>',
          f'<path d="{quadro}" fill="none" stroke="{TINTA}" stroke-width="2"/>')
    x = 262
    t.txt(x, 80, "五番隊", 18, "kanji", VIOLETA, ls=4)
    t.txt(x + 74, 79, "REGISTRO", 13, "forte", TINTA_SUAVE, ls=4)
    nome = "José I. Pissolato Neto"
    lim = D0 + (D1 - D0) * 128 / H - 24 - x
    t.txt(x, 128, nome, min(30, round(lim / largura(nome, 1, "corte"))), "corte", TINTA)
    for cx, cy, rot, val in [(x, 178, "CLASSE", "Dev full-stack"), (x + 190, 178, "DESDE", "20.05.2019"), (x, 236, "ORIGEM", "Brasil")]:
        t.txt(cx, cy, rot, 12, "forte", TINTA_SUAVE, ls=3)
        t.txt(cx, cy + 25, val, 19, "forte", TINTA)
    t.txt(x + 190, 236, "ESTADO", 12, "forte", TINTA_SUAVE, ls=3)
    t.add(f'<path class="vivo" d="{cruz(x + 197, 254, 8, 10, 2)}" fill="{MAGENTA}"/>')
    t.txt(x + 214, 261, "ativo", 19, "forte", TINTA)
    bx = 60
    while bx < 228:
        w = rnd.choice([1, 1, 2, 3])
        t.add(f'<rect x="{bx}" y="294" width="{w}" height="22" fill="{TINTA}" opacity=".8"/>')
        bx += w + rnd.choice([1, 2, 2, 3])
    t.txt(x, 312, "github.com/NetoPissolato", 13, "mono", TINTA_SUAVE)

    # o corte
    t.add(f'<path d="M{D0} 0L{D1} {H}" stroke="{MAGENTA}" stroke-width="3"/>',
          f'<path d="M{D0} 0L{D1} {H}" stroke="#fff" stroke-width="3" pathLength="100" stroke-dasharray="22 78" '
          'style="animation:risco 5s cubic-bezier(.6,0,.3,1) infinite"/>')

    # habilidades, no escuro
    x = 740
    t.txt(x, 70, "HABILIDADES", 26, "corte", TEXTO, ls=5)
    t.txt(x + largura("HABILIDADES", 26, "corte", 5) + 12, 69, "霊圧", 22, "kanji", LILAS, ls=3)
    b0, b1 = 910, 1140
    for i, (nome, det, v) in enumerate(HABILIDADES):
        y = 116 + i * 38
        t.txt(x, y, nome, 14, "forte", LILAS if i == 0 else TEXTO, ls=1)
        t.txt(x, y + 16, det, 12, "mono", SUAVE)
        fim = round(b0 + (b1 - b0) * v)
        atraso = f'style="animation-delay:{i * .15:.2f}s"'
        t.add(f'<rect x="{b0}" y="{y - 3}" width="{b1 - b0}" height="2" fill="{LINHA}"/>',
              f'<rect class="barra" {atraso} x="{b0}" y="{y - 5}" width="{fim - b0}" height="6" fill="url(#bar)"/>',
              f'<path class="ponta" {atraso} d="{cruz(fim, y - 2, 9, 9, 1.8)}" fill="#fff"/>')
    return t


# ---------------------------------------------------------------- projetos
def asa():
    """Meia borboleta da marca AIZEN (metade esquerda), nas cores daqui."""
    return (f'<path d="M234 240Q144 190 62 100Q98 180 102 262L232 258Z" fill="{VIOLETA}"/>'
            '<path d="M234 240Q144 190 62 100L168 262L232 258Z" fill="#b58aff"/>'
            '<path d="M232 272Q172 266 118 294Q158 352 170 434L236 294Z" fill="#5a22c9"/>'
            f'<path d="M232 272Q172 266 118 294L206 352L236 294Z" fill="{VIOLETA}"/>')


def destaque():
    rnd = random.Random(2)
    H = 340
    t = Tela(W, H, "Projeto 1: AIZEN",
             "Projeto em destaque, número um. AIZEN: sua turma numa sala só, com call, salas 3D com telão pra assistir junto "
             "e jogos com os amigos. TypeScript, React, Three.js, LiveKit e C++.")
    e, ix, iy = 1.1, 470, -50  # olhar.webp: 736x414
    d = faixa_forma(t, 0)
    mascara_x(t, "some", 500, 760)
    brilho(t, "mag", MAGENTA)
    grad_num(t)
    t.defs.append(f'<linearGradient id="nome" x1="0" y1="0" x2="0" y2="1"><stop offset=".3" stop-color="#fff"/><stop offset="1" stop-color="{LILAS}"/></linearGradient>')
    t.css.append("@keyframes arde{0%,100%{opacity:.25;transform:scale(.85)}45%{opacity:.85;transform:scale(1.1)}70%{opacity:.95;transform:scale(1.05)}}"
                 ".a{transform-box:fill-box;transform-origin:center;mix-blend-mode:screen;animation:arde 4.5s ease-in-out infinite}"
                 "@keyframes asa{0%,100%{transform:scaleX(1)}50%{transform:scaleX(.72)}}.asa{transform-origin:256px 0;animation:asa 3.6s ease-in-out infinite}"
                 "@keyframes zoom{0%,100%{transform:scale(1)}50%{transform:scale(1.04)}}"
                 ".z{transform-box:fill-box;transform-origin:60% 50%;animation:zoom 12s ease-in-out infinite}")
    t.add('<g clip-path="url(#forma)">', f'<rect width="{W}" height="{H}" fill="{PRETO}"/>',
          f'<g mask="url(#some)"><image class="z" href="{imagem("olhar.webp")}" x="{ix}" y="{iy}" width="{736 * e:.0f}" height="{414 * e:.0f}"/></g>')
    for cx, cy, rx, ry, atraso in [(583, 305, 190, 60, 0), (583, 305, 46, 170, 0), (290, 290, 130, 130, 2)]:
        t.add(f'<ellipse class="a" style="animation-delay:-{atraso}s" cx="{ix + cx * e:.0f}" cy="{iy + cy * e:.0f}" '
              f'rx="{rx}" ry="{ry}" fill="url(#mag)"/>')
    brasas(t, rnd, 18, 620, 1190)
    t.txt(126, 236, NUM[0], 150, "kanji", "url(#n)", anchor="middle", extra='style="animation:resp 5s ease-in-out infinite"')
    t.add(f'<path d="M232 50V290" stroke="{LINHA}" stroke-width="2"/>')
    x = 268
    t.txt(x, 72, "PROJETO EM DESTAQUE", 14, "forte", LILAS, ls=4)
    t.add(f'<g transform="translate({x - 8} 84) scale(.17)"><g class="asa">{asa()}<g transform="translate(512 0) scale(-1 1)">{asa()}</g></g>'
          f'<path d="M250 242C242 208 226 182 204 164M262 242C270 208 286 182 308 164" fill="none" stroke="{LILAS}" stroke-width="8" stroke-linecap="round"/>'
          f'<path d="M256 286C263 306 263 338 256 362C249 338 249 306 256 286Z" fill="{LILAS}"/><circle cx="256" cy="264" r="19" fill="#fff"/></g>')
    t.txt(x + 92, 160, "AIZEN", 80, "corte", "url(#nome)", ls=4)
    for i, l in enumerate(quebrar("Sua turma numa sala só: call, salas 3D com telão e jogos com os amigos.", 19, 480)):
        t.txt(x, 206 + i * 28, l, 19, "mono", "#d9cdea")
    t.txt(x, 270, "TypeScript · React · Three.js · LiveKit · C++", 15, "mono", LILAS)
    t.add(f'<path d="M{x} 288H{x + 240}V314L{x + 228} 326H{x}Z" fill="{VIOLETA}" fill-opacity=".3" stroke="{LILAS}" stroke-width="1.5"/>')
    t.txt(x + 120, 313, "aizenlive.online →", 16, "forte", "#fff", anchor="middle")
    t.add('</g>')
    luz_na_borda(t, d, 9)
    return t


def faixa(i, lado, nome, kanji, texto, pilha, estado, link=False):
    rnd = random.Random(30 + i)
    H = 200
    t = Tela(W, H, f"Projeto {i + 1}: {nome}", f"{texto} {pilha.replace(' · ', ', ')}. {estado}.")
    d = faixa_forma(t, lado)
    grad_num(t)
    a, b = ("0", "1") if lado == 0 else ("1", "0")
    t.defs.append(f'<linearGradient id="f" x1="{a}" y1="0" x2="{b}" y2="0"><stop offset="0" stop-color="#180d2b"/><stop offset=".7" stop-color="{PRETO}"/></linearGradient>'
                  '<linearGradient id="l"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
                  f'<stop offset=".5" stop-color="{LILAS}" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
    ida = (-300, 1500) if lado == 0 else (1500, -300)
    t.css.append(f"@keyframes lam{{0%{{transform:translateX({ida[0]}px)}}35%,100%{{transform:translateX({ida[1]}px)}}}}.lam{{transform:translateX({ida[0]}px)}}"
                 "@keyframes vivo{50%{opacity:.25}}.vivo{animation:vivo 2.2s ease-in-out infinite}"
                 "@keyframes desce{0%{stroke-dashoffset:30}40%,100%{stroke-dashoffset:-100}}")
    t.add('<g clip-path="url(#forma)">', f'<rect width="{W}" height="{H}" fill="url(#f)"/>')
    t.txt(W - 190 if lado == 0 else 190, 182, kanji, 180, "kanji", VIOLETA, anchor="middle", extra='opacity=".12"')
    t.add(f'<g class="lam" style="animation:lam 9s ease-in -{rnd.uniform(0, 9):.1f}s infinite"><path d="M60 0H140L20 200H-60Z" fill="url(#l)"/></g>')
    t.txt(126 if lado == 0 else W - 126, 150, NUM[i], 120, "kanji", "url(#n)", anchor="middle",
          extra=f'style="animation:resp 5s ease-in-out -{i}s infinite"')
    lx = 232 if lado == 0 else W - 232
    t.add(f'<path d="M{lx} 40V160" stroke="{LINHA}" stroke-width="2"/>',
          f'<path d="M{lx} 40V160" stroke="{MAGENTA}" stroke-width="2" pathLength="100" stroke-dasharray="30 70" '
          f'style="animation:desce 4s ease-in-out -{i * .7:.1f}s infinite"/>')
    tx = 268 if lado == 0 else W - 268
    anc = None if lado == 0 else "end"
    t.txt(tx, 74, nome, 38, "corte", TEXTO, anchor=anc, ls=1)
    for j, l in enumerate(quebrar(texto, 17, 620)):
        t.txt(tx, 108 + j * 24, l, 17, "mono", "#d0c2e4", anchor=anc)
    t.txt(tx, 168, pilha, 14, "mono", LILAS, anchor=anc)
    f, cor = ("forte", "#fff") if link else ("mono", SUAVE)
    larg = largura(estado, 15, f)
    ex, cx = (W - 90, W - 90 - larg - 16) if lado == 0 else (90, 76)
    t.add(f'<path class="vivo" d="{cruz(round(cx), 163, 8, 10, 2)}" fill="{MAGENTA}"/>')
    t.txt(ex, 168, estado, 15, f, cor, anchor="end" if lado == 0 else None)
    t.add('</g>')
    luz_na_borda(t, d, 9, i * 2)
    return t


# ---------------------------------------------------------------- anel de contribuicoes
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def contribuicoes():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = {"query": "query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
                  "totalContributions weeks{contributionDays{date contributionCount}}}}}}",
         "variables": {"u": USUARIO}}
    req = urllib.request.Request("https://api.github.com/graphql", data=json.dumps(q).encode(),
                                 headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "perfil-svg"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [(date.fromisoformat(x["date"]), x["contributionCount"])
                                       for w in cal["weeks"] for x in w["contributionDays"]]


def sequencias(dias):
    ate = dias[:-1] if dias and dias[-1][1] == 0 else dias  # hoje ainda sem commit nao quebra a sequencia
    atual = 0
    for _, c in reversed(ate):
        if not c:
            break
        atual += 1
    recorde = corrida = 0
    for _, c in dias:
        corrida = corrida + 1 if c else 0
        recorde = max(recorde, corrida)
    return atual, recorde


def anel(total, dias):
    rnd = random.Random(7)
    atual, recorde = sequencias(dias)
    melhor = max(dias, key=lambda d: d[1])
    H = 560
    C = (860, 276)
    R0, RD = 148, 252  # onde os tracos nascem; o anel pontilhado de fora
    t = Tela(W, H, "Reiatsu: contribuições do último ano",
             f"Anel de um ano em volta da lua cheia com a cerejeira roxa, um traço por dia a partir do topo, em sentido horário. "
             f"{total} contribuições no último ano, sequência atual de {atual} dias, recorde de {recorde}.")
    d = forma(t, [(0, 0), (W, 0), (W, H), (0, H - 34)])
    e = 1.6
    ix, iy = C[0] - 305 * e, C[1] - 150 * e  # lua.webp: 736x414, lua em (305, 150)
    a0 = math.radians(-40)
    p0 = (C[0] + (RD - 6) * math.cos(a0), C[1] + (RD - 6) * math.sin(a0))
    p1 = (C[0] + RD - 6, C[1])
    t.defs.append(
        f'<clipPath id="lua"><circle cx="{C[0]}" cy="{C[1]}" r="128"/></clipPath>'
        f'<radialGradient id="borda" cx="{C[0]}" cy="{C[1]}" r="128" gradientUnits="userSpaceOnUse"><stop offset=".72" stop-color="{PRETO}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{PRETO}" stop-opacity=".85"/></radialGradient>'
        f'<radialGradient id="raio" cx="{C[0]}" cy="{C[1]}" r="{RD}" gradientUnits="userSpaceOnUse"><stop offset=".58" stop-color="{VIOLETA}"/>'
        f'<stop offset=".82" stop-color="{MAGENTA}"/><stop offset="1" stop-color="#fff"/></radialGradient>'
        f'<linearGradient id="cunha" gradientUnits="userSpaceOnUse" x1="{p0[0]:.0f}" y1="{p0[1]:.0f}" x2="{p1[0]:.0f}" y2="{p1[1]:.0f}">'
        f'<stop offset="0" stop-color="{MAGENTA}" stop-opacity="0"/><stop offset="1" stop-color="{MAGENTA}" stop-opacity=".22"/></linearGradient>'
        f'<linearGradient id="noite" x1="0" y1="0" x2="1" y2="0"><stop offset=".3" stop-color="{PRETO}"/><stop offset="1" stop-color="#0c0a22"/></linearGradient>')
    o = f"transform-box:view-box;transform-origin:{C[0]}px {C[1]}px"
    t.css.append(f"@keyframes gira{{to{{transform:rotate(360deg)}}}}.gira{{{o};animation:gira 90s linear infinite}}"
                 f".varre{{{o};mix-blend-mode:screen;animation:gira 7s linear infinite}}"
                 "@keyframes brilha{0%,100%{opacity:.55}50%{opacity:1}}.t{animation:brilha 2.4s ease-in-out infinite}"
                 "@keyframes zoom{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}"
                 f".z{{{o};animation:zoom 14s ease-in-out infinite}}")
    t.add('<g clip-path="url(#forma)">', f'<rect width="{W}" height="{H}" fill="url(#noite)"/>',
          f'<g clip-path="url(#lua)"><image class="z" href="{imagem("lua.webp")}" x="{ix:.0f}" y="{iy:.0f}" width="{736 * e:.0f}" height="{414 * e:.0f}"/>'
          f'<circle cx="{C[0]}" cy="{C[1]}" r="128" fill="url(#borda)"/></g>',
          f'<circle cx="{C[0]}" cy="{C[1]}" r="139" fill="none" stroke="{LILAS}" stroke-opacity=".4"/>',
          f'<circle class="gira" cx="{C[0]}" cy="{C[1]}" r="{RD}" fill="none" stroke="{LILAS}" stroke-opacity=".35" stroke-dasharray="2 7"/>',
          f'<path class="varre" d="M{C[0]} {C[1]}L{p0[0]:.1f} {p0[1]:.1f}A{RD - 6} {RD - 6} 0 0 1 {p1[0]:.1f} {p1[1]:.1f}Z" fill="url(#cunha)"/>')

    n = len(dias)
    maximo = max(1, melhor[1])
    vazios, cheios = [], []
    for i, (dia, c) in enumerate(dias):
        a = math.radians(-90 + 360 * i / n)
        cs, sn = math.cos(a), math.sin(a)
        fim = R0 + (14 + 82 * math.sqrt(c / maximo) if c else 6)
        trecho = f"M{C[0] + R0 * cs:.1f} {C[1] + R0 * sn:.1f}L{C[0] + fim * cs:.1f} {C[1] + fim * sn:.1f}"
        (cheios if c else vazios).append(trecho)
        if dia.day == 1:
            t.txt(C[0] + 266 * cs, C[1] + 266 * sn + 5, MESES[dia.month - 1], 13, "mono", APAGADO, anchor="middle")
    t.add(f'<path d="{"".join(vazios)}" stroke="#4a3570" stroke-width="2"/>')
    for trecho in cheios:
        t.add(f'<path class="t" style="animation-delay:-{rnd.uniform(0, 2.4):.1f}s" d="{trecho}" stroke="url(#raio)" '
              f'stroke-width="2.6" stroke-linecap="round"/>')

    x = 70
    t.txt(x, 110, "REIATSU", 30, "corte", TEXTO, ls=6)
    t.txt(x + largura("REIATSU", 30, "corte", 6) + 10, 109, "霊圧", 24, "kanji", LILAS, ls=3)
    num = str(total)
    t.txt(x - 4, 268, num, 130, "corte", "#fff")
    xt = x + largura(num, 130, "corte") + 18
    t.txt(xt, 222, "contribuição" if total == 1 else "contribuições", 20, "mono", TEXTO)
    t.txt(xt, 250, "no último ano", 20, "mono", SUAVE)
    plural = lambda v: f"{v} dia" if v == 1 else f"{v} dias"
    for j, l in enumerate([f"sequência atual: {plural(atual)}", f"recorde: {plural(recorde)}",
                           f"melhor dia: {melhor[1]}, em {melhor[0]:%d/%m}"]):
        t.txt(x, 322 + j * 28, l, 16, "mono", SUAVE)
    t.txt(x, 470, "um traço por dia, do topo em sentido horário", 13, "mono", APAGADO)
    petalas(t, rnd, 22, 300, 1400)
    t.add('</g>')
    luz_na_borda(t, d, 11)
    return t


# ---------------------------------------------------------------- rodape
def rodape():
    rnd = random.Random(9)
    H = 250
    t = Tela(W, H, "Valeu pela visita!",
             "O olhar do Aizen numa faixa estreita que fecha e abre, e o kanji de fim. "
             "Desde quando você achou que isso era só um README? Se curtiu algum projeto, deixa uma estrela.")
    d = forma(t, [(0, 34), (W, 0), (W, H), (0, H)])
    e, ix = 1.45, 80
    iy = H / 2 - 186 * e  # olho do trono.webp em y=186
    fecha = H / 2 - 26
    mascara_x(t, "some", 420, 760)
    t.css.append(f"@keyframes pc{{0%,91%,100%{{transform:translateY(-{fecha}px)}}94%,95%{{transform:translateY(0)}}}}"
                 f"@keyframes pb{{0%,91%,100%{{transform:translateY({fecha}px)}}94%,95%{{transform:translateY(0)}}}}"
                 f".pc{{transform:translateY(-{fecha}px);animation:pc 8s ease-in-out infinite}}"
                 f".pb{{transform:translateY({fecha}px);animation:pb 8s ease-in-out infinite}}")
    t.add('<g clip-path="url(#forma)">', f'<rect width="{W}" height="{H}" fill="{PRETO}"/>',
          f'<g mask="url(#some)"><image href="{imagem("trono.webp")}" x="{ix}" y="{iy:.0f}" width="{1199 * e:.0f}" height="{400 * e:.0f}"/></g>',
          f'<rect class="pc" width="{W}" height="{H / 2}" fill="{PRETO}"/><rect class="pb" y="{H / 2}" width="{W}" height="{H / 2}" fill="{PRETO}"/>')
    t.add(t.t(1110, 196, "完", 120, "kanji", "none", anchor="middle", extra=f'stroke="{LILAS}" stroke-width="1.5"'))
    t.txt(70, 110, "Desde quando você achou", 31, "corte", "#fff")
    t.txt(70, 150, "que isso era só um README?", 31, "corte", LILAS)
    t.txt(70, 198, "se curtiu algum projeto, deixa uma estrela", 17, "mono", SUAVE)
    petalas(t, rnd, 12, 100, 1380)
    t.add('</g>')
    luz_na_borda(t, d, 9, 3)
    return t


def main():
    print("gerando:")
    cabecalho().salvar("cabecalho.svg")
    ficha(avatar()).salvar("ficha.svg")
    destaque().salvar("aizen.svg")
    faixa(1, 1, "AizenIA", "記", "Memória de código persistente pra agentes de IA: sabe onde cada coisa está no projeto.",
          "Node.js · MCP · tree-sitter · SQLite", "em uso todo dia").salvar("aizenia.svg")
    faixa(2, 0, "AizenLive", "映", "Plugin do OBS: multistream, chats juntos, alertas e painel pra equipe.",
          "C++ · Python · FastAPI · React", "em breve").salvar("aizenlive.svg")
    faixa(3, 1, "ERP de concessionária", "車", "Gestão completa da loja: API, painel web e site.",
          "FastAPI · Next.js · PostgreSQL · Docker", "ver o código →", True).salvar("erp.svg")
    faixa(4, 0, "Spacercord", "音", "Compartilhe a tela escolhendo quais programas levam áudio junto.",
          "Electron · C++ · WebRTC · LiveKit", "baixar a última versão →", True).salvar("spacercord.svg")
    rodape().salvar("rodape.svg")
    dados = contribuicoes()
    if dados is None:
        print("  anel.svg  pulado (sem GITHUB_TOKEN)")
    else:
        anel(*dados).salvar("anel.svg")


if __name__ == "__main__":
    sys.exit(main())
