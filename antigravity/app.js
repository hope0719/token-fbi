(() => {
  'use strict';
  const search = document.querySelector('#question-search');
  const clear = document.querySelector('#clear-search');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const articles = [...document.querySelectorAll('.issue')];
  const toc = [...document.querySelectorAll('[data-toc]')];
  const results = document.querySelector('.results');
  const empty = document.querySelector('#empty-state');
  let category = '全部';
  let toastTimer;

  function filterQuestions() {
    const words = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const article of articles) {
      const text = article.dataset.search.toLocaleLowerCase();
      const visible = (category === '全部' || article.dataset.category === category) && words.every(word => text.includes(word));
      article.hidden = !visible;
      const link = toc.find(a => a.dataset.toc === article.id);
      if (link) link.hidden = !visible;
      if (visible) count++;
    }
    clear.hidden = !search.value;
    results.textContent = words.length || category !== '全部' ? `找到 ${count} 个相关问题` : `共 ${count} 个问题`;
    empty.hidden = count !== 0;
    filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
  }

  function reset() {
    search.value = '';
    category = '全部';
    filterQuestions();
  }
  search.addEventListener('input', filterQuestions);
  clear.addEventListener('click', () => { search.value = ''; filterQuestions(); search.focus(); });
  filters.forEach(button => button.addEventListener('click', () => { category = button.dataset.filter; filterQuestions(); }));
  document.querySelector('#reset-all').addEventListener('click', () => { reset(); search.focus(); });
  document.addEventListener('keydown', event => {
    if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && !/INPUT|TEXTAREA|SELECT/.test(event.target.tagName) && !event.target.isContentEditable && !dialog.open) {
      event.preventDefault(); search.focus();
    }
  });

  const toast = document.querySelector('#toast');
  function notify(message) {
    toast.textContent = message;
    toast.classList.add('visible');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('visible'), 2600);
  }
  async function copy(text, success) {
    try {
      await navigator.clipboard.writeText(text);
      notify(success);
    } catch (_) {
      notify('未能自动复制，请手动选中内容复制。');
    }
  }
  document.querySelectorAll('.copy-link').forEach(button => button.addEventListener('click', () => {
    const url = new URL(location.href);
    url.search = '';
    url.hash = button.dataset.anchor;
    copy(url.href, '问题链接已复制');
  }));
  document.querySelectorAll('.copy-prompt').forEach(button => button.addEventListener('click', () => copy(button.closest('.prompt').querySelector('pre').textContent, '排查话术已复制')));

  const dialog = document.querySelector('#image-dialog');
  const frame = document.querySelector('#dialog-frame');
  const dialogImage = document.querySelector('#dialog-image');
  let opener;
  document.querySelectorAll('.screenshot').forEach(button => button.addEventListener('click', () => {
    opener = button;
    const figure = button.closest('figure');
    const crop = button.dataset.crop ? JSON.parse(button.dataset.crop) : null;
    dialogImage.removeAttribute('style');
    frame.removeAttribute('style');
    frame.querySelectorAll('.annotation').forEach(mark => mark.remove());
    button.querySelectorAll('.annotation').forEach(mark => frame.append(mark.cloneNode(true)));
    dialogImage.src = button.dataset.image;
    dialogImage.alt = button.dataset.alt;
    if (crop) {
      frame.style.aspectRatio = `${crop.w}/${crop.h}`;
      Object.assign(dialogImage.style, {
        position: 'absolute', maxWidth: 'none', width: `${Number(button.dataset.width) / crop.w * 100}%`,
        left: `${-crop.x / crop.w * 100}%`, top: `${-crop.y / crop.h * 100}%`
      });
    }
    document.querySelector('#image-title').textContent = figure.closest('.issue').querySelector('h2').textContent;
    document.querySelector('#dialog-caption').textContent = figure.querySelector('figcaption').firstChild.textContent;
    dialog.showModal();
    document.querySelector('#close-dialog').focus();
  }));
  document.querySelector('#close-dialog').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => { if (event.target === dialog) { const r = dialog.getBoundingClientRect(); if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) dialog.close(); } });
  dialog.addEventListener('close', () => { if (opener) opener.focus({ preventScroll: true }); });

  function revealHash() {
    const id = location.hash.slice(1);
    const target = articles.find(article => article.id === id);
    if (target && target.hidden) { reset(); target.scrollIntoView(); }
  }
  window.addEventListener('hashchange', revealHash);
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) toc.forEach(link => {
          const active = link.dataset.toc === entry.target.id;
          link.classList.toggle('active', active);
          if (active) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');
        });
      }
    }, { rootMargin: '-100px 0px -65% 0px', threshold: 0 });
    articles.forEach(article => observer.observe(article));
  }
  filterQuestions();
  revealHash();
})();
