#!/usr/bin/env python3
"""Checks the complete rendered site, internal links, metadata and preserved photographs."""
import argparse, hashlib, json, re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self):super().__init__(convert_charrefs=True);self.links=[];self.ids=[];self.h1=0;self.titles=[];self.descriptions=[];self.canonicals=[];self.robots=[];self.scripts=[];self.json_mode=False;self.title_mode=False;self.json_buffer='';self.title_buffer='';self.images=[];self.details=0
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if 'id' in a:self.ids.append(a['id'])
  if tag=='h1':self.h1+=1
  if tag=='details' and 'offer-menu' not in a.get('class',''):self.details+=1
  if tag=='title':self.title_mode=True;self.title_buffer=''
  if tag=='meta' and a.get('name')=='description':self.descriptions.append(a.get('content',''))
  if tag=='meta' and a.get('name')=='robots':self.robots.append(a.get('content',''))
  if tag=='link' and a.get('rel')=='canonical':self.canonicals.append(a['href'])
  if tag=='script' and a.get('type')=='application/ld+json':self.json_mode=True;self.json_buffer=''
  if tag=='img':self.images.append(a)
  for key in ['href','src','data-image']:
   if key in a:self.links.append((tag,a[key]))
 def handle_data(self,data):
  if self.json_mode:self.json_buffer+=data
  if self.title_mode:self.title_buffer+=data
 def handle_endtag(self,tag):
  if tag=='script' and self.json_mode:self.scripts.append(json.loads(self.json_buffer));self.json_mode=False
  if tag=='title' and self.title_mode:self.titles.append(self.title_buffer);self.title_mode=False

def verify(dist,production):
 errors=[];manifest=json.loads((ROOT/'handoff/page-manifest.json').read_text());pages={}
 for f in dist.rglob('*.html'):
  p=Page();p.feed(f.read_text());pages[f.resolve()]=p
 for rec in manifest:
  f=dist/rec['file'];p=pages[f.resolve()]
  if p.h1!=1:errors.append(f'{rec["path"]}: h1 {p.h1}')
  if len(p.ids)!=len(set(p.ids)):errors.append(f'{rec["path"]}: duplicate id')
  if len(p.titles)!=1 or len(p.titles[0])>60:errors.append(f'{rec["path"]}: title')
  if len(p.descriptions)!=1 or len(p.descriptions[0])>160:errors.append(f'{rec["path"]}: description')
  if p.canonicals!=['https://proszop.pl'+rec['path']]:errors.append(f'{rec["path"]}: canonical')
  indexed=production and rec['index']
  if len(p.robots)!=1 or (not indexed and 'noindex' not in p.robots[0]) or (indexed and 'noindex' in p.robots[0]):errors.append(f'{rec["path"]}: robots')
  if rec['kind']=='service' and p.details<5:errors.append(f'{rec["path"]}: fewer than 5 FAQ')
  for sc in p.scripts:
   for node in sc.get('@graph',[]):
    if node.get('@type')=='FAQPage' and len(node['mainEntity'])!=p.details:errors.append(f'{rec["path"]}: FAQ/schema mismatch')
  for im in p.images:
   if 'alt' not in im or 'width' not in im or 'height' not in im:errors.append(f'{rec["path"]}: incomplete image attributes {im.get("src")}')
  for tag,link in p.links:
   u=urlsplit(link)
   if u.scheme or u.netloc:continue
   target=(dist/u.path.lstrip('/')) if u.path.startswith('/') else (f.parent/u.path if u.path else f)
   if target.is_dir():target=target/'index.html'
   if not target.is_file():errors.append(f'{rec["path"]}: missing {link}');continue
   if u.fragment and target.suffix=='.html' and unquote(u.fragment) not in pages[target.resolve()].ids:errors.append(f'{rec["path"]}: missing anchor {link}')
  if 'wersja do konsultacji' in f.read_text().lower():errors.append(f'{rec["path"]}: legacy disclaimer')
  if 'data-quote=' in f.read_text():errors.append(f'{rec["path"]}: obsolete quote button')
 for key in ['title','description']:
  values=[r[key] for r in manifest]
  if len(values)!=len(set(values)):errors.append('Duplicate '+key)
 photo_data=json.loads((ROOT/'photos-2026-11-30.json').read_text())['photos']
 for p in photo_data:
  if hashlib.sha256((dist/p['src']).read_bytes()).hexdigest()!=p['sha256']:errors.append('Changed original photo '+p['file'])
 for p in json.loads((ROOT/'photos-hale-2026-12-05.json').read_text())['photos']:
  if hashlib.sha256((dist/p['src']).read_bytes()).hexdigest()!=p['sha256']:errors.append('Changed supplied image '+p['src'])
 new_photos=json.loads((ROOT/'photos-2026-12-07.json').read_text())['photos']
 for p in new_photos:
  if hashlib.sha256((dist/p['src']).read_bytes()).hexdigest()!=p['sha256']:errors.append('Changed supplied image '+p['src'])
 # Explicit user requirement for this release: preserve home and shared dependencies.
 baseline=json.loads((ROOT/'handoff/homepage-preservation-2026-12-07.json').read_text())
 if hashlib.sha256((dist/'index.html').read_bytes()).hexdigest()!=baseline['production_home' if production else 'preview_home']:errors.append('Homepage differs from accepted version')
 for file,expected in baseline['shared_files'].items():
  if hashlib.sha256((dist/file).read_bytes()).hexdigest()!=expected:errors.append('Changed protected shared file '+file)
 assert len([r for r in manifest if r['kind'] not in ['blog','article'] and r['path']!='/404.html'])==12
 assert len([r for r in manifest if r['kind'] in ['blog','article']])==4
 print(json.dumps({'mode':'production' if production else 'preview','pages':len(manifest),'service_pages':6,'verified_original_photos':len(photo_data),'verified_halls_images':2,'verified_new_webp':len(new_photos),'homepage_and_shared_assets_unchanged':not any('Homepage' in s or 'protected' in s for s in errors),'errors':errors},ensure_ascii=False,indent=2))
 if errors:raise SystemExit(1)
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('directory',nargs='?',default=ROOT/'dist');parser.add_argument('--production',action='store_true');args=parser.parse_args();verify(Path(args.directory),args.production)
