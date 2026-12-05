# ProSzop — V3 SEO, 2 grudnia 2026

Projekt rozwinięty według „STRUKTURA PODSTRON(1).odt”. Zachowany wygląd strony głównej, zdjęcie w biurowcu, galeria, kolory i charakter poprzedniej wersji. Dodano osobne strony usług z lokalnymi treściami. Adam potwierdził: **wycena indywidualna, odbiorca zapytań info@proszop.pl**.

## Co jest w paczce

- `strona/` — gotowy statyczny HTML, CSS, JS, zdjęcia, fonty, sitemap.xml i robots.txt dla głównego katalogu domeny proszop.pl.
- `uruchomienie_LH/` — konfiguracja Apache `.htaccess`, kod PHP formularza i przykład prywatnej konfiguracji. Tych plików nie należy hurtowo kopiować do katalogu publicznego.
- `dokumentacja/` — instrukcja, mapa adresów, lista braków i raport kontroli.
- `zrodla/` — źródła wspólnych elementów i generator Python 3.12. Nie wymagają WordPressa, npm ani procesu Node na serwerze.

Paczka nie zawiera haseł, danych panelu LH ani konfiguracji kont reklamowych. Nie zmieniano witryny produkcyjnej ani sklepu.

## Struktura treści

| Adres | Zakres |
|---|---|
| `/` | Strona główna, oferta, realizacje, premium, ozonowanie i kontakt |
| `/pranie-tapicerki/` | Tapicerka, dywany i materace — Piaseczno |
| `/pranie-wykladzin-warszawa/` | Wykładziny, VLM, organizacja pracy B2B — Warszawa |
| `/pranie-wykladzin-piaseczno/` | Wykładziny w gabinetach, lokalach i domach — Piaseczno |
| `/doczyszczanie-posadzek-warszawa/` | Posadzki, fugi, polimeryzacja — Warszawa |
| `/doczyszczanie-posadzek-piaseczno/` | Posadzki i fugi — Piaseczno |
| `/cennik/` | Wycena indywidualna i czynniki kosztowe; także ozonowanie |
| `/o-nas/` | Firma i pełna galeria 23 zdjęć |
| `/kontakt/` | Dane firmy, dojazd, formularz |
| `/polityka-prywatnosci/` | Treść do dostosowania do ostatecznej konfiguracji |

To 10 podstawowych stron łącznie z główną. Dodatkowo lista bloga i trzy poradniki pod `/blog/`. `404.html` i pliki odsyłające ze starych adresów są techniczne, nie stanowią nowych podstron SEO.

Menu „Oferta” ma sześć grup: tapicerka, dywany, materace, wykładziny, posadzki oraz ozonowanie/higiena. Pierwsze trzy prowadzą do odpowiednich sekcji wspólnej strony Piaseczna. Wykładziny i posadzki mają wybór miasta. Ozonowanie nie dostało osobnej strony usługowej; dawny rozbudowany poradnik pozostaje na blogu. Premium występuje na głównej i w opisach usług.

## Wdrożenie na LH

1. Zrób kopię obecnych plików WordPressa, bazy i `.htaccess`. Zachowaj możliwość powrotu do działającej wersji. Sklep `sklep-proszop.pl` ma pozostać bez zmian.
2. Zalogowanie do panelu LH wymaga kontaktu z Adamem po kod. Użyj przekazanych osobno danych; paczka ich nie zawiera.
3. Najpierw uruchom stronę w osobnym katalogu lub na testowej subdomenie z właściwym katalogiem głównym. Adresy zasobów zaczynają się od `/`, więc strona nie jest przeznaczona do otwierania z dysku ani bez zmian pod ścieżką typu `proszop.pl/test/`.
4. **Na testach zastosuj `noindex, follow`.** Najprościej zbudować źródła bez flagi `--production`, albo ustawić tymczasowy nagłówek `X-Robots-Tag: noindex`. Nie blokuj całej strony w robots.txt, jeśli robot ma odczytać noindex. Załączony katalog `strona/` ma indeksowanie włączone dla docelowych stron treści, z wyjątkiem polityki prywatności i przekierowań.
5. Skopiuj zawartość `strona/` do uzgodnionego katalogu witryny. Potwierdź SSL, preferowany host `https://proszop.pl/`, poprawne MIME dla plików i kompresję po stronie hostingu. Nie zmieniaj ustawień poczty i sklepu przy okazji przełączenia strony.
6. Uzupełnij brakujące treści wskazane w `BRAKI_I_URUCHOMIENIE.md`. Nie publikuj widocznych oznaczeń `[DO UZUPEŁNIENIA]` jako finalnej oferty.
7. Sprawdź mapę starych URL i zachowanie dotychczasowego bloga — szczegóły poniżej. Dopiero potem przełącz domenę na nowy katalog.
8. Uruchom i przetestuj formularz na LH. Do czasu potwierdzenia odbioru wiadomości pozostaw w `site-config.js` `formEndpoint: null`; strona przygotowuje wtedy e-mail, bez udawania wysyłki internetowej.
9. Na docelowej domenie usuń blokady indeksacji przeznaczone dla testów. Sprawdź kody 200/301/404, canonical oraz sitemap.xml. Dodaj lub odśwież mapę w Search Console i skontroluj kilka ważnych adresów.

