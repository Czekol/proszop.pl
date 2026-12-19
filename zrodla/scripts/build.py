#!/usr/bin/env python3
"""Reproducible, dependency-free static build. Preview by default; --production for LH."""
from pathlib import Path
import argparse, csv, datetime, hashlib, html, importlib.util, json, re, shutil
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
SPEC=importlib.util.spec_from_file_location('services',SRC/'data/services.py')
DATA=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(DATA)
SERVICES=DATA.SERVICES
HALLS_SPEC=importlib.util.spec_from_file_location('halls',SRC/'data/halls.py')
HALLS=importlib.util.module_from_spec(HALLS_SPEC); HALLS_SPEC.loader.exec_module(HALLS)
MEDIA_SPEC=importlib.util.spec_from_file_location('media',SRC/'data/media.py')
MEDIA=importlib.util.module_from_spec(MEDIA_SPEC); MEDIA_SPEC.loader.exec_module(MEDIA)
BASE='https://proszop.pl'
VERSION='20261219-v4'
PHOTOS={p['file']:p for p in json.loads((ROOT/'photos-2026-11-30.json').read_text())['photos']}
NEW_PHOTOS=json.loads((ROOT/'photos-2026-12-07.json').read_text())['photos']
PHOTOS.update({p['file']:p for p in NEW_PHOTOS})
WEBP_REPLACEMENTS={p['replaces']:p['file'] for p in NEW_PHOTOS if p.get('replaces')}
e=html.escape

def clean(s):return html.unescape(re.sub('<[^>]+>','',s)).strip()
def partial(n):return (SRC/'partials'/n).read_text()
def template(n):return (SRC/'templates'/n).read_text()
def main_of(s):return re.search(r'<main[^>]*>(.*?)</main>',s,re.S).group(1)
def section(s,ident):return re.search(r'<section id="'+ident+r'".*?</section>',s,re.S).group(0)
LINKS={
 'index.html':'/','wykladziny-vlm.html':'/pranie-wykladzin-warszawa/',
 'premium.html':'/#premium','dezynfekcja-alergeny.html':'/#ozonowanie',
 'blog.html':'/blog/','blog-vlm-biuro-hotel.html':'/blog/jak-zaplanowac-czyszczenie-vlm/',
 'blog-vlm-czy-ekstrakcja.html':'/blog/vlm-czy-ekstrakcja/',
 'blog-ozonowanie-alergeny.html':'/blog/ozonowanie-zamglawianie-alergeny/'
}
def links(s):
 for old,new in LINKS.items():
  # When a legacy destination has an anchor, avoid introducing a second one.
  s=re.sub(r'(?P<prefix>(?:href|src|data-image)=")'+re.escape(old)+r'(?P<tail>[^\"]*)"',lambda m:m['prefix']+(new.split('#')[0]+m['tail'] if '#' in new and m['tail'].startswith('#') else new+m['tail'])+'"',s)
 s=re.sub(r'((?:src|href|data-image)=")assets/',r'\1/assets/',s)
 return s

# Widoczne na stronach uslug oznaczenia [DO UZUPELNIENIA] (opisy lokalnych realizacji). Wylaczone 2026-12-09; ustaw True, gdy chcesz je przywrocic.
SHOW_EDITOR_NOTES=False

def image(file,loading='lazy',extra=''):
 p=PHOTOS[file]
 return f'<img src="/{p["src"]}" alt="{e(p["alt"])}" width="{p["width"]}" height="{p["height"]}" loading="{loading}" decoding="async" {extra}>'
def gallery_card(file):
 p=PHOTOS[file]; pos=f' style="object-position:{e(p.get("position","center"))}"'
 return f'<a class="gallery-item {"gallery-contain" if p.get("contain") else ""}" href="/{p["src"]}" data-category="{p["category"]}" data-image="/{p["src"]}" data-caption="{e(p["title"]+" — "+p["subtitle"])}">{image(file,extra=pos)}<span><strong>{e(p["title"])}</strong><span>{e(p["subtitle"])}</span></span><span class="enlarge">Powiększ zdjęcie</span></a>'
def breadcrumb(label,blog=False):
 return '<nav class="breadcrumb container" aria-label="Ścieżka nawigacji"><a href="/">Strona główna</a><span aria-hidden="true">/</span>'+('<a href="/blog/">Blog</a><span aria-hidden="true">/</span>' if blog else '')+f'<span aria-current="page">{e(label)}</span></nav>'
def page_hero(label,title,lead):
 return breadcrumb(label)+f'<header class="plain-hero container"><p class="eyebrow">PROSZOP · {e(label.upper())}</p><h1>{title}</h1><p class="page-lead">{lead}</p></header>'
SERVICE_OPTIONS=[('tapicerka','Tapicerka meblowa · Piaseczno'),('dywany','Dywany · Piaseczno'),('materace','Materace · Piaseczno'),('wykladziny','Wykładziny — VLM / ekstrakcja'),('posadzki','Posadzki, fugi i polimeryzacja'),('premium','Usługa premium — MI 39-23'),('ozonowanie','Ozonowanie / zamgławianie / higiena'),('inne','Kilka usług / inne')]
def form(kind='',city=''):
 opts='<option value="">Wybierz usługę</option>'+''.join(f'<option value="{v}"'+(' selected' if v==kind else '')+f'>{e(t)}</option>' for v,t in SERVICE_OPTIONS)
 return f'''<form id="quote-form" class="quote-form" data-quote-form>
<h3>Zapytaj o swoją usługę</h3><p class="form-note">Wycena indywidualna. Opisz zakres, a ustalimy potrzebne informacje.</p>
<div class="form-grid"><div><label for="name">Imię i nazwisko</label><input id="name" name="name" autocomplete="name" required minlength="2" maxlength="100"></div><div><label for="phone">Telefon</label><input id="phone" name="phone" type="tel" autocomplete="tel" required minlength="7" maxlength="25" placeholder="np. 600 000 000"></div><div><label for="email">E-mail</label><input id="email" name="email" type="email" autocomplete="email" required maxlength="254"></div></div>
<label for="service">Usługa</label><select id="service" name="service" required>{opts}</select>
<label for="city">Miejscowość</label><input id="city" name="city" autocomplete="address-level2" placeholder="np. Piaseczno" value="{e(city)}" required minlength="2" maxlength="100">
<label for="description">Opis zlecenia</label><textarea id="description" name="description" rows="4" required minlength="10" maxlength="3500" placeholder="Co wyczyścić, przybliżony metraż lub wymiary, zabrudzenia i dogodny termin?"></textarea><p class="field-help">Zdjęcia możesz przesłać osobno na info@proszop.pl.</p>
<div class="form-honeypot" aria-hidden="true"><label for="website">Pozostaw puste</label><input id="website" name="website" tabindex="-1" autocomplete="off"></div>
<label class="consent-row"><input type="checkbox" name="consent" required><span>Proszę o kontakt w sprawie zapytania. Zapoznałem/am się z <a href="/polityka-prywatnosci/">polityką prywatności</a> i informacją o przetwarzaniu danych przez PROSZOP sp. z o.o.</span></label>
<button class="button primary" type="submit" id="quote-submit">Przygotuj wiadomość</button><p class="form-note" id="form-mode-note">W podglądzie wiadomość nie jest wysyłana automatycznie. Możesz przygotować ją do wysłania ze swojej poczty.</p>
<p id="form-status" class="form-status" role="status" aria-live="polite"></p>
<div id="quote-result" class="quote-result" hidden><strong>Treść wiadomości jest gotowa.</strong><p>Zapytanie nie zostało wysłane. Otwórz swoją pocztę, dołącz zdjęcia i wyślij wiadomość do info@proszop.pl.</p><a id="email-draft" class="button secondary" href="mailto:info@proszop.pl">Otwórz wiadomość e-mail</a><button type="button" id="copy-quote" class="text-button">Kopiuj treść zapytania</button><span id="copy-status" role="status"></span></div>
<noscript><p>Formularz wymaga JavaScript. Napisz na <a href="mailto:info@proszop.pl">info@proszop.pl</a> lub zadzwoń: <a href="tel:+48669002969">669 002 969</a>.</p></noscript>
</form>'''
def contact(kind='',city='',ident='zapytanie'):
 return f'''<section id="{ident}" class="contact-section service-contact"><div class="container contact-grid"><div class="contact-copy"><p class="eyebrow">WYCEŃMY TWÓJ ZAKRES</p><h2>Opowiedz nam,<br>co wyczyścić.</h2><p>Podaj miejscowość, powierzchnię lub wymiary i opisz zabrudzenia. Zakres, cenę i termin ustalimy przed pracą.</p><a class="big-phone" href="tel:+48669002969">669 002 969</a><a class="contact-email" href="mailto:info@proszop.pl">info@proszop.pl</a><div class="coverage"><strong>Wycena indywidualna.</strong><p>Warszawa · Piaseczno i okolice<br>Warunki dojazdu potwierdzamy przy zapytaniu.</p><a class="text-link" href="/cennik/">Od czego zależy cena? →</a></div></div>{form(kind,city)}</div></section>'''
