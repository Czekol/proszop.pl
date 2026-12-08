# Kontrola kompletnej paczki — 7 grudnia 2026

- Zawiera 16 stron treści, stronę 404, 51 mapowań starych adresów (43 ze starej sitemapy WordPressa, 8 ze wcześniejszego projektu), wszystkie zasoby i kompletny kod źródłowy projektu.
- Podstrony hal/garaży/magazynów i PNŚ są już zintegrowane. Nie wymagają wcześniejszych paczek.
- 93 pliki w katalogu strona/, w tym 51 plików graficznych, lokalne fonty i licencja fontu.
- Walidacja wersji produkcyjnej: 17 stron, 6 podstron usług, zero błędów. Sprawdzono lokalne odnośniki i kotwice, obecność obrazów, pojedynczy H1, title/description, canonical, robots, JSON-LD i zgodność FAQ.
- Przebudowa z dołączonego katalogu zrodla/, bez wcześniejszych paczek i bez lokalnego dist/assets: sukces. Wszystkie 93 wynikowe pliki są bajtowo identyczne z katalogiem strona/.
- Źródła src/ i scripts/ są identyczne z opublikowaną wersją projektu 7, commit f88a47ead02c156f41a74f2307cd896c772b7db1.
- Potwierdzono sumy 20 oryginalnych zdjęć wcześniejszej wersji, 2 zdjęć hal i 15 nowych WebP.
- Główny HTML i 46 dotychczasowych wspólnych zasobów są identyczne z zaakceptowaną wersją bazową projektu. Strony głównej nie zmieniano podczas przygotowania tego eksportu.
- Składnia głównego JavaScript: node --check src/app.js — poprawna.
- Mapa strony zawiera 15 adresów do indeksowania. Polityka prywatności i strona 404 pozostają noindex.
- Przy wcześniejszej publikacji tej samej wersji sprawdzono w przeglądarce podstronę PNŚ, powiększanie zdjęć, filtry galerii oraz widok mobilny. Przy pakowaniu nie zmieniano interfejsu.

## Konfiguracja pozostająca na LH

To eksport projektu, nie kopia konta hostingowego. Nie ma prywatnych danych logowania ani rzeczywistej konfiguracji Bartka. Zachowaj bieżącą stronę główną, ustawienia formularza, poczty, pomiaru i reguły serwera. Dostarczony projektowy formularz domyślnie przygotowuje e-mail. Dołączony kod PHP nie był uruchamiany na LH ani sprawdzany interpreterem PHP w tym środowisku.

W plikach pozostaje sześć oznaczonych fragmentów do uzupełnienia (lokalne realizacje i polityka prywatności); ich treść i położenie zawiera MIEJSCA_DO_UZUPELNIENIA.csv. Jeśli Bartek uzupełnił je już w witrynie, należy zachować jego aktualną wersję.

Manifest SHA256SUMS.json obejmuje wszystkie pliki paczki poza samym manifestem. Archiwum sprawdzono pod kątem integralności i zgodności wpisów z manifestem.
