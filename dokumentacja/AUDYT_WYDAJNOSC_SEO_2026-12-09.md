# Audyt wydajności i SEO: paczka z 2026-12-07 (stan na 2026-12-09)

Metoda: Lighthouse 12 (profil mobilny, symulowane wolne 4G) na lokalnym serwerze + własne skrypty (Playwright, parsowanie HTML).
Zmierzone strony: główna, tapicerka, wykładziny Warszawa, hale/garaże/magazyny, O nas, PNŚ (+ główna na desktopie).
Lokalny serwer nie ma konfiguracji z LH (kompresja, nagłówki cache), więc po wdrożeniu powtórz pomiar na https://pagespeed.web.dev/.

## Wyniki

| Strona | Wydajność | Dostępność | SEO | LCP | Waga |
|---|---|---|---|---|---|
| Główna (mobile) | **73** | 97 | 100 | **6,5 s** | 2,3 MB |
| Główna (desktop) | 98 | 97 | 100 | 1,2 s | 3,4 MB |
| Wykładziny Warszawa | 87 | 97 | 100 | 4,1 s | 0,7 MB |
| Tapicerka | 90 | 97 | 100 | 3,7 s | 0,6 MB |
| Hale, garaże, magazyny | 97 | 97 | 100 | 2,4 s | 0,4 MB |
| O nas | 100 | 96 | 100 | 0,9 s | 1,5 MB |
| PNŚ | 100 | 95 | 100 | 0,9 s | 1,2 MB |

Wszystkie testowane strony: Best Practices 100, CLS ok. 0, brak błędów JS i brakujących plików, brak martwych linków wewnętrznych.

## Co jest dobre
- Unikalne title i description we wszystkich stronach, w limitach (title do 59 znaków, description do 151), po jednym H1, canonical zgodny z adresem.
- Dane strukturalne (LocalBusiness, Service, FAQPage, BreadcrumbList, BlogPosting) poprawnie się wczytują. FAQ odpowiada widocznym pytaniom.
- Brak bibliotek zewnętrznych i CDN. JS ma tylko 17 KB. Każdy obraz ma alt i wymiary (brak skoku układu).
- Spójne linkowanie z menu i stopki: każda strona oferty ma linki z 16 stron. Sitemap i robots.txt są poprawne.

## Wydajność, od największego zysku
1. **Obrazy są za duże (największy problem).** **Naprawione 2026-12-09:** `scripts/optimize_images.py` generuje WebP w szerokościach 480/800/1200/1600 px do `strona/assets/opt/`, a `build.py` dopisuje `srcset` i `sizes` do każdego `<img>` oraz `preload` dla zdjęcia hero. Oryginały zostały bez zmian (lightbox i dane strukturalne dalej ich używają). Zmierzone ładowanie obrazów na stronie głównej: desktop 5377 KB → 609 KB, telefon (3x) 4127 KB → 877 KB. Opis problemu sprzed zmiany: Zdjęcia mają 2048 px szerokości, a na telefonie wyświetlają się w 350 px; brak `srcset`. Lighthouse szacuje oszczędność 1,8 MB na głównej. Zdjęcie w hero (LCP) waży 293 KB. Próbna konwersja do WebP w 800 px daje ok. 20-50 KB zamiast 290-410 KB. Wszystkie 31 JPG: 11,3 MB, po konwersji ok. 1,7 MB.
2. **Brak cache i kompresji w `.htaccess`.** Nie ma `mod_deflate` ani `Cache-Control`/`Expires`. Jeśli LH tego nie ustawia domyślnie, każda wizyta pobiera wszystko od nowa (Lighthouse: "cache" 2,3 MB na głównej). **Naprawione 2026-12-09:** `.htaccess` ma teraz kompresję (`mod_deflate`) i `Cache-Control`: HTML `no-cache`, CSS/JS 1 dzień, obrazy i fonty 30 dni, `site-config.js` `no-cache`. Okresy są ostrożne, bo pliki nie mają hasha w nazwie (CSS/JS mają tylko ręczny `?v=`). Po wdrożeniu sprawdź nagłówki `content-encoding` i `cache-control` w DevTools.
3. **Naprawione 2026-12-09 (małe logo WebP 10 KB + osobny favicon 48 px i `apple-touch-icon`).** Opis sprzed zmiany: **Logo `logo.png` 122 KB (633x508)** wyświetla się w 70-89 px, jest na każdej stronie i służy też jako favicon. Wystarczy wersja ok. 180 px (ok. 10 KB WebP) oraz osobne favicon 32/180 px.
4. **Naprawione 2026-12-09:** `scripts/make_fonts.py` tworzy `manrope-0..4.woff2` (podzbiór łaciński z polskimi znakami, ok. 16 KB każdy zamiast ok. 96 KB TTF), CSS wskazuje WOFF2 z TTF jako zapasem, a `build.py` dodaje `preload` dla wag 400 i 800. Sprawdzono, że żaden znak użyty na stronie nie wypadł z podzbioru. Opis sprzed zmiany: **Fonty w TTF** (5 plików po ok. 42 KB, 4-5 ładowanych na każdej stronie, ok. 170-210 KB). Konwersja do WOFF2 z podzbiorem łacińskim (z polskimi znakami) i `preload` głównych odmian zmniejszy to kilkukrotnie. `font-display: swap` już jest.
5. **CSS blokuje renderowanie:** `styles.css` (57 KB) plus osobno `hale.css` / `media.css`. Użyte jest 31-53% reguł. Po włączeniu kompresji i cache to niewielki problem (ok. 13 KB po gzip).