def faq_markup(faq):
 return '<section class="faq-section section container"><div><p class="eyebrow">PYTANIA PRZED USŁUGĄ</p><h2>Ustalmy szczegóły.</h2><p>Masz inne pytanie?<br><a href="tel:+48669002969">Zadzwoń: 669 002 969</a></p></div><div class="faq-list">'+''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in faq)+'</div></section>'
def faq_schema(faq):
 return {'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in faq]}
def premium_block():
 return '''<section id="premium" class="premium-teaser"><div class="container premium-grid"><div><p class="eyebrow">PROSZOP PREMIUM · MI 39-23</p><h2>Technologia wspiera<br>dobrze dobraną metodę.</h2><p>Pracujemy również maszynami mikroimpulsacyjnymi MicroPulse MI 39-23. Wariant premium to ocena powierzchni, dobór osprzętu i uzgodniony zakres pracy — zastosowanie konkretnej maszyny zależy od podłoża oraz zaleceń producenta.</p><p>Przed wyceną omawiamy cel, spodziewany efekt i ograniczenia. Premium nie oznacza obietnicy usunięcia każdego śladu.</p><a class="button secondary" href="#zapytanie">Zapytaj o zakres premium</a></div><figure class="premium-work-photo">'''+image('czyszczenie-wykladzin-polregio-vlm-micropulse-warszawa.jpg')+'''<figcaption><strong>MI 39-23 w pracy</strong><span>Zdjęcie z portfolio ProSzop · czyszczenie wykładziny</span></figcaption></figure></div></section>'''

def service_page(s):
 # New photographs are confined to subpages. HOME retains its original references.
 s={**s,'photo':WEBP_REPLACEMENTS.get(s['photo'],s['photo']),
    'gallery':[WEBP_REPLACEMENTS.get(f,f) for f in s['gallery']]+MEDIA.SERVICE_PHOTOS.get(s['slug'],[])}
 city=s['city']; kind=s['kind']; pair=[p for p in SERVICES if p['kind']==kind and p['slug']!=s['slug']]
 switch=f'<div class="city-switch" aria-label="Obszar usługi"><span aria-current="page">{city}</span>'+''.join(f'<a href="/{p["slug"]}/">{p["city"]} →</a>' for p in pair)+'</div>'
 fig='contain' if PHOTOS[s['photo']].get('contain') or PHOTOS[s['photo']]['height']>PHOTOS[s['photo']]['width'] else ''
 body=breadcrumb(s['h1'])+f'''<section class="service-hero container"><div><p class="eyebrow">{e(s['eyebrow'])}</p><h1>{e(s['h1'])}</h1><p class="page-lead">{e(s['lead'])}</p><div class="hero-actions"><a class="button primary" href="#zapytanie">Zapytaj o wycenę</a><a class="button secondary" href="tel:+48669002969">669 002 969</a></div>{switch}</div><figure class="service-hero-photo {fig}">{image(s['photo'],loading='eager',extra='fetchpriority="high"')}<figcaption>{e(PHOTOS[s['photo']]['title'])} · zdjęcie z portfolio ProSzop</figcaption></figure></section>'''
 body+=f'<section class="section container"><div class="intro-copy"><p class="eyebrow">ZAKRES USŁUGI</p><h2>{e(s["intro_title"])}</h2><p>{e(s["intro"])}</p></div><div class="detail-grid scope-grid">'+''.join(f'<article id="{anchor}"><h3>{e(title)}</h3><p>{e(txt)}</p></article>' for anchor,title,txt in s['scope'])+'</div></section>'
 body+=f'<section class="local-section section"><div class="container local-grid"><div><p class="eyebrow">{city.upper()} · ORGANIZACJA I DOJAZD</p><h2>{e(s["local_title"])}</h2></div><div><p>{e(s["local"])}</p><div class="service-price"><strong>Wycena indywidualna</strong><p>{e(s["price"])}</p><a class="text-link" href="#zapytanie">Opisz zlecenie →</a><br><a class="text-link" href="/cennik/">Zobacz, co wpływa na cenę →</a></div></div></div></section>'
 body+=f'<section class="section container"><div class="section-heading"><div><p class="eyebrow">KROK PO KROKU</p><h2>{e(s["method_title"])}</h2></div></div><ol class="work-steps">'+''.join(f'<li><span>{i:02}</span><div><h3>{e(t)}</h3><p>{e(p)}</p></div></li>' for i,(t,p) in enumerate(s['steps'],1))+'</ol></section>'
 if kind!='tapicerka':body+=premium_block()
 body+='<section class="section container service-gallery"><div class="section-heading"><div><p class="eyebrow">NASZA PRACA W PRAKTYCE</p><h2>Zobacz wybrane realizacje.</h2></div><a class="text-link" href="/o-nas/#realizacje">Cała galeria →</a></div><p class="service-gallery-note">Zdjęcia z portfolio ProSzop pokazują pracę zespołu i wybrane efekty. Nie przypisujemy im lokalizacji, której nie potwierdzono.</p><div class="gallery-grid">'+''.join(gallery_card(f) for f in s['gallery'])+'</div>'
 if SHOW_EDITOR_NOTES and (city=='Piaseczno' or kind=='posadzki'):body+=f'<p class="editor-note">[DO UZUPEŁNIENIA: opis konkretnej realizacji — {e(city)}, zakres prac, potwierdzona lokalizacja i zdjęcie.]</p>'
 body+='</section>'
 if kind=='posadzki':body+='<div class="container"><aside class="halls-service-link"><h2>Planujesz mycie garażu, hali lub magazynu?</h2><p>Poznaj osobny zakres dla dużych powierzchni: przygotowanie obiektu, organizacja ruchu i mycie etapami.</p><a class="text-link" href="/mycie-hal-garazy-magazynow/">Maszynowe mycie hal, garaży i magazynów</a></aside></div>'
 if kind=='tapicerka':body+='''<div class="container"><aside class="pns-service-link"><p class="eyebrow">PROSZOP W MEDIACH</p><h2>O tapicerce i materacach również w TVP2.</h2><p>Adam Zadruski występował w „Pytaniu na Śniadanie”, w materiałach o czyszczeniu kanap i materacy. Zobacz kadry z programu oraz zdjęcia ze studia.</p><a class="text-link" href="/proszop-w-pytaniu-na-sniadanie/">Zobacz ProSzop w PNŚ</a></aside></div>'''
 body+=related_reads('Przeczytaj też','SERVICE:'+kind,city)
 body+=faq_markup(s['faq'])+contact(kind,city)
 schema=[{'@type':'Service','@id':BASE+'/'+s['slug']+'/#service','name':s['h1'],'serviceType':s['h1'],'provider':{'@id':BASE+'/#firma'},'areaServed':{'@type':'City','name':city},'url':BASE+'/'+s['slug']+'/','description':s['lead']},faq_schema(s['faq'])]
 return body,schema

HOME=main_of(template('index.html'))
GALLERY=section(HOME,'realizacje')
ABOUT=section(HOME,'o-nas')
def homepage():
 h=HOME
 h=h.replace('<div class="special-services">',partial('halls-teaser.html')+'<div class="special-services">',1)
 h=h.replace('<span>Mniej wilgoci.</span></h1>','<span>Mniej wilgoci.</span><span class="hero-area">Warszawa · Piaseczno</span></h1>')
 h=h.replace('<button class="text-button" data-service="tapicerka">Poznaj usługę <span aria-hidden="true">+</span></button>','<p class="service-city">PIASECZNO</p><a class="text-button" href="/pranie-tapicerki/">Poznaj usługę →</a>')
 h=h.replace('<button class="text-button" data-service="dywany">Poznaj usługę <span aria-hidden="true">+</span></button>','<p class="service-city">PIASECZNO · TAKŻE MATERACE</p><a class="text-button" href="/pranie-tapicerki/">Poznaj usługę →</a>')
 h=h.replace('<button class="text-button" data-service="posadzki">Poznaj usługę <span aria-hidden="true">+</span></button>','<div class="city-links"><a href="/doczyszczanie-posadzek-warszawa/">Warszawa →</a><a href="/doczyszczanie-posadzek-piaseczno/">Piaseczno →</a></div>')
 h=re.sub(r'<a class="text-button" href="wykladziny-vlm.html">Poznaj usługę.*?</a>','<div class="city-links"><a href="/pranie-wykladzin-warszawa/">Warszawa →</a><a href="/pranie-wykladzin-piaseczno/">Piaseczno →</a></div>',h,flags=re.S)
 h=h.replace('<section class="premium-teaser">','<section id="premium" class="premium-teaser">')
 h=h.replace('<a class="button secondary" href="premium.html">Poznaj usługi premium</a>','<a class="button secondary" href="/pranie-wykladzin-warszawa/#premium">Poznaj zakres premium</a>')
 h=h.replace('href="https://proszop.pl/o-nas/" target="_blank" rel="noopener"','href="/o-nas/"')
 h=h.replace('<button class="button primary" data-quote="wykladziny">Porozmawiajmy o Twoim obiekcie</button>','<a class="button primary" href="/kontakt/?usluga=wykladziny#zapytanie">Porozmawiajmy o Twoim obiekcie</a>')
 h=re.sub(r'<form id="quote-form".*?</form>',lambda m:form(),h,flags=re.S)
 hygiene='''<section id="ozonowanie" class="hygiene-section section"><div class="container hygiene-grid"><div><p class="eyebrow">HIGIENA WNĘTRZ · DOBÓR DO CELU</p><h2>Ozonowanie, zamgławianie<br>i ograniczanie alergenów.</h2><p>Najpierw ustalamy źródło problemu. Czyszczenie tekstyliów, dezynfekcja i praca nad zapachem to różne zakresy. Zamgławianie dobieramy do przeznaczenia preparatu i jego instrukcji.</p><p>Ozonowanie nie zastępuje usunięcia kurzu ani źródła zabrudzeń. Wymaga wyłączenia pomieszczeń z użytkowania i sprawdzenia warunków bezpiecznego powrotu. Zakres oraz przygotowanie omawiamy indywidualnie.</p><div class="hero-actions"><a class="button primary" href="/kontakt/?usluga=ozonowanie#zapytanie">Zapytaj o higienę wnętrza</a><a class="text-link" href="/blog/ozonowanie-zamglawianie-alergeny/">Przeczytaj poradnik →</a></div></div><figure class="hygiene-photo">'''+image('zamglawianie-pomieszczenia-proszop.jpg')+'''<figcaption>Zamgławianie pomieszczenia · realizacja ProSzop</figcaption></figure></div></section>'''
 h=h.replace('<section class="section container blog-home">',hygiene+'<section class="section container blog-home">')
 reviews='''<section class="section container reviews-store"><article><p class="eyebrow">POZNAJ OPINIE KLIENTÓW</p><h2>Sprawdź ProSzop w Google.</h2><p>Przed wyborem wykonawcy warto poznać doświadczenia innych klientów. Przejdź do wyników Google i odszukaj profil naszej firmy.</p><a class="text-link" href="https://www.google.pl/search?q=pranie+dywan%C3%B3w+wyk%C5%82adzin+piaseczno+warszawa+proszop.pl" target="_blank" rel="noopener">Znajdź opinie w Google ↗</a></article><article><p class="eyebrow">SKLEP PROSZOP</p><h2>Środki do dalszej pielęgnacji.</h2><p>W naszym sklepie znajdziesz profesjonalną chemię i akcesoria do czyszczenia. Zapytaj o dobór produktu do swojej powierzchni.</p><a class="text-link" href="https://sklep-proszop.pl/" target="_blank" rel="noopener">Przejdź do sklepu ↗</a></article></section>'''
 h=h.replace('<section id="kontakt"',reviews+'<section id="kontakt"')
 faqs=[(clean(q),clean(a)) for q,a in re.findall(r'<details><summary>(.*?)</summary><p>(.*?)</p></details>',h,re.S)]
 return h,[faq_schema(faqs)]

def halls_page():
 body=main_of(template('mycie-hal-garazy-magazynow.html'))
 quote=form('posadzki')
 quote=quote.replace('>Posadzki, fugi i polimeryzacja</option>','>Mycie hal, garaży i magazynów</option>')
 quote=quote.replace('Zapytaj o swoją usługę','Zapytaj o mycie posadzki')
 quote=quote.replace('Co wyczyścić, przybliżony metraż lub wymiary, zabrudzenia i dogodny termin?','Np. garaż, około 800 m², posadzka betonowa, piasek i ślady opon. Preferowany termin i godziny dostępu…')
 quote=quote.replace('W podglądzie wiadomość nie jest wysyłana automatycznie. Możesz przygotować ją do wysłania ze swojej poczty.','Przygotuj treść zapytania, a następnie wyślij ją ze swojej poczty. Samo wypełnienie formularza nie wysyła wiadomości.')
 body=body.replace('<!-- HALLS_FORM -->',quote)
 body=body.replace('<!-- HALLS_FAQ -->',faq_markup(HALLS.FAQ).replace('<section class="faq-section section container">','<section id="pytania" class="faq-section section container halls-faq">',1))
 schema=[{'@type':'Service','@id':BASE+HALLS.PATH+'#service','name':'Maszynowe mycie hal, garaży i magazynów','serviceType':'Maszynowe mycie posadzek w halach, garażach i magazynach','provider':{'@id':BASE+'/#firma'},'areaServed':[{'@type':'City','name':'Warszawa'},{'@type':'City','name':'Piaseczno'}],'url':BASE+HALLS.PATH,'description':HALLS.DESCRIPTION},faq_schema(HALLS.FAQ)]
 return body,schema

def cennik():
 h=page_hero('Cennik','Dobra wycena zaczyna się<br>od konkretów.','Każde zlecenie wyceniamy indywidualnie. Poznaj czynniki, które wpływają na koszt, i prześlij opis swojej powierzchni.')
 cards=[('Tapicerka, dywany i materace','Piaseczno','Liczba i wielkość mebli, wymiary, tkanina, plamy i dostęp do czyszczonych elementów.','tapicerka',[('/pranie-tapicerki/','Zakres w Piasecznie')]),('Wykładziny · VLM i ekstrakcja','Warszawa i Piaseczno','Metraż, rodzaj wykładziny, intensywność zabrudzeń, odplamianie, wybrana metoda i harmonogram obiektu.','wykladziny',[('/pranie-wykladzin-warszawa/','Warszawa'),('/pranie-wykladzin-piaseczno/','Piaseczno')]),('Posadzki, fugi i polimeryzacja','Warszawa i Piaseczno','Rodzaj i stan podłogi, spoiny, stare powłoki, zakres zabezpieczenia, metraż oraz czas wyłączenia powierzchni.','posadzki',[('/doczyszczanie-posadzek-warszawa/','Warszawa'),('/doczyszczanie-posadzek-piaseczno/','Piaseczno')]),('Ozonowanie i higiena wnętrz','Zakres i dojazd do ustalenia','Cel usługi, wielkość i układ pomieszczeń, źródło problemu, przygotowanie i warunki powrotu do użytkowania.','ozonowanie',[('/#ozonowanie','Ozonowanie i zamgławianie')]),('ProSzop Premium · MI 39-23','Dobór technologii do powierzchni','Ocena podłoża, dobrany osprzęt, uzgodniona praca nad zabrudzeniami i organizacja realizacji.','premium',[('/pranie-wykladzin-warszawa/#premium','Zakres premium')])]
 cards.insert(3,('Hale, garaże i magazyny','Warszawa, Piaseczno i okolice','Metraż, rodzaj posadzki, zabrudzenia, przeszkody, dostęp do powierzchni i podział prac na strefy.','posadzki',[(HALLS.PATH,'Zakres i organizacja mycia')]))
 h+='<section class="section container"><div class="pricing-intro"><h2>Co obejmuje ustalenie ceny?</h2><p>Przed realizacją potwierdzamy zakres usługi, dojazd i ewentualne prace dodatkowe. Jeśli ocena na miejscu zmienia proponowany zakres, omawiamy to przed rozpoczęciem tych prac.</p></div><div class="pricing-grid">'
 for title,area,desc,kind,paths in cards:
  h+=f'<article class="pricing-card"><p class="eyebrow">{e(area.upper())}</p><h2>{e(title)}</h2><span class="price-label">Wycena indywidualna</span><p>{e(desc)}</p><div class="city-links">'+''.join(f'<a href="{url}">{label} →</a>' for url,label in paths)+f'</div><a class="button secondary" href="/kontakt/?usluga={kind}#zapytanie">Zapytaj o cenę</a></article>'
 h+='</div></section>'+contact()
 return h

def about():
 h=page_hero('O nas','Za czystością<br>stoją ludzie.','ProSzop to zespół pracujący w domach, biurach i obiektach. Od 2016 roku dobieramy metody czyszczenia do materiału, zabrudzeń i potrzeb użytkowników.')
 h+='''<section class="section container about-detail"><div><p class="eyebrow">ADAM ZADRUSKI · ZAŁOŻYCIEL PROSZOP</p><h2>Praktyka, która pomaga<br>wybrać właściwą metodę.</h2><p>ProSzop powstał w 2016 roku. Łączymy czyszczenie tapicerki, dywanów, wykładzin i podłóg z oceną materiału oraz organizacją pracy na miejscu.</p><p>Szczególnie dużo uwagi poświęcamy czyszczeniu niskowilgotnościowemu VLM w obiektach. W zależności od powierzchni stosujemy również ekstrakcję i metody łączone. W zapleczu mamy maszyny mikroimpulsacyjne MI 39-23.</p><p>Obsługujemy Warszawę, Piaseczno i południe aglomeracji. Przed przyjęciem zlecenia omawiamy zakres i możliwy efekt. Poniżej pokazujemy prawdziwe zdjęcia przekazane przez nasz zespół.</p><a class="button primary" href="/kontakt/">Porozmawiajmy o Twoim wnętrzu</a></div><img src="/assets/adam.jpg" alt="Adam Zadruski, założyciel ProSzop" width="1024" height="845" loading="lazy"></section>'''
 h+=partial('pns-teaser.html')
 gallery=GALLERY
 for old,new in WEBP_REPLACEMENTS.items():
  gallery=gallery.replace(PHOTOS[old]['src'],PHOTOS[new]['src'])
 added=''.join(gallery_card(p['file']) for p in NEW_PHOTOS if p['category']!='media' and not p.get('replaces'))
 gallery=gallery.replace('<div id="gallery-grid" class="gallery-grid">','<div id="gallery-grid" class="gallery-grid">'+added,1)
 count=len(re.findall(r'class="gallery-item(?: |")',gallery))
 gallery=re.sub(r'(<p id="gallery-count"[^>]*>).*?(</p>)',lambda m:m[1]+f'{count} zdjęć z realizacji'+m[2],gallery)
 h+=gallery
 h+='''<section class="section container"><div class="section-heading"><div><p class="eyebrow">POZNAJ NASZE SPECJALIZACJE</p><h2>Jeden zespół.<br>Różne powierzchnie.</h2></div></div><div class="related-services"><a href="/pranie-wykladzin-warszawa/">Wykładziny w Warszawie</a><a href="/pranie-wykladzin-piaseczno/">Wykładziny w Piasecznie</a><a href="/pranie-tapicerki/">Tapicerka i dywany</a><a href="/doczyszczanie-posadzek-warszawa/">Posadzki i fugi</a></div></section>'''
 return h

def media_page():
 body=main_of(template('proszop-w-pytaniu-na-sniadanie.html'))
 for token,file in MEDIA.PHOTOS.items():
  p=PHOTOS[file];is_hero=token=='HERO'
  caption=e(p['subtitle'])
  if token.startswith('PORTRAIT_') or token=='BACKSTAGE':caption='<strong>'+e(p['title'])+'</strong>'+caption
  photo=f'''<figure class="pns-photo"><a class="gallery-item pns-photo-link" href="/{p['src']}" data-image="/{p['src']}" data-category="media" data-caption="{e(p['title']+' — '+p['subtitle'])}" aria-label="Powiększ: {e(p['alt'])}">{image(file,loading='eager' if is_hero else 'lazy',extra='fetchpriority="high"' if is_hero else '')}<span class="enlarge">Powiększ zdjęcie</span></a><figcaption>{caption}</figcaption></figure>'''
  body=body.replace('<!-- PHOTO_'+token+' -->',photo)
 return body,[{'@type':'Person','@id':BASE+'/o-nas/#adam-zadruski','name':'Adam Zadruski','url':BASE+'/o-nas/','worksFor':{'@id':BASE+'/#firma'}}]

def contact_page():
 return page_hero('Kontakt','Porozmawiajmy<br>o Twoim zleceniu.','Zadzwoń, napisz e-mail lub przygotuj zapytanie. Zdjęcia, lokalizacja i przybliżone wymiary pomogą nam określić zakres oraz cenę.')+'''<section class="container section contact-details"><div class="detail-grid"><article><h2 class="contact-small-heading">Kontakt</h2><p><a href="tel:+48669002969">669 002 969</a><br><a href="mailto:info@proszop.pl">info@proszop.pl</a></p></article><article><h2 class="contact-small-heading">Dane firmy</h2><p>PROSZOP sp. z o.o.<br>ul. Postępu 25ZZI/2<br>05-552 Wola Mrokowska</p></article><article><h2 class="contact-small-heading">Obszar dojazdu</h2><p>Warszawa, Piaseczno, Lesznowola, Mroków, Wola Mrokowska, Nadarzyn, Raszyn i Konstancin-Jeziorna. Dostępność usługi i termin potwierdzamy dla wskazanego adresu.</p></article></div></section>'''+contact()

def privacy():
 return page_hero('Polityka prywatności','Prywatność<br>i pliki cookies.','Informacje o danych przekazywanych przy kontakcie z PROSZOP sp. z o.o. oraz ustawieniach pomiaru na stronie.')+'''<article class="container privacy-copy"><p class="editor-note">[DO UZUPEŁNIENIA PRZED PUBLIKACJĄ: potwierdzenie administratora infrastruktury, okresów przechowywania, faktycznie włączonych usług pomiarowych i zasad przekazywania danych. Niniejszą treść należy dostosować do ostatecznej konfiguracji serwera.]</p>
<h2>1. Kto odpowiada za dane?</h2><p>Administratorem danych związanych z zapytaniami jest PROSZOP sp. z o.o., ul. Postępu 25ZZI/2, 05-552 Wola Mrokowska. W sprawach prywatności skontaktuj się przez <a href="mailto:info@proszop.pl">info@proszop.pl</a> lub telefonicznie: <a href="tel:+48669002969">669 002 969</a>.</p>
<h2>2. Kontakt i zapytanie o usługę</h2><p>W formularzu prosimy o imię i nazwisko, telefon, e-mail, usługę, miejscowość i opis zlecenia. Wykorzystujemy je do odpowiedzi, przygotowania wyceny i ustalenia realizacji. Nie wpisuj danych wrażliwych ani informacji o zdrowiu. Przekazanie danych jest dobrowolne, ale brak danych kontaktowych uniemożliwi odpowiedź.</p><p>Gdy pytasz o usługę w celu jej zamówienia, podstawą jest podjęcie działań przed zawarciem umowy na Twoje żądanie (art. 6 ust. 1 lit. b RODO). Inna korespondencja może być obsługiwana na podstawie prawnie uzasadnionego interesu polegającego na udzieleniu odpowiedzi i prowadzeniu kontaktu (art. 6 ust. 1 lit. f RODO). Pole potwierdzenia pod formularzem nie jest zgodą na marketing.</p><p>W podglądzie, gdy wysyłka serwerowa jest wyłączona, wpisane dane pozostają w przeglądarce do chwili skorzystania z własnej poczty. Po uruchomieniu wysyłki internetowej trafiają przez połączenie HTTPS do obsługi formularza i na firmową skrzynkę. Formularz wyświetla informację o aktualnym sposobie działania.</p>
<h2>3. Odbiorcy i okres przechowywania</h2><p>Dostęp do danych mają upoważnione osoby obsługujące zapytania. W obsłudze infrastruktury mogą uczestniczyć dostawcy hostingu, poczty i wsparcia technicznego w zakresie koniecznym do wykonania ich usług.</p><p>[DO UZUPEŁNIENIA: wykaz rzeczywiście używanych dostawców, okres przechowywania nieprzyjętych ofert i korespondencji oraz zasady archiwizacji. Osobno należy określić obowiązki związane z zawartymi umowami i dokumentacją rozliczeniową.]</p><p>Mechanizm ochrony formularza może czasowo przechowywać techniczne informacje potrzebne do ograniczania nadużyć, w tym skrót adresu IP. Logi serwera i ich retencja zależą od ustawień hostingu. Nie są przekazywane w treści zdarzeń analitycznych formularza.</p>
<h2>4. Twoje prawa</h2><p>W granicach wynikających z przepisów możesz żądać dostępu do danych, ich sprostowania, usunięcia lub ograniczenia przetwarzania. Możesz wnieść sprzeciw wobec przetwarzania opartego na prawnie uzasadnionym interesie. Prawo do przenoszenia danych dotyczy przypadków przewidzianych w RODO. Zgodę na opcjonalny pomiar możesz wycofać w ustawieniach cookies.</p><p>Możesz również złożyć skargę do Prezesa Urzędu Ochrony Danych Osobowych. Informacje o prawach i kontakcie z urzędem znajdziesz na <a href="https://uodo.gov.pl/" target="_blank" rel="noopener">uodo.gov.pl</a>.</p>
<h2 id="cookies">5. Cookies i pomiar skuteczności</h2><p>Strona może używać rozwiązań technicznie potrzebnych do działania formularza i zapamiętania wyboru prywatności. Po włączeniu formularza stosowana jest sesja chroniąca zapytanie; wybór dotyczący opcjonalnych plików może być zapisany w pamięci przeglądarki.</p><p>Google Analytics i pomiar konwersji Google Ads są domyślnie wyłączone w dostarczonym projekcie. Jeśli zostaną skonfigurowane przez administratora, skrypty uruchomią się dopiero po odpowiednim wyborze użytkownika. Można zaakceptować analitykę, pomiar reklam, oba cele albo odrzucić opcjonalne pliki. Zmiana decyzji jest dostępna przez „Ustawienia cookies” w stopce, gdy pomiar jest aktywny.</p><p>Przy udzielonej zgodzie mierzone mogą być kliknięcia numeru telefonu i przyjęcie formularza przez serwer. Do tych zdarzeń strona nie dodaje treści zapytania, imienia, telefonu ani e-maila. Identyfikatory narzędzi, okresy przechowywania, odbiorców i ewentualny transfer poza EOG należy opisać po wyborze rzeczywistej konfiguracji.</p>
<h2>6. Linki do innych serwisów</h2><p>Odnośniki do sklepu ProSzop i Google prowadzą do osobnych serwisów. Po przejściu obowiązują ich własne informacje o prywatności. Zdjęcia, fonty i podstawowy wygląd tej strony są dostarczane lokalnie; nie wymagają osadzenia zewnętrznej galerii.</p>
</article>'''

# Adres jak w wizytowce Google (spojnosc NAP, 2026-12-09). Adres siedziby spolki (ul. Postepu 25ZZI/2, Wola Mrokowska) zostaje w polityce prywatnosci.
# Obszar dzialania wg drugiej mapy od klienta (2026-12-09, wiekszy okrag: do Grojca na poludniu i Chynowa na wschodzie). Gora Kalwaria celowo pominieta. Usun z listy miejscowosci, ktorych nie obslugujecie.
AREA_SERVED=['Warszawa','Piaseczno','Lesznowola','Mroków','Nadarzyn','Raszyn','Konstancin-Jeziorna','Tarczyn','Wólka Kosowska','Zalesie Górne','Złotokłos','Mysiadło','Józefosław','Nowa Iwiczna','Zamienie','Zabieniec','Gołków','Młochów','Prażmów','Krępa','Baniocha','Janki','Chynów','Worów','Słomczyn','Grójec']
BUSINESS={'@type':'LocalBusiness','@id':BASE+'/#firma','name':'ProSzop — Ekspert w Czyszczeniu','legalName':'PROSZOP sp. z o.o.','url':BASE+'/','telephone':'+48669002969','email':'info@proszop.pl','image':BASE+'/assets/logo.png','address':{'@type':'PostalAddress','streetAddress':'ul. Powstańców Warszawy 11A','postalCode':'05-500','addressLocality':'Piaseczno','addressCountry':'PL'},'areaServed':[{'@type':'City','name':n} for n in AREA_SERVED]}
ARTICLES=[('blog-vlm-biuro-hotel.html','/blog/jak-zaplanowac-czyszczenie-vlm/','Czyszczenie VLM w biurze i hotelu – plan prac | ProSzop','Jak zaplanować czyszczenie wykładziny VLM? Podział na strefy, przygotowanie obiektu, dobór metody i odbiór pracy. Poradnik ProSzop.'),('blog-vlm-czy-ekstrakcja.html','/blog/vlm-czy-ekstrakcja/','VLM czy ekstrakcja? Dobór metody czyszczenia | ProSzop','VLM, ekstrakcja i metody łączone: jak dobieramy czyszczenie do wykładziny, jej stanu i zaleceń producenta. Poradnik ProSzop.'),('blog-ozonowanie-alergeny.html','/blog/ozonowanie-zamglawianie-alergeny/','Ozonowanie, zamgławianie i alergeny – poradnik | ProSzop','Czym różnią się czyszczenie, zamgławianie i ozonowanie? Poznaj zakres działań przy zapachach i alergenach oraz ograniczenia tych metod.')]
REDIRECTS=[
('/index.html','/','Stary adres projektu'),('/blog.html','/blog/','Stary adres projektu'),('/wykladziny-vlm.html','/pranie-wykladzin-warszawa/','Treść VLM przeniesiona do usługi'),('/premium.html','/pranie-wykladzin-warszawa/#premium','Premium w usłudze i na stronie głównej'),('/dezynfekcja-alergeny.html','/#ozonowanie','Krótka oferta na stronie głównej'),
('/blog-vlm-biuro-hotel.html','/blog/jak-zaplanowac-czyszczenie-vlm/','Zachowana treść artykułu'),('/blog-vlm-czy-ekstrakcja.html','/blog/vlm-czy-ekstrakcja/','Zachowana treść artykułu'),('/blog-ozonowanie-alergeny.html','/blog/ozonowanie-zamglawianie-alergeny/','Zachowana treść artykułu'),
('/pranie-dywanow-i-wykladzin/','/pranie-wykladzin-warszawa/','Zweryfikowana stara strona: głównie wykładziny obiektowe; zatwierdzić mapowanie'),('/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/','/pranie-wykladzin-warszawa/','Zweryfikowany stary adres'),('/pranie-dywanow-i-wykladzin/pranie-dywanow-i-wykladzin-biurowych/profesjonalne-czyszczenie-wykladzin-biurowych-vlm-w-warszawie-i-okolicach/','/pranie-wykladzin-warszawa/','Zweryfikowany stary adres VLM'),('/maszynowe-doczyszczanie-posadzek-i-fug/','/doczyszczanie-posadzek-warszawa/','Zweryfikowany stary adres; potwierdzić docelowy obszar'),('/ozonowanie-i-likwidacja-alergenow/','/#ozonowanie','Zakres przeniesiony zgodnie z wytycznymi')]

# Stare adresy WordPressa (sitemapa Yoast, stan 2026-12-05). Adresy istniejace tez w nowej wersji
# (/, /o-nas/, /kontakt/, /cennik/, /blog/, /pranie-tapicerki/) nie wymagaja przekierowania.
REDIRECTS+=[
('/galeria/','/o-nas/#realizacje','Stary adres WordPressa: pelna galeria jest na stronie O nas'),
('/wspolpracujemy/','/','Stary adres WordPressa: brak odpowiednika (lista partnerow), na strone glowna'),
('/zaplecze-sprzetowe/','/pranie-wykladzin-warszawa/#premium','Stary adres WordPressa: maszyny MI 39-23 opisane w sekcji premium'),
('/metody-czyszczenia/','/blog/vlm-czy-ekstrakcja/','Stary adres WordPressa: tresc o kapsulkowaniu i VLM odpowiada poradnikowi o doborze metody'),
('/jak-samodzielnie-odplamic-tapicerke/','/blog/','Stary adres WordPressa: wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul'),
('/jak-czesto-trzeba-prac-tapicerke-meblowa/','/blog/','Stary adres WordPressa: wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul'),
('/jak-usunac-nieprzyjemny-zapach-z-dywanu-lub-kanapy/','/blog/','Stary adres WordPressa: wpis bloga; tymczasowo na liste. Docelowo przeniesc artykul'),
('/proszop-pl-pranie-tapicerki-piaseczno-lesznowola-okolice/','/pranie-tapicerki/','Stary adres WordPressa: Piaseczno, Lesznowola i okolice: strona prania tapicerki w Piasecznie'),
('/pranie-tapicerki-piaseczno-lesznowola-okolice/','/pranie-tapicerki/','Stary adres WordPressa: duplikat poprzedniej strony'),
('/pranie-tapicerki-mebli-biurowych/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: brak osobnej strony mebli biurowych'),
('/pranie-tapicerki-meblowej-piaseczno/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna'),
('/pranie-tapicerki-meblowej-nadarzyn/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-tapicerki-meblowej-tarczyn/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-tapicerki-meblowej-gora-kalwaria/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-tapicerki-meblowej-konstancin-jeziorna/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/czyszczenie-tapicerki-meblowej-lesznowola/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna; Lesznowola obok Piaseczna'),
('/pranie-kanap-piaseczno/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: strona lokalna (kanapy)'),
('/pranie-kanap-warszawa/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: kanapy; oferta tapicerki jest w Piasecznie'),
('/pranie-tapicerki-samochodowej-piaseczno/','/','Stary adres WordPressa: nowa wersja nie oferuje tapicerki samochodowej, na strone glowna'),
('/pranie-i-czyszczenie-materacy/','/pranie-tapicerki/#materace','Stary adres WordPressa: sekcja materace'),
('/odplamianie-i-usuwanie-moczu/','/pranie-tapicerki/#tapicerka','Stary adres WordPressa: brak osobnej strony'),
('/pranie-dywanow-i-wykladzin-piaseczno/','/pranie-wykladzin-piaseczno/','Stary adres WordPressa: strona lokalna'),
('/pranie-dywanow-i-wykladzin-nadarzyn/','/pranie-wykladzin-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-dywanow-i-wykladzin-tarczyn/','/pranie-wykladzin-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-dywanow-i-wykladzin-gora-kalwaria/','/pranie-wykladzin-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/pranie-wykladzin-konstancin-jeziorna/','/pranie-wykladzin-piaseczno/','Stary adres WordPressa: strona lokalna; Konstancin opisany na stronie Piaseczna'),
('/czyszczenie-posadzek-piaseczno/','/doczyszczanie-posadzek-piaseczno/','Stary adres WordPressa: strona lokalna'),
('/czyszczenie-posadzek-nadarzyn/','/doczyszczanie-posadzek-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/czyszczenie-posadzek-tarczyn/','/doczyszczanie-posadzek-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/czyszczenie-posadzek-konstancin-jeziorna/','/doczyszczanie-posadzek-piaseczno/','Stary adres WordPressa: strona lokalna; najblizsza oferta to Piaseczno'),
('/czyszczenie-posadzek-warszawa-ursynow/','/doczyszczanie-posadzek-warszawa/','Stary adres WordPressa: strona lokalna'),
('/neutralizacja-niechcianych-zapachow/','/#ozonowanie','Stary adres WordPressa: krotka oferta na stronie glownej'),
('/zamglawianie/','/#ozonowanie','Stary adres WordPressa: krotka oferta na stronie glownej'),
('/uslugi-ddd-dezynfekcja-dezynsekcja-dozodoracja/','/','Stary adres WordPressa: nowa wersja nie oferuje dezynsekcji ani dozodoracji, na strone glowna'),
('/ozonowanie-piaseczno/','/#ozonowanie','Stary adres WordPressa: strona lokalna'),
('/ozonowanie-nadarzyn/','/#ozonowanie','Stary adres WordPressa: strona lokalna'),
('/ozonowanie-tarczyn/','/#ozonowanie','Stary adres WordPressa: strona lokalna'),
('/ozonowanie-gora-kalwaria/','/#ozonowanie','Stary adres WordPressa: strona lokalna'),
]
# Tymczasowa blokada indeksowania na czas poprawek. USUN caly blok przy starcie strony (dokumentacja/MIGRACJA_WORDPRESS.md).
# Blokada indeksowania wylaczona (2026-12-09). Aby ja przywrocic na czas testow, wpisz tu liste linii z naglowkiem:
# ['<IfModule mod_headers.c>','Header always set X-Robots-Tag "noindex, follow"','</IfModule>','']
# Kompresja i cache przegladarki (dodane 2026-12-09). Kazdy blok w IfModule, wiec brak modulu na hostingu nie powoduje bledu 500.
# Pliki nie maja hasha w nazwie, dlatego obrazy i fonty 30 dni, CSS/JS 1 dzien, HTML zawsze do sprawdzenia. site-config.js na koncu (nadpisuje reguly wyzej).
PERF=['<IfModule mod_deflate.c>','  AddOutputFilterByType DEFLATE text/html text/css text/plain text/xml application/javascript text/javascript application/json application/xml application/rss+xml image/svg+xml font/ttf application/x-font-ttf','</IfModule>',
'<IfModule mod_headers.c>',
'  <FilesMatch "\\.(html)$">','    Header set Cache-Control "no-cache"','  </FilesMatch>',
'  <FilesMatch "\\.(css|js)$">','    Header set Cache-Control "public, max-age=86400, must-revalidate"','  </FilesMatch>',
'  <FilesMatch "\\.(jpe?g|png|webp|avif|gif|svg|ico|ttf|woff2?)$">','    Header set Cache-Control "public, max-age=2592000"','  </FilesMatch>',
'  <FilesMatch "^(site-config\\.js)$">','    Header set Cache-Control "no-cache"','  </FilesMatch>',
'</IfModule>']
BLOCK=[]
# Techniczne adresy WordPressa. wp-content/uploads/ zostaje bez zmian (obrazki i PDF-y z zewnetrznych linkow).
WP_TECH=['# --- Techniczne adresy starego WordPressa ---',r'RewriteRule ^index\.php$ / [R=301,L]','RewriteCond %{QUERY_STRING} (^|&)s=','RewriteRule ^$ /? [R=301,L]',r'RewriteRule ^(sitemap_index|wp-sitemap|post-sitemap|page-sitemap)\.xml$ /sitemap.xml [R=301,L]','RewriteRule ^feed/?$ /blog/ [R=301,L]','RewriteRule ^comments/feed/?$ - [G,L]','RewriteRule ^(wp-admin|wp-includes|wp-json)(/|$) - [G,L]',r'RewriteRule ^(wp-login\.php|xmlrpc\.php|wp-cron\.php)$ - [G,L]','RewriteRule ^wp-content/(plugins|themes|cache|mu-plugins|upgrade)/ - [G,L]']

# Responsywne obrazy (dodane 2026-12-09): dla kazdego <img> z /assets/..., ktory ma warianty w assets/opt/ (scripts/optimize_images.py),
# dopisujemy srcset i sizes. Oryginal zostaje w src jako zapas. Logo i ikony maja wlasne male pliki.
IMG_RE=re.compile(r'<img ([^>]*?)src="(/assets/[^"]+\.(?:jpe?g|png|webp))"([^>]*)>')
DEFAULT_SIZES='(max-width: 640px) 100vw, 620px'
def responsive_images(content,assets):
 cache={}
 def variants(src):
  rel=src[len('/assets/'):].rsplit('.',1)[0]
  if rel not in cache:
   d=assets/'opt'/Path(rel).parent;stem=Path(rel).name
   found=[(int(m.group(1)),f'/assets/opt/{Path(rel).parent.as_posix()+"/" if Path(rel).parent.as_posix()!="." else ""}{f.name}') for f in (d.glob(stem+'-*.webp') if d.is_dir() else []) for m in [re.fullmatch(re.escape(stem)+r'-(\d+)\.webp',f.name)] if m]
   cache[rel]=sorted(found)
  return cache[rel]
 def fix(m):
  before,src,after=m.group(1),m.group(2),m.group(3)
  # Podglad galerii (lightbox) zmienia tylko src w JS, wiec nie moze miec srcset (inaczej pokazuje ciagle to samo zdjecie).
  if 'srcset=' in before+after or 'id="gallery-large"' in before+after:return m.group(0)
  v=variants(src)
  if not v:return m.group(0)
  w=re.search(r'width="(\d+)"',before+after)
  sizes='92px' if src=='/assets/logo.png' else '52px' if src=='/assets/adam.jpg' and w and int(w.group(1))<=64 else DEFAULT_SIZES
  srcset=', '.join(f'{u} {n}w' for n,u in v)
  return f'<img {before}src="{src}" srcset="{srcset}" sizes="{sizes}"{after}>'
 content=IMG_RE.sub(fix,content)
 content=content.replace('<link rel="icon" href="/assets/logo.png">','<link rel="icon" type="image/png" sizes="48x48" href="/assets/opt/favicon-48.png"><link rel="apple-touch-icon" href="/assets/opt/apple-touch-icon.png">')
 hero=re.search(r'<img [^>]*src="(/assets/[^"]+)" srcset="([^"]+)" sizes="([^"]+)"[^>]*fetchpriority="high"',content)
 if hero:content=content.replace('</head>',f'<link rel="preload" as="image" href="{hero.group(1)}" imagesrcset="{hero.group(2)}" imagesizes="{hero.group(3)}" fetchpriority="high"></head>',1)
 content=content.replace('</head>','<link rel="preload" href="/assets/manrope-0.woff2" as="font" type="font/woff2" crossorigin><link rel="preload" href="/assets/manrope-4.woff2" as="font" type="font/woff2" crossorigin></head>',1)
 return content

# Tagi spolecznosciowe (2026-12-09): og:site_name, wymiary i opis obrazu OG, twitter:card. Strony uslug i artykulow
# uzywaja wlasnego zdjecia (pierwsze zdjecie tresci), pozostale zostaja przy domyslnym.
OG_DEFAULT_PATHS=('/',)
DEFAULT_OG_IMG_TAG='<img width="2048" height="1152" alt="Adam Zadruski podczas czyszczenia wykładziny w nowoczesnym biurze w centrum Warszawy">'
def social_tags(content,path,body):
 m=re.search(r'<meta property="og:image" content="([^"]+)">',content)
 if not m:return content
 url=m.group(1)
 if path not in OG_DEFAULT_PATHS and path not in (HALLS.PATH,MEDIA.PATH):
  im=re.search(r'<img [^>]*src="(/assets/(?!logo|adam)[^"]+)"[^>]*>',body)
  if im:
   url=BASE+im.group(1);content=content.replace(m.group(0),f'<meta property="og:image" content="{url}">')
 tag=re.search(r'<img [^>]*src="'+re.escape(url[len(BASE):])+r'"[^>]*>',content) or re.search(r'<img [^>]*src="'+re.escape(url[len(BASE):])+r'"[^>]*>',body)
 extra='<meta property="og:site_name" content="ProSzop"><meta name="twitter:card" content="summary_large_image">'
 if not tag and url.endswith('-2048x1152.webp'):tag=re.match(r'.*',DEFAULT_OG_IMG_TAG)
 if tag:
  t=tag.group(0);wd=re.search(r' width="(\d+)"',t);ht=re.search(r' height="(\d+)"',t);al=re.search(r' alt="([^"]*)"',t)
  if wd and ht:extra+=f'<meta property="og:image:width" content="{wd.group(1)}"><meta property="og:image:height" content="{ht.group(1)}">'
  if al and al.group(1):extra+=f'<meta property="og:image:alt" content="{al.group(1)}">'
 return content.replace('<meta property="og:locale"',extra+'<meta property="og:locale"',1)
PAGE_SHA={}

# lastmod: data ostatniej zmiany tresci strony. Zapamietujemy hash kazdej strony w handoff/lastmod.json i zmieniamy date tylko wtedy,
# gdy hash sie zmienil (tylko przy buildzie produkcyjnym), wiec ponowny build bez zmian daje te same daty.
def lastmod(path,production):
 f=ROOT/'handoff/lastmod.json'
 db=json.loads(f.read_text()) if f.exists() else {}
 sha=PAGE_SHA.get(path,'')
 cur=db.get(path)
 if not cur or cur['sha']!=sha:
  cur={'sha':sha,'date':datetime.date.today().isoformat()}
  if production:db[path]=cur;f.write_text(json.dumps(db,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
 return '<lastmod>'+cur['date']+'</lastmod>'

# Linkowanie wewnetrzne (2026-12-09): artykuly <-> strony uslug. Opisowe anchory, bez "kliknij tutaj".
ART_PLAN=('/blog/jak-zaplanowac-czyszczenie-vlm/','Jak zaplanować czyszczenie VLM w biurze lub hotelu','Podział na strefy, godziny pracy i przygotowanie obiektu.')
ART_METHOD=('/blog/vlm-czy-ekstrakcja/','VLM, ekstrakcja czy metoda łączona?','Jak dobrać metodę do rodzaju wykładziny i stopnia zabrudzenia.')
ART_OZONE=('/blog/ozonowanie-zamglawianie-alergeny/','Ozonowanie, zamgławianie i alergeny. Co warto rozróżnić?','Kiedy sam zapach lub alergeny wymagają osobnego zabiegu, a kiedy wystarczy dobre pranie.')
SVC_WYK=[('/pranie-wykladzin-warszawa/','Czyszczenie wykładzin w Warszawie'),('/pranie-wykladzin-piaseczno/','Pranie wykładzin w Piasecznie')]
ARTICLE_LINKS={
 '/blog/jak-zaplanowac-czyszczenie-vlm/':(SVC_WYK,[ART_METHOD]),
 '/blog/vlm-czy-ekstrakcja/':(SVC_WYK,[ART_PLAN]),
 '/blog/ozonowanie-zamglawianie-alergeny/':([('/pranie-tapicerki/','Pranie tapicerki, dywanów i materacy w Piasecznie'),('/#ozonowanie','Ozonowanie i zamgławianie')],[]),
}
def related_list(title,items):
 return f'<aside class="related-links"><h2>{title}</h2><ul>'+''.join(f'<li><a href="{u}">{e(t)}</a><span>{e(d)}</span></li>' for u,t,d in items)+'</ul></aside>'
def related_reads(title,reads,city=None):
 """Artykuly: reads to lista (url,tytul,opis). Strony uslug: reads='SERVICE:<rodzaj>' i city."""
 if isinstance(reads,str):
  kind=reads.split(':',1)[1]
  if kind=='posadzki':
   slug,where=('pranie-wykladzin-piaseczno','Piasecznie') if city=='Piaseczno' else ('pranie-wykladzin-warszawa','Warszawie')
   items=[(f'/{slug}/',f'Pranie wykładzin VLM w {where}','Czyszczenie niskowilgotnościowe dla biur, hoteli i obiektów.')]
   return '<div class="container">'+related_list('Czyścisz też wykładziny?',items)+'</div>'
  items={'tapicerka':[ART_OZONE],'wykladziny':[ART_METHOD,ART_PLAN]}[kind]
  return '<div class="container">'+related_list(title,items)+'</div>'
 return related_list(title,reads) if reads else ''

def build(out,production=False):
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 asset_source = ROOT/'dist/assets'
 if not asset_source.is_dir():asset_source=ROOT.parent/'strona/assets'
 if asset_source.resolve()!=(out/'assets').resolve():shutil.copytree(asset_source,out/'assets',dirs_exist_ok=True)
 for p in out.rglob('*.html'):p.unlink()
 records=[]
 def emit(path,title,description,body,extra=None,label=None,kind='page',index=True):
  assert len(title)<=60,(path,'title',len(title))
  assert len(description)<=160,(path,'description',len(description))
  canonical=BASE+path
  graph=[BUSINESS,{'@type':'WebPage','@id':canonical+'#page','url':canonical,'name':title,'description':description,'inLanguage':'pl-PL','isPartOf':{'@id':BASE+'/#website'}}]
  if path=='/':graph.append({'@type':'WebSite','@id':BASE+'/#website','url':BASE+'/','name':'ProSzop','inLanguage':'pl-PL'})
  else:
   crumbs=[{'@type':'ListItem','position':1,'name':'Strona główna','item':BASE+'/'}]
   if kind=='article':crumbs.append({'@type':'ListItem','position':2,'name':'Blog','item':BASE+'/blog/'})
   if kind=='media':crumbs.append({'@type':'ListItem','position':2,'name':'O nas','item':BASE+'/o-nas/'})
   crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':label or title.split(' |')[0],'item':canonical})
   graph.append({'@type':'BreadcrumbList','itemListElement':crumbs})
  graph.extend(extra or [])
  if kind=='media':
   graph[1]['about']={'@id':BASE+'/o-nas/#adam-zadruski'}
   graph[1]['primaryImageOfPage']={'@type':'ImageObject','contentUrl':BASE+'/'+PHOTOS[MEDIA.HERO]['src'],'width':PHOTOS[MEDIA.HERO]['width'],'height':PHOTOS[MEDIA.HERO]['height']}
  robots='index, follow, max-image-preview:large' if production and index else 'noindex, follow'
  body=links(body).replace(' →','').replace(' ↗','')
  content=f'''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{e(title)}</title><meta name="description" content="{e(description)}"><meta name="robots" content="{robots}"><meta name="theme-color" content="#0095cb"><link rel="canonical" href="{canonical}"><meta property="og:type" content="{'article' if kind=='article' else 'website'}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}/assets/czyszczenie-wykladzin-biurowych-vlm-warszawa-centrum-proszop-2048x1152.webp"><meta property="og:locale" content="pl_PL"><link rel="icon" href="/assets/logo.png"><link rel="stylesheet" href="/styles.css?v={VERSION}"><script src="/site-config.js?v={VERSION}" defer></script><script src="/app.js?v={VERSION}" defer></script><script type="application/ld+json">{json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')}</script></head><body>{partial('header.html')}<main id="main">{body}</main>{partial('footer.html')}{partial('gallery-dialog.html') if 'gallery-item' in body else ''}</body></html>'''
  if path=='/' or path==HALLS.PATH or path.startswith('/doczyszczanie-posadzek-'):
   content=content.replace('</head>',f'<link rel="stylesheet" href="/hale.css?v={VERSION}"></head>')
  if path==HALLS.PATH:
   content=content.replace(BASE+'/assets/czyszczenie-wykladzin-biurowych-vlm-warszawa-centrum-proszop-2048x1152.webp',BASE+'/assets/hale-garaze-magazyny/automat-myjacy-posadzke-hala-cleanvac.webp')
   content=content.replace('<a href="/kontakt/#zapytanie">Zapytaj o wycenę</a>','<a href="#wycena">Zapytaj o wycenę</a>')
  if path in [MEDIA.PATH,'/o-nas/','/pranie-tapicerki/']:
   content=content.replace('</head>','<link rel="stylesheet" href="/media.css?v=20261207-pns-v1"></head>')
  if path==MEDIA.PATH:
   content=content.replace(BASE+'/assets/czyszczenie-wykladzin-biurowych-vlm-warszawa-centrum-proszop-2048x1152.webp',BASE+'/'+PHOTOS[MEDIA.HERO]['src'])
  content=social_tags(content,path,body)
  content=responsive_images(content,out/'assets')
  PAGE_SHA[path]=hashlib.sha256(content.encode()).hexdigest()
  target=out/'index.html' if path=='/' else (out/path.strip('/')/'index.html' if path.endswith('/') else out/path.lstrip('/'))
  target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content)
  records.append({'path':path,'file':str(target.relative_to(out)),'title':title,'description':description,'kind':kind,'index':index})
 h,sch=homepage();emit('/','Pranie wykładzin VLM Warszawa i Piaseczno | ProSzop','Czyszczenie wykładzin VLM, tapicerki, dywanów i posadzek. Warszawa, Piaseczno i okolice. Zdjęcia realizacji, usługi premium i indywidualna wycena.',h,sch)
 for s in SERVICES:
  b,sch=service_page(s);emit('/'+s['slug']+'/',s['title'],s['description'],b,sch,label=s['h1'],kind='service')
 b,sch=halls_page();emit(HALLS.PATH,HALLS.TITLE,HALLS.DESCRIPTION,b,sch,label='Mycie hal, garaży i magazynów',kind='service')
 emit('/cennik/','Cennik usług czyszczenia – wycena indywidualna | ProSzop','Sprawdź, co wpływa na koszt prania tapicerki, dywanów, wykładzin i czyszczenia posadzek. Indywidualna wycena ProSzop dla Warszawy i Piaseczna.',cennik(),label='Cennik')
 emit('/o-nas/','O ProSzop – zespół i zdjęcia realizacji od 2016 roku','Poznaj ProSzop i zobacz zdjęcia czyszczenia wykładzin, tapicerki i posadzek. Praca zespołu, technologia MI 39-23 oraz porównania przed i po.',about(),label='O nas i realizacje')
 b,sch=media_page();emit(MEDIA.PATH,MEDIA.TITLE,MEDIA.DESCRIPTION,b,sch,label='ProSzop w PNŚ',kind='media')
 emit('/kontakt/','Kontakt i wycena czyszczenia | ProSzop','Skontaktuj się z ProSzop: 669 002 969, info@proszop.pl. Opisz usługę, miejscowość i zakres. Czyszczenie z dojazdem w Warszawie, Piasecznie i okolicach.',contact_page(),label='Kontakt')
 emit('/polityka-prywatnosci/','Polityka prywatności i cookies | ProSzop','Informacje o danych osobowych przy kontakcie z ProSzop, formularzu zapytania i ustawieniach opcjonalnych plików cookies.',privacy(),label='Polityka prywatności',index=False)
 emit('/blog/','Blog ProSzop – wykładziny VLM i pielęgnacja wnętrz','Poradniki ProSzop o czyszczeniu wykładzin, VLM, ekstrakcji i higienie wnętrz. Praktyczne odpowiedzi przed wyborem metody i zamówieniem usługi.',main_of(template('blog.html')),label='Blog',kind='blog')
 for file,path,title,desc in ARTICLES:
  body=main_of(template(file));h1=clean(re.search('<h1[^>]*>(.*?)</h1>',body,re.S)[1])
  svc,reads=ARTICLE_LINKS[path]
  body+='<section class="section container"><p class="eyebrow">OD PORADY DO USŁUGI</p><div class="related-services">'+''.join(f'<a href="{u}">{e(t)}</a>' for u,t in svc)+'<a href="/kontakt/">Zapytaj o swój zakres</a></div>'+related_reads('Przeczytaj też',reads)+'</section>'
  emit(path,title,desc,body,[{'@type':'BlogPosting','headline':h1,'author':{'@id':BASE+'/#firma'},'publisher':{'@id':BASE+'/#firma'},'mainEntityOfPage':{'@id':BASE+path+'#page'},'inLanguage':'pl-PL'}],label=h1,kind='article')
 emit('/404.html','Nie znaleziono strony | ProSzop','Przejdź do oferty ProSzop lub skontaktuj się z nami, aby znaleźć usługę czyszczenia.',page_hero('Nie znaleziono strony','Tego adresu<br>już tutaj nie ma.','Wybierz usługę z menu lub wróć na stronę główną.')+'<div class="container section not-found"><a class="button primary" href="/">Wróć na stronę główną</a> <a class="button secondary" href="/kontakt/">Skontaktuj się z nami</a></div>',index=False)
 # Keep legacy links usable in the preview; LH sends server-side 301 via supplied .htaccess.
 for old,new,note in REDIRECTS:
  dest=out/(old.lstrip('/') if old.endswith('.html') else old.strip('/')+'/index.html')
  if dest==out/'index.html':continue
  dest.parent.mkdir(parents=True,exist_ok=True)
  dest.write_text(f'<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="robots" content="noindex, follow"><meta http-equiv="refresh" content="0;url={e(new)}"><link rel="canonical" href="{BASE+e(new.split("#")[0])}"><title>Przeniesiono stronę | ProSzop</title></head><body><p>Ta strona ma nowy adres. <a href="{e(new)}">Przejdź do aktualnej strony ProSzop</a>.</p></body></html>')
 (out/'styles.css').write_text((SRC/'styles-base.css').read_text()+'\n'+(SRC/'styles-seo.css').read_text()+'\n.contact-small-heading{font-size:1.35rem;margin-bottom:18px}\n')
 (out/'app.js').write_text((SRC/'app.js').read_text())
 shutil.copyfile(SRC/'styles-hale.css',out/'hale.css')
 shutil.copyfile(SRC/'styles-media.css',out/'media.css')
 shutil.copyfile(SRC/'site-config.js',out/'site-config.js')
 entries=[r for r in records if r['index'] and r['path']!='/404.html']
 (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+BASE+r['path']+'</loc>'+lastmod(r['path'],production)+'</url>\n' for r in entries)+'</urlset>\n')
 (out/'robots.txt').write_text('User-agent: *\nAllow: /\nDisallow: /api/\n'+('Sitemap: '+BASE+'/sitemap.xml\n' if production else '# Podglad: noindex w meta HTML. Nie blokuj odczytu noindex.\n'))
 (ROOT/'handoff').mkdir(exist_ok=True)
 (ROOT/'handoff/page-manifest.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
 with (ROOT/'handoff/redirects.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['stary_adres','nowy_adres','status','uwagi']);w.writerows((a,b,301,c) for a,b,c in REDIRECTS)
 # Exact path rules only. No blanket redirect of the old WordPress blog or unknown services.
 rules=['# ProSzop V3 — Apache/mod_rewrite. Merge after backing up existing config.','DirectoryIndex index.html','ErrorDocument 404 /404.html','RewriteEngine On','# Match browser requests, not internal directory-index subrequests.','RewriteCond %{THE_REQUEST} \\s/+index\\.html[?\\s] [NC]','RewriteRule ^index\\.html$ / [R=301,L,NE]']
 rules=BLOCK+rules
 for old,new,note in REDIRECTS:
  if old=='/index.html':continue
  pattern=re.escape(old.lstrip('/').rstrip('/'))+('/?' if old.endswith('/') else '')
  rules.append(f'RewriteRule ^{pattern}$ {new} [R=301,L,NE]')
 rules+=WP_TECH
 rules+=PERF
 rules+=['# Unknown URLs must remain 404. Preserve old blog URLs unless specifically mapped.','# Configure HTTPS + preferred host in LH/domain settings after checking the certificate.',]
 (ROOT/'handoff/lh/.htaccess').write_text('\n'.join(rules)+'\n')
 print(json.dumps({'mode':'production' if production else 'preview','directory':str(out),'core_pages':12,'blog_pages':4,'html_content_pages':len(records),'redirects':len(REDIRECTS)},ensure_ascii=False))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',default=str(ROOT/'dist'));p.add_argument('--production',action='store_true');args=p.parse_args();build(args.out,args.production)
