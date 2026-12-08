# ProSzop — pełny projekt dla Bartka

Wersja zbiorcza z 7 grudnia 2026. Baza: najnowszy projekt z podstroną hal, garaży i magazynów, podstroną PNŚ oraz nowymi zdjęciami realizacji.

## Co zawiera paczka

Wszystkie elementy są już połączone. Nie trzeba pobierać ani scalać poprzednich paczek.

| Folder | Zawartość |
| --- | --- |
| `strona/` | Kompletna wersja produkcyjna strony: HTML, CSS, JS, wszystkie zdjęcia, logo, fonty, robots.txt, sitemap.xml, strona 404 i pliki odsyłające ze starych adresów |
| `zrodla/` | Pełne źródła szablonów, treści, generator, walidator i manifesty; pliki zdjęć są w sąsiednim `strona/assets/` |
| `uruchomienie_LH/` | PHP formularza, przykładowa prywatna konfiguracja i reguły Apache do scalenia z konfiguracją hostingu |
| `dokumentacja/` | Niniejsza instrukcja, aktualne adresy i metadane, inwentarz zdjęć, sumy kontrolne i raport |
| `integracja_PNS/` | Pomocnicze fragmenty nowej galerii oraz linków do PNŚ do scalenia z plikami, które Bartek zmienił już na LH |

## Aktualizacja działającej strony — ważne ustalenie Adama

**Obecną stronę główną zachowujemy bez zmian.** Gotowy `strona/index.html` jest częścią kompletnego projektu, lecz przy aktualizacji działającej witryny nie ma potrzeby zastępowania nim głównej. Zgodność tego pliku z zaakceptowaną wersją projektu jest sprawdzana sumą SHA-256. To nie jest porównanie z plikiem znajdującym się obecnie na LH.

Przed aktualizacją zrób kopię obecnych plików. Wgraj nowe podstrony i ich zasoby, a istniejące podstrony porównaj ze swoją wersją na serwerze. Zachowaj swoje aktualne `site-config.js`, `.htaccess`, backend formularza, konfigurację poczty i pomiaru. Jeśli lokalne nagłówki albo stopki zostały zmienione, przenieś ich bieżący wariant na nowe podstrony. Nie aktualizuj wyglądu głównej przy okazji tej paczki.

Zdjęcia, odnośniki i opisy PNŚ są już w kompletnych podstronach w `strona/`. Fragmentów z `integracja_PNS/` używaj tylko wtedy, gdy chcesz przenieść sam dodatek do nowszych plików z LH; nie wklejaj ich ponownie do gotowych plików z tej paczki.

Podstrona hal, garaży i magazynów jest w całości w `strona/mycie-hal-garazy-magazynow/`, wraz z `hale.css` i dwoma zdjęciami w `assets/hale-garaze-magazyny/`. Odnośniki w projekcie są już przygotowane. Nie trzeba powtarzać dawnej instrukcji dodawania kafelka do głównej. Gdy na działającej głównej nie ma jeszcze tego odnośnika, zostaw ją zgodnie z ustaleniem Adama; usługa ma także wejścia z podstron posadzek i cennika.

## Wdrożenie plików

`strona/` jest przeznaczona do katalogu głównego domeny lub testowej subdomeny. Ścieżki zasobów zaczynają się od `/`. Nie otwieraj stron dwuklikiem z dysku ani pod podkatalogiem `/test/` bez dostosowania ścieżek.

Na pustym środowisku testowym można wgrać całą zawartość `strona/`. Na istniejącym proszop.pl scal zmiany z aktualnymi plikami, zgodnie z ustaleniem powyżej. Nie publikuj folderów źródeł, dokumentacji ani prywatnej konfiguracji.

Reguły `uruchomienie_LH/.htaccess` zawierają DirectoryIndex, stronę 404, 51 mapowań 301 (43 stare adresy WordPressa i 8 adresów wcześniejszego projektu), reguły techniczne WordPressa oraz tymczasową blokadę indeksowania (nagłówek `X-Robots-Tag`, do zdjęcia przy starcie; patrz `MIGRACJA_WORDPRESS.md`). Złącz je z bieżącą konfiguracją, zamiast nadpisywać ją w całości. Nie usuwaj istniejących artykułów i adresów tylko dlatego, że nie ma ich w projekcie — paczka zawiera projekt strony, a nie kopię całego konta hostingowego.

## Podstrony, zdjęcia i SEO

Projekt obejmuje 12 stron podstawowych, listę bloga i 3 artykuły, czyli 16 stron treści, oraz `404.html`. Pełna lista z title, description i ustawieniami indeksowania jest w `METADANE_I_ADRESY.csv`.

- Strona główna.
- Tapicerka, dywany i materace — Piaseczno.
- Wykładziny — Warszawa i Piaseczno.
- Posadzki — Warszawa i Piaseczno.
- Maszynowe mycie hal, garaży i magazynów.
- ProSzop w „Pytaniu na Śniadanie”.
- Cennik, „O nas”, kontakt i polityka prywatności.
- Blog oraz poradniki o planowaniu VLM, VLM/ekstrakcji i higienie wnętrz.

