"""Base dos paineis: paleta, fontes embutidas e os efeitos que se repetem.

Fontes (SIL OFL, ver fontes/): Shippori Mincho nos titulos e kanji, subconjunto da
Cascadia Mono no resto. Cada SVG embute so os caracteres que usa. Kanji novo:
refazer o recorte fontes/shippori-kanji-800.woff2.
Imagens: scripts/imagens, embutidas em base64 (SVG em <img> nao busca nada de fora).
Brilho e sempre gradiente, nunca blur: blur animado pesa no navegador de quem visita.
"""
import base64
import io
import math
import os
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"
FONTES = AQUI / "fontes"
IMAGENS = AQUI / "imagens"
USUARIO = os.environ.get("PERFIL", "NetoPissolato")

# Paleta tirada das imagens: preto arroxeado, violeta do trono, magenta da cruz, lilas da cerejeira.
PRETO = "#07050c"
NOITE = "#0d0917"
LINHA = "#33244f"
VIOLETA = "#8b4dff"
MAGENTA = "#d94bff"
LILAS = "#cfa8ff"
TEXTO = "#f5effc"
SUAVE = "#b3a3cc"
APAGADO = "#8877a6"
NEUTRO = "#8a63d8"  # legivel em tema claro e escuro

ARQ = {"mono": "huntermono-400", "forte": "huntermono-700", "corte": "shippori-latin-800", "kanji": "shippori-kanji-800", "leve": "shippori-latin-400"}


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_fontes = {}


def fonte(f):
    if f not in _fontes:
        from fontTools.ttLib import TTFont
        t = TTFont(FONTES / f"{ARQ[f]}.woff2")
        _fontes[f] = (t.getBestCmap(), t["hmtx"].metrics, t["head"].unitsPerEm)
    return _fontes[f]


def largura(texto, tam, f="mono", ls=0):
    cmap, met, upm = fonte(f)
    return sum(met[cmap[ord(c)]][0] for c in texto) / upm * tam + ls * len(texto)


def quebrar(texto, tam, maximo, f="mono"):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = f"{atual} {palavra}".strip()
        if largura(teste, tam, f) > maximo and atual:
            linhas.append(atual)
            atual = palavra
        else:
            atual = teste
    return linhas + [atual]


def imagem(nome):
    return "data:image/webp;base64," + base64.b64encode((IMAGENS / nome).read_bytes()).decode()


def avatar():
    try:
        with urllib.request.urlopen(f"https://github.com/{USUARIO}.png?size=320", timeout=20) as r:
            tipo = r.headers.get_content_type()
            return f"data:{tipo};base64," + base64.b64encode(r.read()).decode()
    except Exception as e:  # sem rede: o registro sai com o kanji no lugar da foto
        print(f"  avatar indisponivel ({e})")
        return None


def subconjunto(f, chars):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    ft = TTFont(FONTES / f"{ARQ[f]}.woff2", recalcTimestamp=False)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.hinting = False
    opts.layout_features = []
    s = subset.Subsetter(opts)
    s.populate(text="".join(sorted(chars)))
    s.subset(ft)
    buf = io.BytesIO()
    ft.save(buf)
    return base64.b64encode(buf.getvalue()).decode()


