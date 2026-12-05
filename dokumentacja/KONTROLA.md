# Kontrola V3 SEO — 2 grudnia 2026

## Wykonano

- Zbudowano wersję podglądową oraz produkcyjną generatorem Python; bez dodatkowych zależności.
- `node --check src/app.js` — poprawna składnia JavaScript.
- `python3 scripts/verify.py` oraz kontrola katalogu produkcyjnego z `--production` — brak błędów.
- Zweryfikowano 10 podstawowych stron, listę bloga, 3 artykuły i 404: jeden H1, unikalne title/description w limitach 60/160 znaków, canonical, prawidłowy tryb robots, brak zduplikowanych ID i niedziałających lokalnych odnośników, obrazów lub kotwic.
- Każda z 5 stron usługi ma 6–7 FAQ; liczba wpisów FAQPage odpowiada widocznym pytaniom. JSON-LD daje się odczytać.
- Sumy SHA-256 wszystkich 20 fotografii dodanych w V2 pozostają identyczne. Zachowano wszystkie 34 pliki graficzne projektu, zdjęcie główne i galerię 23 realizacji.
- W przeglądarce obejrzano główną i ofertę Warszawy na komputerze. Menu otwiera listę usług i poprawne miasta.
- W ramce o szerokości 390 px (375 px miejsca po uwzględnieniu paska przewijania) obejrzano główną i podstronę Piaseczna; nie wystąpiło poziome przewijanie. Sprawdzono menu mobilne, przejście między ofertami, domknięcie menu, domyślną usługę i miasto w formularzu.
- Sprawdzono otwieranie FAQ, powiększenie zdjęcia i przejście do następnego w galerii.
- W formularzu podglądu sprawdzono przygotowanie wiadomości z danymi testowymi: wynik jasno informuje, że nie wysłano wiadomości. Pusta próba nie tworzy szkicu. Nie wysłano e-maila.
- W blogu wyszukiwanie „ozonowanie” zwraca jeden poradnik.

## Granice weryfikacji

Nie było interpretera PHP ani dostępu do docelowej konfiguracji LH. Kod endpointu wymaga sprawdzenia składni, HTTPS/sesji, limitów i rzeczywistego odbioru poczty na LH. Nie uruchomiono GA4/Ads, nie sprawdzono rzeczywistych konwersji ani zachowania Google po konfiguracji kont. Nie wykonywano pomiarów Lighthouse/Core Web Vitals ani automatycznego testu WCAG. Mapa 301 obejmuje 51 adresów (43 ze starej sitemapy WordPressa po aktualizacji z 2026-12-05); kolejna kontrola: adresy z ruchem w Search Console. Nie potwierdzono serwerowych przekierowań na LH. Te kroki są wymienione w instrukcji.

Oznaczenia brakujących lokalnych realizacji i polityki prywatności są celowe. Przed finalnym uruchomieniem wymagają uzupełnienia albo usunięcia niepotrzebnych bloków. Nie dodano zmyślonych cen ani opinii.
