# Migracja proszop.pl: WordPress -> nowa strona statyczna

Stan sprawdzony na żywej stronie 2026-12-05: WordPress + Yoast, serwer **Apache**, 49 adresów w sitemapie
(45 stron + 4 wpisy blogowe), www i http już dziś przekierowują na `https://proszop.pl`.
Nowa wersja ma 8 podstron, więc **49 starych adresów trzeba zmapować na 8 nowych** (+ kotwice na stronie głównej).

Pliki w repo: `.htaccess` (reguły), `sitemap.xml`, `robots.txt`, `sprawdz-przekierowania.sh` (test po wdrożeniu).

> **STATUS: indeksowanie zablokowane (strona w przygotowaniu).** Trzy warstwy: `<meta robots noindex>` w każdym HTML,
> nagłówek `X-Robots-Tag` w `.htaccess` (blok "BLOKADA INDEKSOWANIA") i `Disallow: /` w `robots.txt`.
> **Przy starcie strony zdejmij wszystkie trzy** (instrukcja w p. 5, krok 3). Uwaga: wgranie tych plików na serwer teraz zablokuje też indeksowanie dzisiejszej, działającej strony.

## 1. Backup starej strony WordPress (zrób PRZED wgraniem czegokolwiek)

Kopia musi mieć **dwie części: pliki + baza danych**. Same pliki albo sam eksport z panelu "Narzędzia -> Eksport" to nie backup.

**Sposób A. Panel hostingu (najprościej).** cPanel/DirectAdmin/panel hostingu -> *Kopie zapasowe / Backup*
-> pełna kopia konta (cPanel: *Full Backup*) albo osobno *Katalog domowy* + *Baza danych MySQL*. **Pobierz plik na swój dysk.**
Kopia leżąca tylko na serwerze, który będziesz nadpisywać, nie jest kopią.

**Sposób B. Wtyczka.** W WordPressie zainstaluj *UpdraftPlus* (Ustawienia -> UpdraftPlus -> *Backup Now*, zaznacz bazę i pliki)
albo *All-in-One WP Migration* (Eksport -> do pliku). Pobierz paczkę na dysk.

**Sposób C. Ręcznie (FTP + phpMyAdmin).**
1. FTP/SFTP: pobierz cały katalog strony (`public_html` lub `domains/proszop.pl/public_html`), razem z `wp-config.php`, `.htaccess` i `wp-content/`.
2. phpMyAdmin -> baza z `wp-config.php` (`DB_NAME`) -> *Eksport* -> Szybki, format SQL.
   Albo przez SSH: `wp db export backup.sql` (WP-CLI) lub `mysqldump -u USER -p NAZWA_BAZY > backup.sql`.

**Dodatkowo (5 minut, warto):**
- WP Admin -> Narzędzia -> Eksport -> *Wszystkie treści* (plik XML ze stronami i wpisami; da się to zaimportować do innego WordPressa).
- Zapisz listę wtyczek i wersję WP oraz dane do logowania do WP (po migracji wp-admin przestanie działać).
- Wejdź w *Search Console* -> Wyniki -> Eksportuj ostatnie 12 miesięcy: zobaczysz, które adresy realnie ściągają ruch. Tym adresom poświęć najwięcej uwagi.
- **Sprawdź kopię**: rozpakuj ją i zajrzyj, czy jest w niej plik `.sql` i `wp-content/uploads`. Najlepiej trzymaj ją w 2 miejscach (dysk + chmura).
- Kopię trzymaj minimum kilka miesięcy po migracji.

## 2. Co zrobić ze starymi plikami na serwerze

- **Zostaw** `wp-content/uploads/` na swoim miejscu (obrazki ze starej strony są linkowane z Google Maps, katalogów firm, social mediów). Są tam też
  `wp-content/uploads/2019/08/Regulamin-ProSzop.pdf` i ikony strony. Reguły `.htaccess` ich nie dotykają.
