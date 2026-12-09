#!/usr/bin/env python3
"""Tworzy male pliki WOFF2 czcionki Manrope (lacina + lacina rozszerzona, w tym polskie znaki) obok oryginalnych TTF.
Wymaga: pip install fonttools brotli. Oryginalne TTF zostaja (zapas i sumy kontrolne)."""
import sys
from pathlib import Path
from fontTools import subset
from fontTools.ttLib import TTFont
ASSETS=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]/'strona/assets'
# Basic Latin, Latin-1, Latin Extended-A/B (czesc), interpunkcja, waluty, strzalki, minus, symbole uzywane na stronie
UNICODES=list(range(0x20,0x7F))+list(range(0xA0,0x250))+list(range(0x2000,0x2070))+[0x20AC,0x2116,0x2122,0x2190,0x2191,0x2192,0x2193,0x2197,0x2212,0x2713,0x2715,0xFEFF]
for i in range(5):
    src=ASSETS/f'manrope-{i}.ttf';dst=ASSETS/f'manrope-{i}.woff2'
    opt=subset.Options();opt.flavor='woff2';opt.layout_features=['*'];opt.name_IDs=[1,2,3,4,6];opt.notdef_outline=True;opt.hinting=False
    font=TTFont(src);s=subset.Subsetter(opt);s.populate(unicodes=UNICODES);s.subset(font)
    opt2=opt;font.flavor='woff2';font.save(dst)
    print(dst.name,src.stat().st_size,'->',dst.stat().st_size)
