#!/usr/bin/env bash
# Sprawdza, czy każdy stary adres daje 301 na właściwy nowy adres.
# Użycie:  ./sprawdz-przekierowania.sh https://proszop.pl
BASE="${1:-https://proszop.pl}"; BASE="${BASE%/}"; fail=0
check() { # stary_adres oczekiwany_cel
  out=$(curl -s -o /dev/null -m 20 -w '%{http_code} %{redirect_url}' "$BASE$1")
  code=${out%% *}; loc=${out#* }
  if [ "$code" = 301 ] && [ "$loc" = "$BASE$2" ]; then echo "OK    $1 -> $2"; else echo "BŁĄD  $1: $code ${loc:-—} (oczekiwano 301 $BASE$2)"; fail=1; fi
}
check "/o-nas/" "/#o-nas"
check "/kontakt/" "/#kontakt"
check "/galeria/" "/#realizacje"
check "/cennik/" "/#kontakt"
check "/wspolpracujemy/" "/"
check "/zaplecze-sprzetowe/" "/premium.html"
check "/metody-czyszczenia/" "/wykladziny-vlm.html"
check "/blog/" "/blog.html"
check "/jak-samodzielnie-odplamic-tapicerke/" "/blog.html"
check "/jak-czesto-trzeba-prac-tapicerke-meblowa/" "/blog.html"
check "/jak-usunac-nieprzyjemny-zapach-z-dywanu-lub-kanapy/" "/blog.html"
check "/pranie-dywanow-i-wykladzin/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/profesjonalne-czyszczenie-wykladzin-biurowych-vlm-w-warszawie-i-okolicach/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin-piaseczno/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin-nadarzyn/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin-tarczyn/" "/wykladziny-vlm.html"
check "/pranie-dywanow-i-wykladzin-gora-kalwaria/" "/wykladziny-vlm.html"
check "/pranie-wykladzin-konstancin-jeziorna/" "/wykladziny-vlm.html"
check "/pranie-tapicerki/" "/#uslugi"
check "/pranie-tapicerki-mebli-biurowych/" "/#uslugi"
check "/pranie-tapicerki-meblowej-piaseczno/" "/#uslugi"
check "/pranie-tapicerki-meblowej-nadarzyn/" "/#uslugi"
check "/pranie-tapicerki-meblowej-tarczyn/" "/#uslugi"
check "/pranie-tapicerki-meblowej-gora-kalwaria/" "/#uslugi"
check "/pranie-tapicerki-meblowej-konstancin-jeziorna/" "/#uslugi"
check "/czyszczenie-tapicerki-meblowej-lesznowola/" "/#uslugi"
check "/pranie-kanap-piaseczno/" "/#uslugi"
check "/pranie-kanap-warszawa/" "/#uslugi"
check "/pranie-tapicerki-piaseczno-lesznowola-okolice/" "/#uslugi"
check "/proszop-pl-pranie-tapicerki-piaseczno-lesznowola-okolice/" "/#uslugi"
check "/pranie-tapicerki-samochodowej-piaseczno/" "/#uslugi"
check "/pranie-i-czyszczenie-materacy/" "/#uslugi"
check "/odplamianie-i-usuwanie-moczu/" "/#uslugi"
check "/maszynowe-doczyszczanie-posadzek-i-fug/" "/#uslugi"
check "/czyszczenie-posadzek-piaseczno/" "/#uslugi"
check "/czyszczenie-posadzek-nadarzyn/" "/#uslugi"
check "/czyszczenie-posadzek-tarczyn/" "/#uslugi"
check "/czyszczenie-posadzek-warszawa-ursynow/" "/#uslugi"
check "/czyszczenie-posadzek-konstancin-jeziorna/" "/#uslugi"
check "/ozonowanie-i-likwidacja-alergenow/" "/dezynfekcja-alergeny.html"
check "/neutralizacja-niechcianych-zapachow/" "/dezynfekcja-alergeny.html"
check "/zamglawianie/" "/dezynfekcja-alergeny.html"
check "/uslugi-ddd-dezynfekcja-dezynsekcja-dozodoracja/" "/dezynfekcja-alergeny.html"
check "/ozonowanie-piaseczno/" "/dezynfekcja-alergeny.html"
check "/ozonowanie-nadarzyn/" "/dezynfekcja-alergeny.html"
check "/ozonowanie-tarczyn/" "/dezynfekcja-alergeny.html"
check "/ozonowanie-gora-kalwaria/" "/dezynfekcja-alergeny.html"
# adresy techniczne WordPressa
check "/feed/" "/blog.html"
check "/sitemap_index.xml" "/sitemap.xml"
check "/index.php" "/"
for p in /wp-login.php /xmlrpc.php /wp-json/ /comments/feed/; do
  c=$(curl -s -o /dev/null -m 20 -w '%{http_code}' "$BASE$p"); [ "$c" = 410 ] && echo "OK    $p -> 410" || { echo "BŁĄD  $p: $c (oczekiwano 410)"; fail=1; }
done
exit $fail