- Pliki WordPressa (`wp-admin`, `wp-includes`, `wp-content/plugins|themes`, `index.php`, `wp-*.php`) możesz usunąć dopiero po zweryfikowanej kopii. Bezpieczniej: najpierw przenieś je do katalogu `_wp_stary/`.
- Wgraj nowe pliki (`index.html`, `*.html`, `styles.css`, `app.js`, `assets/`, `robots.txt`, `sitemap.xml`, `.htaccess`) do katalogu głównego.
- **`.htaccess` nadpisuje plik WordPressa**. Dlatego kopia starego `.htaccess` jest w backupie.
- Wymagania: Apache z `mod_rewrite` i `AllowOverride All` (strona działa dziś na Apache, więc powinno się zgadzać). Na nginx reguły trzeba przepisać.

## 3. Mapa przekierowań (301)

Zasada: stary adres -> najbliższy tematycznie odpowiednik. Tam, gdzie nowa wersja nie ma osobnej podstrony, kierujemy na sekcję
strony głównej (`/#uslugi`) albo na ogólną stronę usługi. Adresy z końcowym `/` i bez niego działają tak samo.

### Strony informacyjne

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/o-nas/` | `/#o-nas` |  |
| `/kontakt/` | `/#kontakt` |  |
| `/galeria/` | `/#realizacje` |  |
| `/cennik/` | `/#kontakt` | Nowa strona nie ma cennika (wycena przez formularz) |
| `/wspolpracujemy/` | `/` | Brak odpowiednika (lista partnerów) |
| `/zaplecze-sprzetowe/` | `/premium.html` | Opis maszyn -> strona Premium / MI 39-23 |
| `/metody-czyszczenia/` | `/wykladziny-vlm.html` | Treść o kapsułkowaniu = metoda VLM |

### Blog

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/blog/` | `/blog.html` |  |
| `/jak-samodzielnie-odplamic-tapicerke/` | `/blog.html` | Brak odpowiednika. Docelowo przenieść artykuł |
| `/jak-czesto-trzeba-prac-tapicerke-meblowa/` | `/blog.html` | Brak odpowiednika. Docelowo przenieść artykuł |
| `/jak-usunac-nieprzyjemny-zapach-z-dywanu-lub-kanapy/` | `/blog.html` | Brak odpowiednika. Docelowo przenieść artykuł |

### Wykładziny i dywany

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/pranie-dywanow-i-wykladzin/` | `/wykladziny-vlm.html` |  |
| `/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/` | `/wykladziny-vlm.html` |  |
| `/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/profesjonalne-czyszczenie-wykladzin-biurowych-vlm-w-warszawie-i-okolicach/` | `/wykladziny-vlm.html` |  |
| `/pranie-dywanow-i-wykladzin-piaseczno/` | `/wykladziny-vlm.html` | Strona lokalna |
| `/pranie-dywanow-i-wykladzin-nadarzyn/` | `/wykladziny-vlm.html` | Strona lokalna |
| `/pranie-dywanow-i-wykladzin-tarczyn/` | `/wykladziny-vlm.html` | Strona lokalna |
| `/pranie-dywanow-i-wykladzin-gora-kalwaria/` | `/wykladziny-vlm.html` | Strona lokalna |
| `/pranie-wykladzin-konstancin-jeziorna/` | `/wykladziny-vlm.html` | Strona lokalna |