## Formularz PHP

Endpoint jest oddzielony od statycznego podglądu. Wymaga PHP 8.0+ oraz działającej i dopuszczonej funkcji `mail()` na LH. **Kod nie został uruchomiony na LH ani przetestowany interpreterem PHP w środowisku przygotowania projektu.** Aktywacja wymaga testów poniżej; bez nich nie należy uznawać wysyłki za gotową.

1. Plik `uruchomienie_LH/api/zapytanie.php` umieść jako `<katalog-domeny>/api/zapytanie.php`.
2. Utwórz prywatny katalog obok katalogu domeny: `<katalog-nadrzedny>/proszop-private/`. Skopiuj tam `form-config.example.php` pod nazwą `form-config.php`. W kodzie domyślna ścieżka wynosi `dirname(__DIR__, 2) . '/proszop-private/form-config.php'`. Można wskazać inną bezpieczną ścieżkę przez zmienną środowiskową `PROSZOP_FORM_CONFIG`.
3. **Nie umieszczaj prywatnego katalogu pod publicznym adresem WWW.** Ogranicz jego uprawnienia do użytkownika procesu PHP. Skrypt tworzy w nim katalog limitowania wysyłek; sprawdź możliwość zapisu.
4. Potwierdź odbiorcę `info@proszop.pl`, prawidłowy nadawca z własnej domeny, obsługę `mail()` i konfigurację poczty domenowej. Jeżeli LH wymaga SMTP, zastąp sam transport poczty sprawdzoną biblioteką SMTP po swojej stronie; hasła przechowuj tylko w prywatnej konfiguracji. W tej paczce transport SMTP nie jest zaimplementowany.
5. Wygeneruj `rate_secret`, np. `php -r 'echo bin2hex(random_bytes(32));'`. Wpisz wynik do prywatnej konfiguracji, ustaw `enabled` na `true` i sprawdź właściwe `allowed_origins`.
6. Potwierdź, że PHP widzi HTTPS (flaga serwera lub port 443). Jeśli hosting terminuję TLS w proxy, dopasuj sprawdzanie wyłącznie do zaufanej konfiguracji LH — nie ufaj dowolnym nagłówkom przesyłanym przez klienta.
7. W publicznym `site-config.js` wpisz `formEndpoint: '/api/zapytanie.php'`. Nie wpisuj tam żadnych haseł. Odśwież cache tego pliku.
8. Sprawdź składnię `php -l api/zapytanie.php` i prywatnego configu. Następnie wykonaj test formularza z własnymi danymi testowymi: odbiór w `info@proszop.pl`, polskie znaki, Reply-To, brak wiadomości w spamie oraz poprawna odpowiedź dla błędu wysyłki.
9. Sprawdź brak zgody, niepoprawny e-mail/telefon, pusty opis, obce Origin, brak lub wygaśnięcie tokenu i limit żądań. Potwierdź działanie sesji PHP i cookies na rzeczywistym HTTPS. Domyślny limit to 6 prawidłowo zwalidowanych prób na godzinę z adresu IP; oceń, czy odpowiada ruchowi i konfiguracji reverse proxy.

GET endpointu wydaje token sesyjny, POST przyjmuje JSON. Pola: `name`, `phone`, `email`, `service`, `city`, `description`, `consent` (boolean), `website` (puste), `token`. Sukces HTTP 200 wymaga `accepted: true`. `mail()` zwracające true oznacza przyjęcie przez transport poczty, nie dowód dostarczenia do skrzynki — komunikat klienta odzwierciedla to rozróżnienie. Błędy walidacji mają kod 422, CSRF/Origin 403, limit 429, niedostępność 503. Formularz nie zapisuje treści zapytań w plikach rate limit.

## GA4 i Google Ads

Domyślnie pomiar jest wyłączony: nie ma identyfikatorów i nie ładujemy Google. W `site-config.js` przygotowano `analyticsId`, `adsId`, `adsPhoneLabel`, `adsLeadLabel`. Włączenie wymaga uzupełnienia polityki prywatności i sprawdzenia zgód w docelowej konfiguracji.