„O nas” ma galerię 29 zdjęć. PNŚ ma 7 zdjęć, w tym kadry występów z 8.12.2023, 13.12.2024 i 28.05.2025. Daty pochodzą z kadrów programu. Nazwa jednego pliku źródłowego zawierała 2026, ale obraz wskazuje 28.05.2025. Zdjęciom ze studia bez czytelnej daty nie przypisano daty emisji. Nie ma niezweryfikowanych linków do filmów ani deklaracji rekomendacji firmy przez TVP.

Wersja produkcyjna w `strona/` ma canonical na `https://proszop.pl/` i indeksowanie stron oferty. Polityka prywatności, strona 404 i techniczne pliki przekierowań pozostają noindex. Mapa zawiera 15 adresów. Jeśli mapa na LH ma więcej wartościowych adresów, zachowaj je i dodaj nowe. Podstron hal i PNŚ nie przekierowuj na inne usługi.

Na środowisku testowym użyj wariantu podglądowego z noindex, budowanego bez `--production`, albo odpowiedniego nagłówka testowego. Po publikacji sprawdź statusy HTTP, canonical, robots i mapę strony. Aktualizacja mapy lub zgłoszenie URL w Search Console nie oznacza gwarancji pozycji.

## Formularz, poczta i pomiar

Ustalony kontakt to **info@proszop.pl**, telefon **669 002 969**, a ceny są ustalane indywidualnie.

Projektowy `site-config.js` ma `formEndpoint: null` i puste identyfikatory analityczne. W tym trybie formularz przygotowuje treść e-maila, ale nie wysyła jej automatycznie. Jeśli uruchomiłeś już wysyłkę lub pomiar na LH, zachowaj swoje ustawienia. Kod PHP i przykład konfiguracji są dołączone; szczegóły w `FORMULARZ_LH.md`.

Jeżeli dopiero uruchamiasz PHP, endpoint umieszcza się pod `/api/zapytanie.php`, a `form-config.php` w prywatnym katalogu obok katalogu domeny. Przykład ma wysyłkę wyłączoną i nie zawiera haseł. Skonfiguruj dozwolone Origin, nadawcę, transport poczty i sekret limitowania. Dopiero po teście odbioru na info@proszop.pl ustaw w `site-config.js` właściwy endpoint.

Parametry GA4/Ads są w tym samym pliku. Zachowaj istniejący pomiar; przy nowej konfiguracji dopasuj zgody oraz politykę prywatności. Nie wstawiaj prywatnych danych ani haseł do publicznego JavaScript.

## Treści do dopasowania do aktualnego wdrożenia

W plikach projektu pozostają widoczne oznaczenia do uzupełnienia: opisy wybranych lokalnych realizacji oraz ustawienia polityki prywatności. Ich lista, wygenerowana z plików, znajduje się w `MIEJSCA_DO_UZUPELNIENIA.csv`. Przed wdrożeniem uzupełnij te miejsca prawdziwymi danymi lub usuń niepotrzebne bloki oczekujące na opis realizacji. Jeśli masz już te treści uzupełnione na LH, zachowaj je przy scalaniu. Nie zastępuj ich wcześniejszym tekstem projektu.

## Praca ze źródłami — komplet bez wcześniejszych paczek

Potrzebny jest Python 3; generator nie korzysta z zewnętrznych bibliotek. Na hostingu nie trzeba uruchamiać Pythona ani Node.

Po rozpakowaniu pozostaw `strona/` i `zrodla/` obok siebie. W katalogu `zrodla/`:

```bash
python3 scripts/build.py
python3 scripts/verify.py
```

Generator utworzy `zrodla/dist/` w trybie podglądu i pobierze zdjęcia z `../strona/assets/`. Podgląd uruchom poleceniem `python3 -m http.server 8000 --directory dist`, następnie otwórz `http://localhost:8000/`.

Budowanie osobnej wersji produkcyjnej:

```bash
python3 scripts/build.py --production --out ../strona_wynikowa
python3 scripts/verify.py ../strona_wynikowa --production
```

Nie kieruj generatora bezpośrednio na katalog działającej witryny — generator przebudowuje HTML. Pliki wynikowe najpierw porównaj z aktualnym wdrożeniem. Ochrona sum kontrolnych w walidatorze celowo wykryje zmianę zaakceptowanej głównej lub wspólnych zasobów.

| Edycja | Lokalizacja źródeł |
| --- | --- |
| Teksty usług | `src/data/services.py` |
| Hale, garaże i magazyny | `src/data/halls.py`, `src/templates/mycie-hal-garazy-magazynow.html`, `src/styles-hale.css` |
| PNŚ | `src/data/media.py`, `src/templates/proszop-w-pytaniu-na-sniadanie.html`, `src/styles-media.css` |
| Główna i artykuły bazowe | `src/templates/` oraz składanie w `scripts/build.py` |
| Nagłówek, stopka, galerie | `src/partials/` |
| Formularze, metadane, linkowanie, mapa | `scripts/build.py` |
| Interakcje | `src/app.js` |
| Ustawienia formularza i pomiaru | `src/site-config.js` |

Ta paczka nie aktualizuje proszop.pl automatycznie. To pełny eksport projektu do wdrożenia i dalszej pracy przez Bartka.
