"""Refaz fontes/shippori-kanji-800.woff2 com os kanji que o gerar.py usa.

Uso: python scripts/kanji.py caminho/shippori-mincho-japanese-800-normal.woff2
(a fonte inteira vem do pacote @fontsource/shippori-mincho; ela tem 1,4 MB e nao fica no repositorio)
"""
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

AQUI = Path(__file__).resolve().parent
chars = sorted(set(re.findall(r"[　-鿿]", (AQUI / "gerar.py").read_text(encoding="utf-8"))))
fonte = TTFont(sys.argv[1])
faltam = [c for c in chars if ord(c) not in fonte.getBestCmap()]
if faltam:
    sys.exit(f"a fonte nao tem: {''.join(faltam)}")
opts = subset.Options()
opts.flavor = "woff2"
opts.hinting = False
opts.layout_features = []
s = subset.Subsetter(opts)
s.populate(text="".join(chars))
s.subset(fonte)
fonte.save(AQUI / "fontes" / "shippori-kanji-800.woff2")
print("kanji:", "".join(chars))
