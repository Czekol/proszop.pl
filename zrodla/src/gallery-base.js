const services = {
  tapicerka: { title: 'Pranie tapicerki meblowej', intro: 'Odświeżenie mebli, z których korzystasz każdego dnia. Przed pracą oceniamy tkaninę, jej stan i rodzaj zabrudzeń.', items: ['Kanapy, narożniki, sofy i fotele', 'Krzesła domowe oraz tapicerowane meble biurowe', 'Dobór preparatów i metody do czyszczonego materiału', 'Ocena możliwości usunięcia plam i nieprzyjemnych zapachów'], note: 'Do wyceny przydadzą się zdjęcia mebla, przybliżony rozmiar i miejscowość.' },
  dywany: { title: 'Czyszczenie dywanów', intro: 'Dywan wymaga metody dopasowanej do włókna, konstrukcji i stanu. Zakres czyszczenia ustalamy po zebraniu informacji o materiale.', items: ['Ocena materiału i stanu dywanu', 'Dobór metody czyszczenia oraz odplamiania', 'Usługi w domach i mieszkaniach', 'Wskazówki dotyczące schnięcia i dalszej pielęgnacji'], note: 'Prześlij zdjęcia dywanu, metki — jeśli jest dostępna — oraz jego wymiary.' },
  wykladziny: { title: 'Pranie i czyszczenie wykładzin', intro: 'Wykładziny w biurach, hotelach, szkołach i innych obiektach. Łączymy dobór metody z planowaniem organizacji pracy.', items: ['Czyszczenie ekstrakcyjne', 'VLM: enkapsulacja i bonetowanie tam, gdzie dopuszcza je producent wykładziny', 'Metody łączone zależnie od stanu wykładziny', 'Uzgodnienie harmonogramu i etapów prac w obiekcie'], note: 'Podaj powierzchnię w m², rodzaj obiektu i miejscowość. Zdjęcia zabrudzeń ułatwią rozmowę o zakresie.' },
  posadzki: { title: 'Czyszczenie posadzek i fug', intro: 'Doczyszczanie oraz pielęgnacja podłóg dopasowane do rodzaju powierzchni i jej dotychczasowego zabezpieczenia.', items: ['Maszynowe doczyszczanie gresu i fug', 'Czyszczenie podłóg PCV i winylowych', 'Polimeryzacja odpowiednich posadzek', 'Dobór pielęgnacji i zabezpieczenia do podłoża'], note: 'Do wyceny potrzebujemy rodzaju podłogi, powierzchni, zdjęć oraz miejscowości.' }
};
const menuButton = document.querySelector('.menu-toggle');
const nav = document.querySelector('#main-nav');
function closeMenu() { if (!menuButton || !nav) return; menuButton.setAttribute('aria-expanded', 'false'); menuButton.setAttribute('aria-label', 'Otwórz menu'); nav.classList.remove('open'); }
menuButton?.addEventListener('click', () => { const open = menuButton.getAttribute('aria-expanded') !== 'true'; menuButton.setAttribute('aria-expanded', String(open)); menuButton.setAttribute('aria-label', open ? 'Zamknij menu' : 'Otwórz menu'); nav.classList.toggle('open', open); });
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', closeMenu));
document.addEventListener('keydown', event => { if (event.key === 'Escape') closeMenu(); });

const serviceDialog = document.querySelector('#service-dialog');
const galleryDialog = document.querySelector('#gallery-dialog');
let selectedService = '';
document.querySelectorAll('[data-service]').forEach(button => button.addEventListener('click', () => {
  selectedService = button.dataset.service;
  const service = services[selectedService];
  if (!service || !serviceDialog) return;
  document.querySelector('#dialog-title').textContent = service.title;
  document.querySelector('#dialog-intro').textContent = service.intro;
  document.querySelector('#dialog-note').textContent = service.note;
  document.querySelector('#dialog-list').replaceChildren(...service.items.map(text => { const li = document.createElement('li'); li.textContent = text; return li; }));
  serviceDialog.showModal(); document.body.classList.add('modal-open');
}));
function selectQuote(service) { if (!document.querySelector('#service')) { location.href = 'index.html?usluga=' + encodeURIComponent(service) + '#kontakt'; return; } document.querySelector('#service').value = service; document.querySelector('#quote-result').hidden = true; document.querySelector('#kontakt').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' }); document.querySelector('#city').focus({ preventScroll: true }); }
document.querySelector('#dialog-quote')?.addEventListener('click', () => { serviceDialog.close(); selectQuote(selectedService); });
document.querySelectorAll('[data-quote]').forEach(button => button.addEventListener('click', () => selectQuote(button.dataset.quote)));
document.querySelectorAll('dialog').forEach(dialog => {
  dialog.querySelector('.dialog-close').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { const bounds = dialog.getBoundingClientRect(); if (event.target === dialog && (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom)) dialog.close(); });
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
const form = document.querySelector('#quote-form');
let quoteText = '';
form?.addEventListener('input', () => { document.querySelector('#quote-result').hidden = true; document.querySelector('#copy-status').textContent = ''; });
form?.addEventListener('submit', event => {
  event.preventDefault();
  if (!form.reportValidity()) return;
  const service = document.querySelector('#service').selectedOptions[0].textContent;
  const city = document.querySelector('#city').value.trim();
  const description = document.querySelector('#description').value.trim();
  if (!city || !description) { const field = !city ? document.querySelector('#city') : document.querySelector('#description'); field.setCustomValidity('Uzupełnij to pole.'); field.reportValidity(); field.addEventListener('input', () => field.setCustomValidity(''), { once: true }); return; }
  quoteText = `Dzień dobry,\n\nProszę o wycenę usługi: ${service}.\nMiejscowość: ${city}\n\nOpis zlecenia:\n${description}\n\nProszę o informację o możliwym terminie i zakresie usługi.\n\nPozdrawiam`;
  document.querySelector('#email-draft').href = `mailto:info@proszop.pl?subject=${encodeURIComponent('Zapytanie o wycenę — ' + service)}&body=${encodeURIComponent(quoteText)}`;
  document.querySelector('#quote-result').hidden = false;
  document.querySelector('#copy-status').textContent = '';
  document.querySelector('#quote-result').scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth', block: 'nearest' });
});
document.querySelector('#copy-quote')?.addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(quoteText); document.querySelector('#copy-status').textContent = 'Treść skopiowana. Wklej ją w wiadomości do info@proszop.pl.'; }
  catch { const text = document.createElement('textarea'); text.value = quoteText; text.readOnly = true; text.rows = 9; text.setAttribute('aria-label', 'Treść zapytania do skopiowania'); document.querySelector('#quote-result').append(text); text.focus(); text.select(); document.querySelector('#copy-status').textContent = 'Zaznaczona treść jest gotowa do ręcznego skopiowania.'; }
});

// A service link from a subpage preselects the real quote form.
const requestedService = new URLSearchParams(window.location.search).get('usluga');
const serviceSelect = document.querySelector('#service');
if (serviceSelect && [...serviceSelect.options].some(option => option.value === requestedService)) {
  serviceSelect.value = requestedService;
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
