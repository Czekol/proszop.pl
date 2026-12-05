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