- Po odpowiedniej zgodzie: `phone_click` dla linku `tel:` oraz `generate_lead` dopiero po odpowiedzi `accepted: true` z endpointu.
- Przygotowanie szkicu e-maila, błędna walidacja lub błąd serwera nie są sukcesem formularza.
- Kod nie dodaje nazwiska, telefonu, e-maila ani opisu zlecenia do zdarzeń. Do GA4 przekazywana jest ścieżka strony bez parametrów zapytania. Enhanced conversions i sygnały reklamowe są wyłączone w kodzie; sprawdź również ustawienia kont, automatyczny pomiar formularzy i pozostałe tagi, aby nie dublować konwersji.
- Baner jest widoczny dopiero po konfiguracji identyfikatorów. Odrzucenie opcjonalnych plików nie blokuje formularza. Decyzję można zmienić w stopce. Konfiguracja Google Consent Mode nie zastępuje dostosowania dokumentacji prywatności ani testu rzeczywistego zachowania tagów.
- Kliknięcie telefonu nie jest potwierdzeniem odbytej rozmowy. `generate_lead` oznacza przyjęcie zapytania przez serwer, a nie sprzedaż ani potwierdzony odbiór w skrzynce.

## Przekierowania i stary WordPress

`redirects.csv` zawiera 51 mapowań: 43 adresy starego WordPressa (sitemapa Yoast z 2026-12-05) i 8 adresów wcześniejszego projektu. Pełny opis, backup i kolejność wdrożenia: `MIGRACJA_WORDPRESS.md`. `uruchomienie_LH/.htaccess` to gotowa składnia dla Apache/mod_rewrite dla konkretnych ścieżek, do połączenia z konfiguracją faktycznego hostingu. Nie zakładamy, że LH obsługuje każdy serwer identycznie — potwierdź stosowane reguły. Dla Nginx przenieś tę samą mapę do konfiguracji serwera.

**Mapa pokrywa wszystkie adresy z sitemapy WordPressa, ale nie zastępuje Search Console.** Przed migracją pobierz listę adresów z WordPressa/sitemap i Search Console. Zachowaj wartościowe artykuły oraz ich adresy lub przypisz odpowiadającą im treść. Nie przekierowuj wszystkich nieznanych URL na stronę główną i nie usuwaj istniejących wpisów bloga tylko dlatego, że nowy projekt zawiera trzy poradniki.

Reguły obejmują stare pliki projektu i zweryfikowane adresy ofertowe. W szczególności sprawdź mapowanie ogólnego `/pranie-dywanow-i-wykladzin/` na Warszawę oraz starej strony posadzek na Warszawę. Adresy `/kontakt/`, `/o-nas/`, `/cennik/`, `/pranie-tapicerki/` pozostają bez przekierowania do siebie.

W podglądzie działają pliki odsyłające HTML, ponieważ hosting statyczny nie wykonuje `.htaccess`. Dopiero wdrożone reguły Apache dają rzeczywisty serwerowy status 301. Pliki odsyłające nie są ujęte w sitemap.xml. W razie migracji mediów uwzględnij także stare adresy obrazów z WordPressa, jeśli były indeksowane lub linkowane.

## Edycja źródeł i budowanie

W `zrodla/`:

```bash
python3 scripts/build.py
python3 scripts/verify.py
```

To tworzy `dist/` w trybie podglądu z noindex. Przy pierwszym uruchomieniu obrazy zostaną skopiowane z sąsiedniego `strona/assets/`.

```bash
python3 scripts/build.py --production --out ../strona
python3 scripts/verify.py ../strona --production
```

- Treści usług: `src/data/services.py`.
- Wspólny nagłówek, stopka i okno galerii: `src/partials/`.
- Zaakceptowany wygląd głównej i artykuły bazowe: `src/templates/`.
- Rozmieszczenie sekcji, formularze i metadane pozostałych stron: `scripts/build.py`.
- Style: `src/styles-base.css` i `src/styles-seo.css`.
- Interakcje: `src/app.js`.
- Konfiguracja formularza i pomiaru: `src/site-config.js` (build kopiuje go do wynikowego katalogu, dlatego zachowaj własne ustawienia również w źródle).

Polityka prywatności pozostaje noindex i poza sitemapą także w trybie produkcyjnym. Nie blokuje to indeksowania oferty. Po uzupełnieniu dokumentu można zmienić ustawienie tej strony świadomie. Pozostałe oznaczenia `[DO UZUPEŁNIENIA]` należy usunąć dopiero po dodaniu prawdziwych danych albo usunięciu niepotrzebnego bloku.

## Kontrola przed przełączeniem domeny

Sprawdź główną, pięć ofert, cennik, kontakt i blog na komputerze oraz telefonie. Potwierdź formularz z rzeczywistym odbiorem, linki telefoniczne, wybór miasta, galerię, rozsuwane FAQ i wyszukiwarkę bloga. Sprawdź nową mapę, przekierowania i status 404. Zmierz wydajność na LH po uruchomieniu cache/kompresji; w tej pracy nie wykonano audytu Lighthouse ani pomiarów Core Web Vitals na serwerze produkcyjnym.
