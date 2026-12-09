#!/usr/bin/env python3
"""Generuje lzejsze wersje obrazow (WebP w kilku szerokosciach) do ../strona/assets/opt/.
Oryginaly zostaja nietkniete (sumy kontrolne zdjec nadal sie zgadzaja). Uruchom ponownie po dodaniu nowych zdjec,
a potem przebuduj strone: build.py sam dopisuje srcset do tagow <img>, dla ktorych istnieja warianty."""
import sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
ASSETS=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'strona/assets'
OPT=ASSETS/'opt'
WIDTHS=[480,800,1200,1600]
SMALL={'adam.jpg':[160,480,800],'logo.png':[160,320]}
SKIP_DIRS={'opt'}
made=0;saved=0
for f in sorted(ASSETS.rglob('*')):
    if f.suffix.lower() not in('.jpg','.jpeg','.png','.webp') or SKIP_DIRS&set(f.relative_to(ASSETS).parts[:1]):continue
    if f.name=='mi39-23-b.png' and False:continue
    rel=f.relative_to(ASSETS)
    im=Image.open(f)
    alpha=im.mode in('RGBA','LA','P')
    im=im.convert('RGBA' if alpha else 'RGB')
    widths=SMALL.get(rel.as_posix(),WIDTHS)
    for w in widths:
        if w>=im.width:continue
        h=round(im.height*w/im.width)
        out=OPT/rel.parent/f'{rel.stem}-{w}.webp'
        out.parent.mkdir(parents=True,exist_ok=True)
        im.resize((w,h),Image.LANCZOS).save(out,'WEBP',quality=80,method=6)
        if out.stat().st_size>=f.stat().st_size:out.unlink();continue
        made+=1
# favicony
logo=Image.open(ASSETS/'logo.png').convert('RGBA')
for name,size in(('favicon-48.png',48),('apple-touch-icon.png',180)):
    side=max(logo.size);canvas=Image.new('RGBA',(side,side),(255,255,255,0 if name.startswith('favicon') else 255))
    canvas.paste(logo,((side-logo.width)//2,(side-logo.height)//2),logo)
    canvas.resize((size,size),Image.LANCZOS).save(OPT/name,optimize=True)
print('wygenerowano wariantow:',made)
