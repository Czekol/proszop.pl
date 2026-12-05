'use strict';
const config = window.PROSZOP_CONFIG || {};
const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('#main-nav');
const offerMenu = document.querySelector('.offer-menu');
function closeMenu() {
  menuButton?.setAttribute('aria-expanded', 'false');
  menuButton?.setAttribute('aria-label', 'Otwórz menu');
  nav?.classList.remove('open');
  if (offerMenu) offerMenu.open = false;
}
menuButton?.addEventListener('click', () => {
  const open = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(open));
  menuButton.setAttribute('aria-label', open ? 'Zamknij menu' : 'Otwórz menu');
  nav?.classList.toggle('open', open);
});
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });
document.addEventListener('click', event => { if (offerMenu?.open && !offerMenu.contains(event.target)) offerMenu.open = false; });
const galleryDialog = document.querySelector('#gallery-dialog');
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelector('.dialog-close')?.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    const b = dialog.getBoundingClientRect();
    if (event.target === dialog && (event.clientX < b.left || event.clientX > b.right || event.clientY < b.top || event.clientY > b.bottom)) dialog.close();
  });
  dialog.addEventListener('close', () => document.body.classList.remove('modal-open'));
});
const galleryItems = [...document.querySelectorAll('.gallery-item[data-image]')];
const galleryFilters = [...document.querySelectorAll('[data-filter]')];
const galleryMore = document.querySelector('#gallery-more');
const galleryCount = document.querySelector('#gallery-count');
const requestedGallery = new URLSearchParams(location.search).get('realizacje');
let galleryCategory = galleryFilters.some(button => button.dataset.filter === requestedGallery) ? requestedGallery : 'wszystkie';
let galleryVisible = 6;
const matchingPhotos = () => galleryItems.filter(item => galleryCategory === 'wszystkie' || item.dataset.category === galleryCategory);
function updateGallery() {
  if (!galleryMore) return;
  const matches = matchingPhotos();
  const shown = matches.slice(0, galleryVisible);
  galleryItems.forEach(item => { item.hidden = !shown.includes(item); });
  galleryFilters.forEach(button => {
    const active = button.dataset.filter === galleryCategory;
    button.classList.toggle('active', active);
    button.setAttribute('aria-pressed', String(active));
  });
  galleryCount.textContent = `Wyświetlono ${shown.length} z ${matches.length} zdjęć`;
  galleryMore.hidden = shown.length === matches.length;
  galleryMore.textContent = `Pokaż kolejne zdjęcia (${Math.min(6, matches.length - shown.length)})`;
}
if (galleryMore) {
  document.querySelector('.gallery-filters').hidden = false;
  galleryFilters.forEach(button => button.addEventListener('click', () => {
    galleryCategory = button.dataset.filter;
    galleryVisible = 6;
    updateGallery();
  }));
  galleryMore.addEventListener('click', event => {
    const firstNew = matchingPhotos()[galleryVisible];
    galleryVisible += 6;
    updateGallery();
    if (event.detail === 0) firstNew?.focus();
  });
  updateGallery();
}
let lightboxPhotos = [];
let lightboxIndex = 0;
function displayGalleryPhoto(index) {
  lightboxIndex = (index + lightboxPhotos.length) % lightboxPhotos.length;
  const item = lightboxPhotos[lightboxIndex];
  const large = document.querySelector('#gallery-large');
  large.src = item.dataset.image;
  large.alt = item.querySelector('img').alt;
  large.width = item.querySelector('img').width || 2048;
  large.height = item.querySelector('img').height || 1151;
  document.querySelector('#gallery-caption').textContent = item.dataset.caption;
  document.querySelector('#gallery-position').textContent = `${lightboxIndex + 1} / ${lightboxPhotos.length}`;
  document.querySelector('#gallery-prev').disabled = lightboxPhotos.length < 2;
  document.querySelector('#gallery-next').disabled = lightboxPhotos.length < 2;
}
if (galleryDialog && typeof galleryDialog.showModal === 'function') {
  galleryItems.forEach(item => {
    item.setAttribute('aria-haspopup', 'dialog');
    item.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      lightboxPhotos = matchingPhotos();
      displayGalleryPhoto(lightboxPhotos.indexOf(item));
      galleryDialog.showModal();
      document.body.classList.add('modal-open');
    });
  });
  document.querySelector('#gallery-prev').addEventListener('click', () => displayGalleryPhoto(lightboxIndex - 1));
  document.querySelector('#gallery-next').addEventListener('click', () => displayGalleryPhoto(lightboxIndex + 1));
  galleryDialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault();
      displayGalleryPhoto(lightboxIndex + (event.key === 'ArrowRight' ? 1 : -1));
    }
  });
}
// Blog filtering and search work locally; no data leaves this page.
const blogSearch = document.querySelector('#blog-search');
if (blogSearch) {
  const cards = [...document.querySelectorAll('.blog-listing .blog-card')];
  const filterButtons = [...document.querySelectorAll('[data-blog-filter]')];
  let category = 'wszystkie';
  const normalize = text => text.toLocaleLowerCase('pl').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l');
  function updateBlog() {
    const query = normalize(blogSearch.value.trim());
    let count = 0;
    for (const card of cards) {
      const matches = (category === 'wszystkie' || card.dataset.blogCategory === category) && normalize(card.textContent).includes(query);
      card.hidden = !matches;
      if (matches) count++;
    }
    document.querySelector('#blog-count').textContent = 'Liczba poradników: ' + count;
    document.querySelector('#blog-empty').hidden = count !== 0;
    filterButtons.forEach(button => {
      const selected = button.dataset.blogFilter === category;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-pressed', String(selected));
    });
  }
  filterButtons.forEach(button => button.addEventListener('click', () => { category = button.dataset.blogFilter; updateBlog(); }));
  blogSearch.addEventListener('input', updateBlog);
  document.querySelector('#blog-reset').addEventListener('click', () => { category = 'wszystkie'; blogSearch.value = ''; updateBlog(); blogSearch.focus(); });
}

