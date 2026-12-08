# Formularz PHP — konfiguracja na LH

Jeżeli formularz działa już na LH, zachowaj obecną konfigurację i backend. Poniższe kroki służą nowemu uruchomieniu kodu dołączonego do projektu.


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

