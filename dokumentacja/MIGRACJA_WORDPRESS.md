# Migracja proszop.pl: WordPress -> nowa strona statyczna (paczka z 2026-12-07)

Stan starej strony sprawdzony 2026-12-05: WordPress + Yoast, Apache, 49 adresów w sitemapie (45 stron + 4 wpisy bloga).
Hosting LH.pl: strona leży w `/public_html/proszop.pl/` (obok `sklep-proszop.pl` i `sklep`, których **nie ruszamy**).

> **STATUS: indeksowanie zablokowane.** Zrobione nagłówkiem `X-Robots-Tag: noindex, follow` w `uruchomienie_LH/.htaccess`
> (blok "BLOKADA INDEKSOWANIA" na górze). Strony HTML i `robots.txt` w `strona/` są produkcyjne (`index, follow`, `Allow: /`),
> więc samo zdjęcie nagłówka odblokowuje wszystko. Zgodnie z instrukcją V3 nie blokujemy `robots.txt`, żeby robot mógł odczytać noindex.
> **Uwaga:** wgranie tych plików na serwer zablokuje też indeksowanie dzisiejszej, działającej strony.

## 1. Backup starego WordPressa (przed czymkolwiek)

Kopia = **pliki + baza danych**. Zrobiona wtyczką *All-in-One WP Migration* (Eksport -> do pliku, ok. 994 MB). Sprawdź, czy:
- plik `.wpress` ma pełny rozmiar i leży w dwóch miejscach (dysk + chmura/dysk zewnętrzny),
- osobno pobrałeś przez SFTP `.htaccess` i `wp-config.php` (włącz ukryte pliki w kliencie FTP),
- masz eksport z WP: Narzędzia -> Eksport -> Wszystkie treści (XML, przyda się do przeniesienia artykułów).

Zapasowo: panel hostingu -> pełna kopia konta, albo FTP całego katalogu + eksport bazy z phpMyAdmin.
Uwaga: darmowa wersja wtyczki ma limit **importu** (zwykle 512 MB), a paczka ma ok. 994 MB, więc łatwy powrót z paczki może nie przejść.
Dlatego przy wdrożeniu **przenosimy**, a nie kasujemy stare pliki (rozdział 2). Poczta nie jest objęta backupem strony.

Nowa paczka (2026-12-07) ma 16 stron treści. Doszły `/mycie-hal-garazy-magazynow/` i `/proszop-w-pytaniu-na-sniadanie/`.
Stary WordPress nie miał takich adresów, więc nie wymagają przekierowań (i nic nie przekierowujemy na nie ani z nich). Strona główna
(`strona/index.html`) zostaje taka, jak w paczce: Adam prosi o brak zmian na głównej.

## 2. Wdrożenie na LH (kolejność)

1. W `/public_html/proszop.pl/` utwórz folder `_wp_stary` i **przenieś** do niego stare pliki WordPressa z katalogu głównego:
   `wp-admin`, `wp-includes`, `wp-config.php`, `index.php`, `xmlrpc.php`, pozostałe `wp-*.php` i stary `.htaccess`.
2. **Zostaw `wp-content/uploads/`** (obrazki i PDF-y, np. `Regulamin-ProSzop.pdf`, linkowane z zewnątrz). Reguły `.htaccess` nie dotykają uploads.
3. Wgraj **zawartość folderu `strona/`** (z `index.html`, `assets/`, podkatalogami stron, `hale.css`, `media.css`, `robots.txt`, `sitemap.xml`, `404.html` itd.)
   do `/public_html/proszop.pl/`.
4. Wgraj **`uruchomienie_LH/.htaccess`** jako `/public_html/proszop.pl/.htaccess` (Mac: pokaż ukryte pliki `Cmd+Shift+.`).
5. **Nie wgrywaj** do publicznego katalogu: `dokumentacja/`, `zrodla/`, `START_TUTAJ.txt`, `SHA256SUMS.txt`, `.git`,
   `integracja_PNS/` (fragmenty pomocnicze, niepotrzebne przy pełnej podmianie), ani `uruchomienie_LH/api` i `proszop-private/` (formularz PHP działa dopiero po konfiguracji, patrz `INSTRUKCJA_DLA_BARTKA.md`;
   do tego czasu `formEndpoint: null`, a formularz przygotowuje szkic e-maila).
6. Test: `python3 zrodla/scripts/sprawdz_przekierowania.py https://proszop.pl`. Wszystkie linie muszą mieć `OK`.
   Do tego otwórz kilka starych adresów w oknie incognito.
7. Zostaw `_wp_stary` na 2-4 tygodnie. Kasuj dopiero, gdy wszystko działa.

**Powrót:** skasuj nowe pliki, przenieś zawartość `_wp_stary` z powrotem do katalogu głównego. Baza nie została ruszona.

## 3. Start indeksowania (dopiero po poprawkach)

1. W `uruchomienie_LH/.htaccess` usuń blok od `# >>> BLOKADA INDEKSOWANIA` do `# <<< KONIEC BLOKADY INDEKSOWANIA`.
   W `zrodla/scripts/build.py` ustaw `BLOCK=[]`, żeby kolejny build nie przywrócił blokady, i zbuduj ponownie
   (`python3 scripts/build.py --production --out ../strona`, potem `python3 scripts/verify.py ../strona --production`).
