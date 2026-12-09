# ProSzop — kompletny projekt, 7 grudnia 2026

Źródła strony zawierają najnowsze podstrony hal/garaży i PNŚ. Instrukcja: `../dokumentacja/INSTRUKCJA_DLA_BARTKA.md`. Zdjęcia są w `../strona/assets/`; pozostaw oba katalogi obok siebie.

Budowanie: `python3 scripts/build.py`. Kontrola: `python3 scripts/verify.py`. Wersja produkcyjna: `python3 scripts/build.py --production --out ../strona_wynikowa` i `python3 scripts/verify.py ../strona_wynikowa --production`.

Obrazy: po dodaniu nowego zdjęcia do `../strona/assets/` uruchom `python3 -I scripts/optimize_images.py` (tworzy warianty WebP w `assets/opt/`), potem przebuduj stronę. `build.py` sam dopisze `srcset`/`sizes`.

Czcionki: `python3 -I scripts/make_fonts.py` (wymaga `pip install fonttools brotli`) odtwarza pliki WOFF2 z TTF.

Główna i wspólne zasoby są chronione sumami kontrolnymi. Ustawienia serwera, poczty i kont pomiarowych należy zachować z aktualnego wdrożenia LH.
