# ProSzop — V3 SEO

Rozwinięcie zaakceptowanego projektu zgodnie ze specyfikacją Bartka z 2 grudnia 2026. Strona statyczna, 10 podstawowych stron i blog z trzema artykułami. Zachowane oryginalne fotografie i charakter głównej. Aktualny przewodnik: `handoff/INSTRUKCJA_DLA_BARTKA.md`; ograniczenia i dane do uzupełnienia: `handoff/BRAKI_I_URUCHOMIENIE.md`.

## Budowanie i kontrola

```bash
python3 scripts/build.py
python3 scripts/verify.py
node --check src/app.js
```

`dist/` jest wersją podglądową z noindex, właściwą dla hostingu projektu. Zbudowanie plików na LH:

```bash
python3 scripts/build.py --production --out /wybrany/katalog/strona
python3 scripts/verify.py /wybrany/katalog/strona --production
```

Konfiguracja endpointu jest domyślnie pusta, więc formularz przygotowuje wiadomość e-mail i nie udaje wysyłki. Kod PHP i konfiguracja Apache są w `handoff/lh/`, poza statycznym katalogiem publicznego podglądu. Nie uruchomiono wysyłki ani pomiaru GA4/Ads. Nie zmieniano produkcyjnej strony lub sklepu.

Źródła treści lokalnej w `src/data/services.py`, wspólne elementy w `src/partials/`, bazowy projekt i artykuły w `src/templates/`. `scripts/build.py` składa pełny HTML, metadane, sitemapę i mapę przekierowań. `src/styles-base.css` zachowuje stylistykę zatwierdzonego V2; `src/styles-seo.css` zawiera style nowych komponentów.