2. Uzupełnij widoczne oznaczenia `[DO UZUPEŁNIENIA]` (5 podstron: posadzki Piaseczno i Warszawa, tapicerka, wykładziny Piaseczno,
   polityka prywatności) albo usuń niepotrzebne bloki. Lista braków: `BRAKI_I_URUCHOMIENIE.md`.
3. Search Console: dodaj `https://proszop.pl/sitemap.xml`, usuń stare mapy witryny, poproś o zaindeksowanie strony głównej.
4. Przez 2-4 tygodnie obserwuj w Search Console błędy 404 i spadki. Przekierowania zostaw na stałe (min. rok).

## 4. Mapa przekierowań (301)

Plik źródłowy: `dokumentacja/PRZEKIEROWANIA.csv` (51 pozycji: 43 adresy starego WordPressa i 8 adresów wcześniejszego projektu).
Reguły generuje `zrodla/scripts/build.py` (lista `REDIRECTS`) do `zrodla/handoff/lh/.htaccess`, a stąd do `uruchomienie_LH/.htaccess`.
Build tworzy też strony-zapasówki (meta refresh) w `strona/` na wypadek, gdyby `.htaccess` nie działał.
Adresy z końcowym `/` i bez niego działają tak samo.

**Adresy, które istnieją w nowej wersji pod tą samą ścieżką (bez przekierowania):** `/`, `/o-nas/`, `/kontakt/`, `/cennik/`, `/blog/`, `/pranie-tapicerki/`.

| Stary adres (WordPress) | Nowy adres | Uwagi |
|---|---|---|
| `/pranie-dywanow-i-wykladzin/` | `/pranie-wykladzin-warszawa/` | Zweryfikowana stara strona: głównie wykładziny obiektowe; zatwierdzić mapowanie |
| `/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/` | `/pranie-wykladzin-warszawa/` | Zweryfikowany stary adres |
| `/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/profesjonalne-czyszczenie-wykladzin-biurowych-vlm-w-warszawie-i-okolicach/` | `/pranie-wykladzin-warszawa/` | Zweryfikowany stary adres VLM |
| `/maszynowe-doczyszczanie-posadzek-i-fug/` | `/doczyszczanie-posadzek-warszawa/` | Zweryfikowany stary adres; potwierdzić docelowy obszar |
| `/ozonowanie-i-likwidacja-alergenow/` | `/#ozonowanie` | Zakres przeniesiony zgodnie z wytycznymi |
| `/galeria/` | `/o-nas/#realizacje` | pelna galeria jest na stronie O nas |
| `/wspolpracujemy/` | `/` | brak odpowiednika (lista partnerów), na stronę główną |
| `/zaplecze-sprzetowe/` | `/pranie-wykladzin-warszawa/#premium` | maszyny MI 39-23 opisane w sekcji premium |
| `/metody-czyszczenia/` | `/blog/vlm-czy-ekstrakcja/` | tresc o kapsulkowaniu i VLM odpowiada poradnikowi o doborze metody |
| `/jak-samodzielnie-odplamic-tapicerke/` | `/blog/` | wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul |
| `/jak-czesto-trzeba-prac-tapicerke-meblowa/` | `/blog/` | wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul |
| `/jak-usunac-nieprzyjemny-zapach-z-dywanu-lub-kanapy/` | `/blog/` | wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul |
| `/proszop-pl-pranie-tapicerki-piaseczno-lesznowola-okolice/` | `/pranie-tapicerki/` | Piaseczno, Lesznowola i okolice: strona prania tapicerki w Piasecznie |
| `/pranie-tapicerki-piaseczno-lesznowola-okolice/` | `/pranie-tapicerki/` | duplikat poprzedniej strony |
| `/pranie-tapicerki-mebli-biurowych/` | `/pranie-tapicerki/#tapicerka` | brak osobnej strony mebli biurowych |
| `/pranie-tapicerki-meblowej-piaseczno/` | `/pranie-tapicerki/#tapicerka` | strona lokalna |
| `/pranie-tapicerki-meblowej-nadarzyn/` | `/pranie-tapicerki/#tapicerka` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-tapicerki-meblowej-tarczyn/` | `/pranie-tapicerki/#tapicerka` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-tapicerki-meblowej-gora-kalwaria/` | `/pranie-tapicerki/#tapicerka` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-tapicerki-meblowej-konstancin-jeziorna/` | `/pranie-tapicerki/#tapicerka` | strona lokalna; najblizsza oferta to Piaseczno |
| `/czyszczenie-tapicerki-meblowej-lesznowola/` | `/pranie-tapicerki/#tapicerka` | strona lokalna; Lesznowola obok Piaseczna |
| `/pranie-kanap-piaseczno/` | `/pranie-tapicerki/#tapicerka` | strona lokalna (kanapy) |
| `/pranie-kanap-warszawa/` | `/pranie-tapicerki/#tapicerka` | kanapy; oferta tapicerki jest w Piasecznie |
| `/pranie-tapicerki-samochodowej-piaseczno/` | `/` | nowa wersja nie oferuje tapicerki samochodowej, na stronę główną |
| `/pranie-i-czyszczenie-materacy/` | `/pranie-tapicerki/#materace` | sekcja materace |
| `/odplamianie-i-usuwanie-moczu/` | `/pranie-tapicerki/#tapicerka` | brak osobnej strony |
| `/pranie-dywanow-i-wykladzin-piaseczno/` | `/pranie-wykladzin-piaseczno/` | strona lokalna |
| `/pranie-dywanow-i-wykladzin-nadarzyn/` | `/pranie-wykladzin-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-dywanow-i-wykladzin-tarczyn/` | `/pranie-wykladzin-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-dywanow-i-wykladzin-gora-kalwaria/` | `/pranie-wykladzin-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/pranie-wykladzin-konstancin-jeziorna/` | `/pranie-wykladzin-piaseczno/` | strona lokalna; Konstancin opisany na stronie Piaseczna |
| `/czyszczenie-posadzek-piaseczno/` | `/doczyszczanie-posadzek-piaseczno/` | strona lokalna |
| `/czyszczenie-posadzek-nadarzyn/` | `/doczyszczanie-posadzek-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/czyszczenie-posadzek-tarczyn/` | `/doczyszczanie-posadzek-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/czyszczenie-posadzek-konstancin-jeziorna/` | `/doczyszczanie-posadzek-piaseczno/` | strona lokalna; najblizsza oferta to Piaseczno |
| `/czyszczenie-posadzek-warszawa-ursynow/` | `/doczyszczanie-posadzek-warszawa/` | strona lokalna |
| `/neutralizacja-niechcianych-zapachow/` | `/#ozonowanie` | krotka oferta na stronie glownej |
| `/zamglawianie/` | `/#ozonowanie` | krotka oferta na stronie glownej |
| `/uslugi-ddd-dezynfekcja-dezynsekcja-dozodoracja/` | `/` | nowa wersja nie oferuje dezynsekcji ani dozodoracji, na stronę główną |
| `/ozonowanie-piaseczno/` | `/#ozonowanie` | strona lokalna |
| `/ozonowanie-nadarzyn/` | `/#ozonowanie` | strona lokalna |
| `/ozonowanie-tarczyn/` | `/#ozonowanie` | strona lokalna |
| `/ozonowanie-gora-kalwaria/` | `/#ozonowanie` | strona lokalna |

