# Dodawanie wpisów bloga

Blog jest statyczny. Nie ma panelu WordPress ani panelu redakcyjnego. Trzy istniejące poradniki to gotowe artykuły, a nie puste przyciski.

1. Skopiuj jeden z plików `src/templates/blog-vlm-czy-ekstrakcja.html` do nowego pliku szablonu. Zmień treść wewnątrz `<main>`, jeden H1, spis treści, sekcje, zdjęcia i teksty alternatywne. Nie zmieniaj pozostałych artykułów przy okazji.
2. Dodaj rekord nowego wpisu do listy `ARTICLES` w `scripts/build.py`: plik, docelowa ścieżka `/blog/nazwa-tematu/`, unikatowy title do 60 znaków i opis do 160 znaków. Generator przygotuje wspólny nagłówek, stopkę, canonical i dane BlogPosting.
3. Dodaj kartę wpisu w `src/templates/blog.html` z odpowiednią kategorią, nazwą, opisem i adresem. Zaktualizuj początkowy licznik artykułów. W razie nowej kategorii dodaj jej filtr. Wyszukiwanie działa lokalnie po widocznych tekstach kart.
4. Opcjonalnie wymień kartę na stronie głównej. Buduj i sprawdzaj wynik zgodnie z instrukcją wdrożenia. Zmień w `scripts/verify.py` oczekiwaną liczbę stron bloga, gdy świadomie dodajesz artykuł.
5. Uzupełniaj treść doświadczeniem firmy, zdjęciami i odpowiedziami klientów. Nie kopiuj całych artykułów z innych stron. Nie dodawaj niepotwierdzonych obietnic efektu ani informacji o wykonanych realizacjach.

Przy bezpośredniej edycji gotowego HTML pamiętaj również o karcie na liście, sitemapie, canonical i metadanych. Generator ułatwia utrzymanie spójności tych elementów.