### Tapicerka

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/pranie-tapicerki/` | `/#uslugi` | Brak osobnej podstrony w nowej wersji |
| `/pranie-tapicerki-mebli-biurowych/` | `/#uslugi` | Brak osobnej podstrony w nowej wersji |
| `/pranie-tapicerki-meblowej-piaseczno/` | `/#uslugi` | Strona lokalna |
| `/pranie-tapicerki-meblowej-nadarzyn/` | `/#uslugi` | Strona lokalna |
| `/pranie-tapicerki-meblowej-tarczyn/` | `/#uslugi` | Strona lokalna |
| `/pranie-tapicerki-meblowej-gora-kalwaria/` | `/#uslugi` | Strona lokalna |
| `/pranie-tapicerki-meblowej-konstancin-jeziorna/` | `/#uslugi` | Strona lokalna |
| `/czyszczenie-tapicerki-meblowej-lesznowola/` | `/#uslugi` | Strona lokalna |
| `/pranie-kanap-piaseczno/` | `/#uslugi` | Strona lokalna |
| `/pranie-kanap-warszawa/` | `/#uslugi` | Strona lokalna |
| `/pranie-tapicerki-piaseczno-lesznowola-okolice/` | `/#uslugi` | Duplikat następnej |
| `/proszop-pl-pranie-tapicerki-piaseczno-lesznowola-okolice/` | `/#uslugi` | Duplikat poprzedniej |
| `/pranie-tapicerki-samochodowej-piaseczno/` | `/#uslugi` | Nowa wersja nie ma tapicerki samochodowej |
| `/pranie-i-czyszczenie-materacy/` | `/#uslugi` | Nowa wersja nie ma materacy |
| `/odplamianie-i-usuwanie-moczu/` | `/#uslugi` | Brak odpowiednika |

### Posadzki

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/maszynowe-doczyszczanie-posadzek-i-fug/` | `/#uslugi` | Brak osobnej podstrony w nowej wersji |
| `/czyszczenie-posadzek-piaseczno/` | `/#uslugi` | Strona lokalna |
| `/czyszczenie-posadzek-nadarzyn/` | `/#uslugi` | Strona lokalna |
| `/czyszczenie-posadzek-tarczyn/` | `/#uslugi` | Strona lokalna |
| `/czyszczenie-posadzek-warszawa-ursynow/` | `/#uslugi` | Strona lokalna |
| `/czyszczenie-posadzek-konstancin-jeziorna/` | `/#uslugi` | Strona lokalna |

### Higiena wnętrz

| Stary adres | Nowy adres | Uwagi |
|---|---|---|
| `/ozonowanie-i-likwidacja-alergenow/` | `/dezynfekcja-alergeny.html` |  |
| `/neutralizacja-niechcianych-zapachow/` | `/dezynfekcja-alergeny.html` |  |
| `/zamglawianie/` | `/dezynfekcja-alergeny.html` |  |
| `/uslugi-ddd-dezynfekcja-dezynsekcja-dozodoracja/` | `/dezynfekcja-alergeny.html` | Nowa wersja nie ma dezynsekcji ani dozodoracji |
| `/ozonowanie-piaseczno/` | `/dezynfekcja-alergeny.html` | Strona lokalna |
| `/ozonowanie-nadarzyn/` | `/dezynfekcja-alergeny.html` | Strona lokalna |
| `/ozonowanie-tarczyn/` | `/dezynfekcja-alergeny.html` | Strona lokalna |
| `/ozonowanie-gora-kalwaria/` | `/dezynfekcja-alergeny.html` | Strona lokalna |

### Techniczne adresy WordPressa

| Stary adres | Co się dzieje |
|---|---|
| `/index.php` | 301 -> `/` |
| `/?s=...` (wyszukiwarka) | 301 -> `/` |
| `/sitemap_index.xml`, `/wp-sitemap.xml`, `/post-sitemap.xml`, `/page-sitemap.xml` | 301 -> `/sitemap.xml` |
| `/feed/` | 301 -> `/blog.html` |
| `/comments/feed/`, `/wp-json/`, `/wp-login.php`, `/xmlrpc.php`, `/wp-admin/`, `/wp-includes/`, `wp-content/plugins`, `themes`, `cache` | 410 Gone |
| `wp-content/uploads/...` | bez zmian (plik zostaje) |
| każdy inny nieistniejący adres | 404 (celowo nie kierujemy wszystkiego na stronę główną: Google traktuje to jako *soft 404*) |
| `http://` i `www.` | 301 -> `https://proszop.pl` (to samo co dziś) |

## 4. Na co uważać