**Techniczne adresy WordPressa:** `/index.php` -> `/`; `/?s=...` -> `/`; `/sitemap_index.xml`, `/wp-sitemap.xml`, `/post-sitemap.xml`,
`/page-sitemap.xml` -> `/sitemap.xml`; `/feed/` -> `/blog/`; `/comments/feed/`, `/wp-json/`, `/wp-login.php`, `/xmlrpc.php`, `/wp-admin/`,
`/wp-includes/`, `wp-content/plugins|themes|cache` -> 410 Gone. `wp-content/uploads/...` bez zmian. Każdy inny nieznany adres -> 404 (`404.html`),
celowo nie kierujemy wszystkiego na stronę główną (Google traktuje to jako soft 404). Przekierowanie `http` i `www` na `https://proszop.pl` jest po stronie hostingu (tak jest dziś).

## 5. Decyzje do potwierdzenia

1. **Lokalne frazy SEO.** 22 strony lokalne WordPressa (Nadarzyn, Tarczyn, Góra Kalwaria, Konstancin-Jeziorna, Lesznowola) kierują na najbliższą stronę
   Piaseczna, bo V3 ma tylko strony Warszawy i Piaseczna. Widoczność na te miejscowości może spaść.
2. **Brak odpowiednika kierują na stronę główną:** "Współpracujemy", tapicerka samochodowa i usługi DDD (dezynsekcja, dozodoracja).
   Zbliżone tematy (odplamianie moczu, tapicerka mebli biurowych) mają najbliższą sekcję w `/pranie-tapicerki/#tapicerka`.
   Jeśli klient chce którąś z usług oferować dalej, trzeba dodać stronę i zmienić cel w `build.py`.
3. **3 stare wpisy bloga** (`/jak-samodzielnie-odplamic-tapicerke/`, `/jak-czesto-trzeba-prac-tapicerke-meblowa/`,
   `/jak-usunac-nieprzyjemny-zapach-z-dywanu-lub-kanapy/`) kierują tymczasowo na listę `/blog/` (najbliższy odpowiednik, nie strona główna). Instrukcja V3 zaleca zachować wartościowe artykuły
   i ich adresy, więc docelowo przenieś je na nową stronę (eksport XML z WordPressa) i zmień cel w `build.py`.
4. **`/proszop-pl-pranie-tapicerki-piaseczno-lesznowola-okolice/`** (najdłuższa strona lokalna, 1333 słowa) i jej duplikat
   `/pranie-tapicerki-piaseczno-lesznowola-okolice/` kierują na `/pranie-tapicerki/` (tapicerka, dywany, materace w Piasecznie).