// Optional measurement. No Google request is made before an appropriate opt-in.
const analyticsId = /^G-[A-Z0-9]+$/.test(config.analyticsId || '') ? config.analyticsId : '';
const adsId = /^AW-[0-9]+$/.test(config.adsId || '') ? config.adsId : '';
const privacyKey = 'proszop_privacy_v1';
let choice = { analytics: false, ads: false };
let googleLoaded = false;
const configuredTags = new Set();
const cookieBanner = document.querySelector('#cookie-banner');
const checkboxAnalytics = document.querySelector('#consent-analytics');
const checkboxAds = document.querySelector('#consent-ads');
function gtag() { window.dataLayer = window.dataLayer || []; window.dataLayer.push(arguments); }
function consentUpdate() {
  gtag('consent', 'update', {
    analytics_storage: choice.analytics && analyticsId ? 'granted' : 'denied',
    ad_storage: choice.ads && adsId ? 'granted' : 'denied',
    ad_user_data: 'denied', ad_personalization: 'denied'
  });
}
function configureGoogle() {
  const useAnalytics = !!(choice.analytics && analyticsId);
  const useAds = !!(choice.ads && adsId);
  if (!useAnalytics && !useAds) return;
  if (!googleLoaded) {
    googleLoaded = true;
    window.dataLayer = window.dataLayer || [];
    gtag('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gtag('set', 'ads_data_redaction', true);
    gtag('js', new Date());
    consentUpdate();
    const script = document.createElement('script');
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(useAnalytics ? analyticsId : adsId);
    script.async = true;
    document.head.append(script);
  } else consentUpdate();
  if (useAnalytics && !configuredTags.has(analyticsId)) {
    gtag('config', analyticsId, { page_location: location.origin + location.pathname, page_referrer: document.referrer ? new URL(document.referrer).origin : '', allow_google_signals: false, allow_ad_personalization_signals: false });
    configuredTags.add(analyticsId);
  }
  if (useAds && !configuredTags.has(adsId)) {
    gtag('config', adsId, { allow_enhanced_conversions: false });
    configuredTags.add(adsId);
  }
}
function clearGoogleCookies() {
  // Clear the usual first-party measurement cookies after a revoked permission.
  const hostParts = location.hostname.split('.');
  const domains = [null];
  for (let i=0;i<hostParts.length-1;i++) domains.push('.'+hostParts.slice(i).join('.'));
  document.cookie.split(';').map(x=>x.trim().split('=')[0]).filter(n=>/^(_ga|_gid|_gat|_gcl)/.test(n)).forEach(name => {
    domains.forEach(domain => { document.cookie = name+'=; Max-Age=0; Path=/; SameSite=Lax'+(domain ? '; Domain='+domain : ''); });
  });
}
function saveChoice(next) {
  const wasLoaded = googleLoaded;
  const revoked = (choice.analytics && !next.analytics) || (choice.ads && !next.ads);
  choice = next;
  try { localStorage.setItem(privacyKey, JSON.stringify({ ...choice, expires: Date.now() + 180*24*60*60*1000 })); } catch (_) { /* Session-only when storage is disabled. */ }
  cookieBanner.hidden = true;
  if (wasLoaded && revoked) {
    consentUpdate(); clearGoogleCookies();
    // Remove already-loaded Google code on the next document, preserving form data in memory is impossible.
    // Do not reload silently: block our events now; default-denied will apply on navigation.
    document.dispatchEvent(new CustomEvent('proszop:consent-change', { detail: { ...choice } }));
  }
  configureGoogle();
}
if (analyticsId || adsId) {
  let remembered = false;
  try {
    const stored = JSON.parse(localStorage.getItem(privacyKey) || 'null');
    if (stored && stored.expires > Date.now() && typeof stored.analytics === 'boolean' && typeof stored.ads === 'boolean') { choice = { analytics: stored.analytics, ads: stored.ads }; remembered = true; }
  } catch (_) {}
  checkboxAnalytics.disabled = !analyticsId; checkboxAds.disabled = !adsId;
  checkboxAnalytics.checked = !!(choice.analytics && analyticsId); checkboxAds.checked = !!(choice.ads && adsId);
  cookieBanner.hidden = remembered;
  document.querySelectorAll('.cookie-settings').forEach(button => {
    button.hidden = false;
    button.addEventListener('click', () => { checkboxAnalytics.checked = !!(choice.analytics && analyticsId); checkboxAds.checked = !!(choice.ads && adsId); cookieBanner.hidden = false; checkboxAnalytics.focus(); });
  });
  document.querySelectorAll('[data-consent]').forEach(button => button.addEventListener('click', () => {
    const mode = button.dataset.consent;
    saveChoice({ analytics: !!analyticsId && (mode==='accept' || (mode==='save' && checkboxAnalytics.checked)), ads: !!adsId && (mode==='accept' || (mode==='save' && checkboxAds.checked)) });
  }));
  configureGoogle();
}
function track(name) {
  if (choice.analytics && analyticsId) gtag('event', name, { send_to: analyticsId, page_path: location.pathname });
  const label = name==='phone_click' ? config.adsPhoneLabel : name==='generate_lead' ? config.adsLeadLabel : '';
  if (choice.ads && adsId && /^[A-Za-z0-9_-]+$/.test(label || '')) gtag('event', 'conversion', { send_to: adsId+'/'+label });
}
document.querySelectorAll('a[href^="tel:"]').forEach(link => link.addEventListener('click', () => track('phone_click')));

const form = document.querySelector('[data-quote-form]');
if (form) {
  const result = document.querySelector('#quote-result');
  const status = document.querySelector('#form-status');
  const submit = document.querySelector('#quote-submit');
  const modeNote = document.querySelector('#form-mode-note');
  const query = new URLSearchParams(location.search);
  const selection = query.get('usluga');
  if ([...form.elements.service.options].some(o=>o.value===selection)) form.elements.service.value = selection;
  const city = query.get('miasto');
  if (['Warszawa','Piaseczno'].includes(city)) form.elements.city.value = city;
  let endpoint = null;
  try {
    if (config.formEndpoint) {
      const target = new URL(config.formEndpoint, location.origin);
      if (target.origin === location.origin && target.protocol === location.protocol) endpoint = target.href;
    }
  } catch (_) {}
  let tokenPromise = null;
  const timeoutFetch = async (url, options={}) => {
    const controller = new AbortController();
    const timeout = setTimeout(()=>controller.abort(), 15000);
    try { return await fetch(url,{...options,signal:controller.signal,credentials:'same-origin',cache:'no-store'}); }
    finally { clearTimeout(timeout); }
  };
  async function getToken() {
    const response = await timeoutFetch(endpoint,{headers:{Accept:'application/json'}});
    const data = await response.json();
    if (!response.ok || !data.token) throw new Error('Formularz internetowy jest chwilowo niedostępny. Zadzwoń lub skorzystaj z przygotowanej wiadomości e-mail.');
    return data.token;
  }
  if (endpoint) {
    submit.textContent = 'Wyślij zapytanie';
    modeNote.textContent = 'Dane wykorzystamy do obsługi Twojego zapytania. Nie jest to zapis do newslettera.';
  }
  let quoteText = '';
  function draft(data) {
    const label = form.elements.service.selectedOptions[0].textContent;
    quoteText = `Dzień dobry,\n\nProszę o wycenę: ${label}.\nMiejscowość: ${data.city}\n\nOpis zlecenia:\n${data.description}\n\nKontakt:\n${data.name}\nTel. ${data.phone}\nE-mail: ${data.email}\n\nProszę o informację o zakresie i możliwym terminie.\nPozdrawiam`;
    document.querySelector('#email-draft').href = 'mailto:info@proszop.pl?subject='+encodeURIComponent('Zapytanie o wycenę — '+label)+'&body='+encodeURIComponent(quoteText);
    result.hidden = false;
  }
  form.addEventListener('input', event => {
    result.hidden = true; status.textContent = ''; delete status.dataset.state;
    document.querySelector('#copy-status').textContent = '';
    event.target.setCustomValidity?.('');
  });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    ['name','city','description'].forEach(key => {
      const input = form.elements[key]; const n=input.value.trim().length;
      input.setCustomValidity(n < (key==='description'?10:2) ? 'Wpisz pełną informację w tym polu.' : '');
    });
    const digits=form.elements.phone.value.replace(/\D/g,'');
    form.elements.phone.setCustomValidity(digits.length < 7 || digits.length > 15 || !/^[+\d\s()\-]+$/.test(form.elements.phone.value) ? 'Podaj poprawny numer telefonu (7–15 cyfr).' : '');
    if (!form.reportValidity()) return;
    const data = Object.fromEntries(new FormData(form)); data.consent = form.elements.consent.checked;
    for (const key of ['name','phone','email','city','description']) data[key]=data[key].trim();
    if (!endpoint) { draft(data); return; }
    submit.disabled = true; result.hidden = true; status.textContent = 'Wysyłanie zapytania…'; delete status.dataset.state;
    try {
      tokenPromise = tokenPromise || getToken();
      data.token = await tokenPromise;
      const response = await timeoutFetch(endpoint, {method:'POST',headers:{'Content-Type':'application/json',Accept:'application/json'},body:JSON.stringify(data)});
      const payload = await response.json();
      if (!response.ok || payload.accepted !== true) throw new Error(payload.message || 'Nie udało się potwierdzić przyjęcia zapytania. Skorzystaj z e-maila lub zadzwoń.');
      status.dataset.state='success'; status.textContent='Dziękujemy. Serwer przyjął zapytanie do wysyłki. Jeśli nie otrzymasz odpowiedzi, skontaktuj się z nami telefonicznie.';
      tokenPromise = null; form.reset(); track('generate_lead');
    } catch (error) {
      tokenPromise = null; status.dataset.state='error';
      status.textContent=error.name==='AbortError' ? 'Nie otrzymaliśmy potwierdzenia z serwera. Zapytanie mogło zostać przyjęte — przed ponownym wysłaniem możesz skontaktować się z nami telefonicznie.' : (error instanceof SyntaxError ? 'Formularz internetowy jest niedostępny. Skorzystaj z e-maila lub zadzwoń.' : error.message);
      draft(data);
      // A timeout does not establish failure; avoid claiming unequivocally "not sent".
      result.querySelector('p').textContent='Nie mamy potwierdzenia wysłania formularza. Możesz skontaktować się telefonicznie albo wysłać przygotowaną wiadomość ze swojej poczty.';
    } finally { submit.disabled=false; }
  });
  document.querySelector('#copy-quote')?.addEventListener('click',async()=>{
    const copyStatus=document.querySelector('#copy-status');
    try { await navigator.clipboard.writeText(quoteText); copyStatus.textContent='Treść skopiowana. Wklej ją w wiadomości do info@proszop.pl.'; }
    catch (_) {
      let area=result.querySelector('textarea'); if(!area){area=document.createElement('textarea');area.readOnly=true;area.rows=9;area.setAttribute('aria-label','Treść zapytania do skopiowania');result.append(area);}
      area.value=quoteText;area.focus();area.select();copyStatus.textContent='Zaznaczona treść jest gotowa do ręcznego skopiowania.';
    }
  });
}