1. **Lokalne podstrony SEO (22 z 49 adresów, plus 2 zduplikowane strony lokalne).** Strony typu "Ozonowanie Nadarzyn", "Pranie tapicerki Tarczyn" miały ~400 słów szablonowego tekstu i tworzą dziś ruch na frazy lokalne.
   Po przekierowaniu na ogólną stronę usługi **ta lokalna widoczność prawdopodobnie spadnie**, a jeśli treść celu jest zbyt odległa, Google może uznać przekierowanie za soft 404.
   To decyzja biznesowa klienta. Jeśli zależy mu na lokalnych frazach, w nowej wersji trzeba dodać stronę z obszarem działania albo osobne strony usług.
2. **Brak odpowiedników.** Nowa strona nie ma osobnych podstron: tapicerka meblowa, dywany, posadzki, materace, tapicerka samochodowa, usługi DDD (dezynsekcja, dozodoracja), cennik, odplamianie moczu, "Współpracujemy".
   Dziś te adresy trafiają na `/#uslugi` lub podobne strony. Najlepiej dodać do nowej wersji co najmniej: **Tapicerka i dywany**, **Posadzki i fugi** (i ewentualnie **Materace**).
   Wtedy zmieniasz tylko cel w odpowiednich liniach `.htaccess` (są pogrupowane i opisane).
3. **Blog.** 3 stare wpisy ("Jak samodzielnie odplamić tapicerkę?", "Jak często prać tapicerkę meblową?", "Jak usunąć nieprzyjemny zapach z dywanu lub kanapy?") nie mają odpowiedników,
   bo nowy blog ma 3 inne artykuły. Kierujemy je na `/blog.html`, ale lepiej przenieść te teksty do nowej wersji i zmienić cel na ich nowe adresy.
4. **Zduplikowane strony** na starej stronie (`/pranie-kanap-piaseczno/` i `/pranie-kanap-warszawa/` mają ten sam tekst; `/pranie-tapicerki-piaseczno-lesznowola-okolice/` i wersja z `proszop-pl-` w nazwie). Obie idą w to samo miejsce, więc problemu nie ma.
5. **Zanim ruszysz na produkcję, w nowej wersji trzeba jeszcze:**
   - **zdjąć blokadę indeksowania** (patrz p. 5, krok 3). Inaczej strona wypadnie z Google;
   - dodać `<link rel="canonical">` na każdej stronie;
   - zmienić link `https://proszop.pl/o-nas/` w `index.html` (sekcja "Poznaj naszą historię"), bo po migracji prowadzi z powrotem na stronę główną;
   - usunąć z stopki "wersja do konsultacji" i zdecydować, co z formularzem. Dziś to tylko `mailto:`, nic nie wysyła się na serwer;
   - dodać własną stronę 404 (`ErrorDocument 404 /404.html` w `.htaccess`) i stronę z polityką prywatności/regulaminem, jeśli są wymagane (stary Regulamin PDF zostaje pod tym samym adresem).

## 5. Kolejność wdrożenia

1. Backup (rozdział 1) i sprawdzenie, że da się go otworzyć.
2. Poprawki z p. 4.5 (canonical, link o-nas).
3. **Odblokuj indeksowanie:** usuń `noindex` z 8 plików HTML, usuń blok "BLOKADA INDEKSOWANIA" z `.htaccess`, w `robots.txt` zamień `Disallow: /` na `Disallow:` i dodaj linię `Sitemap: https://proszop.pl/sitemap.xml`.
4. Wgranie nowych plików + `.htaccess` (najlepiej poza godzinami szczytu).
5. Test: `./sprawdz-przekierowania.sh https://proszop.pl`. Wszystkie linie muszą mieć `OK`. Do tego otwórz ręcznie kilka starych adresów w oknie incognito.
6. Search Console: dodaj `https://proszop.pl/sitemap.xml`, usuń stare mapy witryny, w "Sprawdzaniu adresu URL" poproś o zaindeksowanie strony głównej.
7. Przez 2-4 tygodnie patrz w *Search Console -> Strony* na błędy 404 i spadki. Jeśli pojawią się nowe stare adresy, dopisz je do `.htaccess`.
8. Przekierowania zostaw na stałe (min. rok). Dla Google 301 przenosi większość mocy SEO, ale rankingi i tak mogą chwilę się wahać.