class Tela:
    def __init__(self, w, h, titulo, desc):
        self.w, self.h, self.titulo, self.desc = w, h, titulo, desc
        self.defs, self.css, self.corpo = [], [], []
        self.usados = {k: set() for k in ARQ}

    def t(self, x, y, texto, tam, f="mono", cor=TEXTO, anchor=None, ls=0, extra=""):
        faltam = [c for c in texto if ord(c) not in fonte(f)[0]]
        if faltam:
            raise ValueError(f"fonte {f} nao tem {faltam}")
        self.usados[f].update(texto)
        a = f' text-anchor="{anchor}"' if anchor else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        return (f'<text class="{f}" x="{x:.1f}" y="{y:.1f}" font-size="{tam}" fill="{cor}"{a}{l} {extra}>'
                f'{esc(texto)}</text>')

    def txt(self, *a, **k):
        self.corpo.append(self.t(*a, **k))

    def add(self, *partes):
        self.corpo.extend(partes)

    def svg(self):
        reserva = {"corte": "serif", "kanji": "serif", "leve": "serif"}
        faces = "".join(
            f"@font-face{{font-family:'{k}';src:url(data:font/woff2;base64,{subconjunto(k, c)}) format('woff2')}}"
            f".{k}{{font-family:'{k}',{reserva.get(k, 'ui-monospace,Consolas,monospace')}}}"
            for k, c in self.usados.items() if c)
        css = faces + "".join(dict.fromkeys(self.css)) + "@media(prefers-reduced-motion:reduce){.clarao{display:none}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" '
                f'role="img" aria-labelledby="t d"><title id="t">{esc(self.titulo)}</title><desc id="d">{esc(self.desc)}</desc>'
                f'<defs><style>{css}</style>{"".join(self.defs)}</defs>{"".join(self.corpo)}</svg>')

    def salvar(self, nome):
        ASSETS.mkdir(exist_ok=True)
        s = self.svg()
        (ASSETS / nome).write_text(s, encoding="utf-8", newline="\n")
        print(f"  {nome}  {len(s) // 1024} KB")


# ---------------------------------------------------------------- pecas comuns
def contorno(t, c):
    """Painel de canto cortado na diagonal (em cima na esquerda, embaixo na direita)."""
    a = .75
    return f"M{c} {a}H{t.w - a}V{t.h - c}L{t.w - c} {t.h - a}H{a}V{c}Z"


def abrir(t, corte=26, fundo=PRETO):
    t.corte = corte
    t.defs.append(f'<clipPath id="painel"><path d="{contorno(t, corte)}"/></clipPath>')
    t.add('<g clip-path="url(#painel)">', f'<rect width="{t.w}" height="{t.h}" fill="{fundo}"/>')


def fechar(t, dur=8, atraso=0):
    d = contorno(t, t.corte)
    t.defs.append(f'<linearGradient id="fio" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{LILAS}"/>'
                  f'<stop offset="1" stop-color="{MAGENTA}"/></linearGradient>')
    t.css.append("@keyframes corre{to{stroke-dashoffset:-100}}")
    t.add('</g>', f'<path d="{d}" fill="none" stroke="{LINHA}" stroke-width="1.5"/>',
          f'<path d="{d}" fill="none" stroke="url(#fio)" stroke-width="2" pathLength="100" stroke-dasharray="9 91" '
          f'style="animation:corre {dur}s linear -{atraso}s infinite"/>')


