#!/usr/bin/env python3
"""Test po wdrożeniu: czy stare adresy dają 301 na właściwe nowe (mapa z dokumentacja/PRZEKIEROWANIA.csv).
Użycie:  python3 zrodla/scripts/sprawdz_przekierowania.py https://proszop.pl
Zwraca kod 1, jeśli którykolwiek test nie przeszedł. Tylko biblioteka standardowa."""
import csv, sys, http.client
from pathlib import Path
from urllib.parse import urlsplit
base = (sys.argv[1] if len(sys.argv) > 1 else 'https://proszop.pl').rstrip('/')
u = urlsplit(base); Conn = http.client.HTTPSConnection if u.scheme == 'https' else http.client.HTTPConnection
def get(path):
    c = Conn(u.netloc, timeout=20); c.request('GET', path, headers={'User-Agent': 'proszop-redirect-check'})
    r = c.getresponse(); r.read(); h = dict(r.getheaders()); c.close(); return r.status, h
def norm(loc):  # Location może być bezwzględny albo względny
    return loc[len(base):] if loc.startswith(base) else loc
rows = list(csv.DictReader((Path(__file__).resolve().parents[2] / 'dokumentacja/PRZEKIEROWANIA.csv').open(encoding='utf-8')))
fail = 0
def check(label, ok, detail=''):
    global fail
    print(('OK    ' if ok else 'BŁĄD  ') + label + (f'  {detail}' if detail and not ok else '')); fail += (not ok)
for r in rows:
    if r['stary_adres'] == '/index.html': continue
    s, h = get(r['stary_adres']); loc = norm(h.get('Location', ''))
    check(f"{r['stary_adres']} -> {r['nowy_adres']}", s == 301 and loc == r['nowy_adres'], f"(jest: {s} {loc or '-'})")
for p, want in [('/feed/', '/blog/'), ('/sitemap_index.xml', '/sitemap.xml'), ('/index.php', '/'), ('/?s=test', '/')]:
    s, h = get(p); loc = norm(h.get('Location', '')); check(f'{p} -> {want}', s == 301 and loc == want, f'(jest: {s} {loc or "-"})')
for p in ['/wp-login.php', '/xmlrpc.php', '/wp-json/', '/wp-admin/', '/comments/feed/']:
    s, _ = get(p); check(f'{p} -> 410', s == 410, f'(jest: {s})')
for p in ['/', '/cennik/', '/kontakt/', '/o-nas/', '/blog/', '/pranie-tapicerki/']:
    s, _ = get(p); check(f'{p} -> 200 (bez przekierowania)', s == 200, f'(jest: {s})')
s, _ = get('/to-nie-istnieje-123/'); check('nieznany adres -> 404 (nie strona główna)', s == 404, f'(jest: {s})')
s, h = get('/'); print('INFO  X-Robots-Tag na stronie głównej:', h.get('X-Robots-Tag', 'brak (indeksowanie dozwolone)'))
print(f"\n{'WSZYSTKO OK' if not fail else str(fail) + ' test(ów) nie przeszło'}"); sys.exit(1 if fail else 0)