## Pozycjonowanie, od największej wagi
1. **Widoczne `[DO UZUPEŁNIENIA]` w czterech stronach oferty** (tapicerka, wykładziny Piaseczno, posadzki Warszawa i Piaseczno), plus dwa w polityce prywatności (ta jest noindex). **Naprawione 2026-12-09:** w czterech stronach oferty oznaczenia są ukryte (`SHOW_EDITOR_NOTES=False` w `zrodla/scripts/build.py`). Gdy będą prawdziwe opisy realizacji, wstaw je na tych stronach; przełącznik `True` przywraca oznaczenia.
2. **Lokalna widoczność.** Nowa wersja ma strony tylko dla Warszawy i Piaseczna. Brak miejscowości, na które stara strona miała osobne strony (Nadarzyn, Tarczyn, Góra Kalwaria, Konstancin-Jeziorna, Lesznowola, Ursynów). **Częściowo naprawione 2026-12-09:** `areaServed` w JSON-LD obejmuje teraz 26 miejscowości z drugiej, większej mapy obszaru działania od klienta (lista `AREA_SERVED` w `build.py`; Góra Kalwaria celowo pominięta). Opis sprzed zmiany: W JSON-LD `areaServed` ma tylko Warszawę i Piaseczno, a kontakt wymienia też Lesznowolę, Mroków, Nadarzyn, Raszyn i Konstancin. Warto dodać stronę "Obszar działania" albo sekcje z unikalnymi treściami i uzupełnić `areaServed`.
3. **Luki w słowach kluczowych.** Tapicerka ma tylko stronę dla Piaseczna, a stara strona miała "pranie kanap Warszawa" i "Ursynów". Dywany i materace to tylko sekcje w `/pranie-tapicerki/`. Osobne strony "Pranie tapicerki Warszawa" i "Pranie dywanów" mogłyby łapać dużo zapytań.
4. **Wizytówka Google i opinie.** Brak linku do wizytówki Firmy w Google (`sameAs`) i do opinii. Dla lokalnego SEO to jeden z ważniejszych elementów. Nie dodawaj zmyślonych ocen ani `aggregateRating`.
5. **Dane strukturalne do uzupełnienia (2026-12-09: adres w LocalBusiness ustawiony jak w wizytówce Google, czyli ul. Powstańców Warszawy 11A, 05-500 Piaseczno; reszta czeka na dane):** LocalBusiness bez `geo`, `openingHoursSpecification`, `sameAs`, `priceRange`; BlogPosting bez `datePublished`/`dateModified`/`image` (Google ich oczekuje).
6. **Naprawione 2026-12-09:** dodane `og:site_name`, `og:image:width/height/alt`, `twitter:card` (summary_large_image), a strony usług i artykułów mają własne zdjęcie OG (pierwsze zdjęcie treści). Sitemap ma `lastmod`: data zmiany treści strony, zapamiętywana w `zrodla/handoff/lastmod.json` (zmienia się tylko, gdy zmieni się treść strony; zostaw ten plik w repo). Opis sprzed zmiany: **Metatagi:** brak `twitter:card`, `og:site_name`, `og:image:width/height/alt` i `lastmod` w sitemap. Ten sam obraz OG na każdej stronie.
7. **Naprawione 2026-12-09:** strony wykładzin linkują do obu artykułów o VLM, strona tapicerki do artykułu o ozonowaniu, strony posadzek do pasujących wykładzin, a artykuły do siebie nawzajem i do właściwych usług (blok "Przeczytaj też", opisowe anchory; dane w `ARTICLE_LINKS` i `related_reads` w `build.py`). Strona PNŚ ma już linki z `/o-nas/` i `/pranie-tapicerki/`. Opis sprzed zmiany: **Linkowanie wewnętrzne.** Artykuły blogowe mają po 2 linki przychodzące (lista bloga i główna). Dodaj kontekstowe linki ze stron usług do właściwych poradników i odwrotnie. Strona PNŚ ma 2 linki przychodzące. Anchor "Piaseczno" pojawia się 48 razy jako link do `/pranie-tapicerki/` (słaby sygnał tematyczny).
8. **Wyszukiwarki:** po starcie dodaj `https://proszop.pl/sitemap.xml` w Google Search Console i Bing Webmaster Tools, sprawdź pokrycie indeksu i błędy 404 po migracji ze starego WordPressa.

