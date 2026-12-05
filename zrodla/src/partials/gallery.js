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