def brilho(t, nome, cor, miolo="#fff"):
    t.defs.append(f'<radialGradient id="{nome}"><stop offset="0" stop-color="{miolo}" stop-opacity=".95"/>'
                  f'<stop offset=".18" stop-color="{cor}" stop-opacity=".7"/><stop offset=".5" stop-color="{cor}" stop-opacity=".2"/>'
                  f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></radialGradient>')


def mascara_x(t, nome, x0, x1):
    """Some em x0, inteiro em x1."""
    t.defs.append(f'<linearGradient id="{nome}g" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x1}" y2="0">'
                  '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
                  f'<mask id="{nome}"><rect width="{t.w}" height="{t.h}" fill="url(#{nome}g)"/></mask>')


def petalas(t, rnd, n, x0, x1):
    """Petalas de cerejeira caindo de lado; cada uma balanca e gira no proprio ritmo."""
    t.css.append("@keyframes cai{0%{transform:translate(0,-30px);opacity:0}8%{opacity:.95}85%{opacity:.8}"
                 f"100%{{transform:translate(-190px,{t.h + 40}px);opacity:0}}}}"
                 "@keyframes rola{0%{transform:rotate(0) scaleY(1)}50%{transform:rotate(170deg) scaleY(.35)}"
                 "100%{transform:rotate(360deg) scaleY(1)}}.p{opacity:0}")
    for _ in range(n):
        e = rnd.uniform(.6, 1.35)
        d = rnd.uniform(8, 15)
        cor = rnd.choice([LILAS, "#e6cfff", "#b27bff", MAGENTA])
        t.add(f'<g transform="translate({rnd.uniform(x0, x1):.0f} 0)"><g class="p" style="animation:cai {d:.1f}s linear -{rnd.uniform(0, d):.1f}s infinite">'
              f'<g style="animation:rola {rnd.uniform(3, 6):.1f}s ease-in-out infinite"><path transform="scale({e:.2f})" '
              f'd="M0 -7C5 -6 6 1 0 7C-6 1 -5 -6 0 -7Z" fill="{cor}"/></g></g></g>')


def brasas(t, rnd, n, x0, x1):
    t.css.append("@keyframes sobe{0%{transform:translate(0,0);opacity:0}15%{opacity:1}"
                 f"100%{{transform:translate(26px,-{t.h * .8:.0f}px);opacity:0}}}}.b{{opacity:0}}")
    for _ in range(n):
        d = rnd.uniform(4, 8)
        cor = rnd.choice([MAGENTA, LILAS, "#ff8df0"])
        t.add(f'<circle class="b" style="animation:sobe {d:.1f}s linear -{rnd.uniform(0, d):.1f}s infinite" cx="{rnd.uniform(x0, x1):.0f}" '
              f'cy="{rnd.uniform(t.h * .75, t.h):.0f}" r="{rnd.uniform(1, 2.6):.1f}" fill="{cor}"/>')


def cruz(cx, cy, rx, ry, g=3.2):
    """Estrela fina de quatro pontas, a cruz de luz da imagem do olhar."""
    return (f"M{cx} {cy - ry}L{cx + g} {cy - g}L{cx + rx} {cy}L{cx + g} {cy + g}L{cx} {cy + ry}"
            f"L{cx - g} {cy + g}L{cx - rx} {cy}L{cx - g} {cy - g}Z")


def ondas(t, y, amp, periodo, cor, op, dur, fase=0):
    """Faixa de onda que anda um periodo inteiro e recomeca sem emenda."""
    pts = []
    x = -periodo
    while x <= t.w + periodo:
        a = 2 * math.pi * x / periodo + fase
        pts.append(f"{x:.0f},{y + amp * math.sin(a) + amp * .45 * math.sin(3 * a + 1):.1f}")
        x += 10
    t.defs.append(f'<linearGradient id="o{periodo}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{cor}"/>'
                  f'<stop offset="1" stop-color="{cor}" stop-opacity="0"/></linearGradient>')
    t.css.append(f"@keyframes onda{periodo}{{to{{transform:translateX({periodo}px)}}}}")
    t.add(f'<path style="animation:onda{periodo} {dur}s linear infinite" '
          f'd="M{-periodo} {t.h + 5}L{"L".join(pts)}V{t.h + 5}Z" fill="url(#o{periodo})" opacity="{op}"/>')


CSS_VIVO = "@keyframes vivo{50%{opacity:.25}}.vivo{animation:vivo 2.2s ease-in-out infinite}"


def cabeca(t, titulo, kanji):
    """Titulo das fichas pequenas: nome, kanji na direita e o fio embaixo."""
    t.txt(40, 58, titulo, 27, "corte", TEXTO, ls=5)
    t.txt(560, 56, kanji, 21, "kanji", LILAS, anchor="end", ls=3)
    t.add(f'<path d="M40 76H560" stroke="{LINHA}" stroke-width="1.5"/><path d="M40 76H150" stroke="{MAGENTA}" stroke-width="2.5"/>')