## Dostępność (wpływa też na SEO i konwersję)
- **Kontrast, naprawione 2026-12-09:** `--blue` zmieniony na #00729f (kontrast min. 4,87:1 na wszystkich jasnych tłach). `--blue-bright` zostaje, bo dotyczy tylko dużego nagłówka (próg 3:1). Lighthouse po zmianie: dostępność 100 na stronie głównej, `/pranie-tapicerki/` i `/cennik/`. Opis sprzed zmiany: `--blue` (#007eae) ma 4,57:1 na białym, ale 4,31:1 na jasnych tłach (#f4f9fb), poniżej 4,5:1. Dotyczy etykiet `.eyebrow`, i `--blue-bright` (#0097cc) 3,33:1. Lekkie przyciemnienie koloru naprawia to.
- **Naprawione 2026-12-10:** logo w nagłówku ma nazwę "ProSzop Ekspert w czyszczeniu — strona główna", a karty bloga "Czytaj poradnik: <tytuł>" (nazwa zaczyna się od widocznego tekstu, WCAG 2.5.3). Opis sprzed zmiany: **Niezgodność nazwy:** `aria-label` na kartach bloga ("Czytaj: ...") i logo różni się od widocznego tekstu. Zalecane, żeby nazwa zaczynała się od widocznego tekstu.

## Co zostało zrobione 2026-12-09
- Wyłączona blokada indeksowania: `BLOCK=[]` w `zrodla/scripts/build.py`, przebudowany `.htaccess` (bez `X-Robots-Tag`). Strony oferty mają `index, follow`; polityka prywatności, 404 i strony-zapasówki przekierowań zostają `noindex`.
- Poza obrazami (propozycja 3) nie zmieniano CSS, fontów ani treści. Hash strony głównej w `zrodla/handoff/homepage-preservation-2026-12-07.json` zaktualizowano świadomie po dodaniu `srcset`; zdjęcia oryginalne i pliki wspólne mają dalej te same sumy.
