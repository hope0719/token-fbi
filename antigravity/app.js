(() => {
  'use strict';
  const search = document.querySelector('#question-search');
  const clear = document.querySelector('#clear-search');
  const filters = [...document.querySelectorAll('[data-filter]')];
  const articles = [...document.querySelectorAll('.issue')];
  const cards = [...document.querySelectorAll('.catalog-item')];
  const toc = [...document.querySelectorAll('[data-toc]')];
  const results = document.querySelector('.results');
  const empty = document.querySelector('#empty-state');
  const overview = document.querySelector('#overview');
  const reader = document.querySelector('#reader');
  let category = '全部';
  let toastTimer;

  // A grouped sidebar keeps the complete learning path visible while reading.
  let previousSection = '';
  for (const link of toc) {
    if (link.dataset.section !== previousSection) {
      const heading = document.createElement('p');
      heading.className = 'sidebar-group';
      heading.textContent = link.dataset.section;
      link.before(heading);
      previousSection = link.dataset.section;
    }
  }
  function filterQuestions() {
    const words = search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    cards.forEach(card => {
      const visible = (category === '全部' || card.dataset.section === category) && words.every(word => card.dataset.search.toLocaleLowerCase().includes(word));
      card.hidden = !visible;
      if (visible) count++;
    });
    clear.hidden = !search.value;
    results.textContent = words.length || category !== '全部' ? `找到 ${count} 篇相关内容` : `共 ${count} 篇内容`;
    empty.hidden = count !== 0;
    filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === category)));
  }
  function reset() { search.value = ''; category = '全部'; filterQuestions(); }
  search.addEventListener('input', filterQuestions);
  clear.addEventListener('click', () => { search.value = ''; filterQuestions(); search.focus(); });
  filters.forEach(button => button.addEventListener('click', () => { category = button.dataset.filter; filterQuestions(); }));
  document.querySelector('#reset-all').addEventListener('click', () => { reset(); search.focus(); });
  document.addEventListener('keydown', event => {
    if (event.key === '/' && !event.ctrlKey && !event.metaKey && !event.altKey && !/INPUT|TEXTAREA|SELECT/.test(event.target.tagName) && !event.target.isContentEditable && !dialog.open) {
      event.preventDefault();
      if (document.body.classList.contains('reading')) location.hash = 'catalog';
      search.focus();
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
    copy(url.href, '本文链接已复制');
  }));
  document.querySelectorAll('.copy-prompt').forEach(button => button.addEventListener('click', () => copy(button.closest('.prompt').querySelector('pre').textContent, '话术已复制')));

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

  const originalTitle = document.title;
  function navigate() {
    const id = location.hash.slice(1);
    const index = articles.findIndex(article => article.id === id);
    const target = articles[index];
    document.body.classList.toggle('reading', !!target);
    overview.hidden = !!target;
    reader.classList.toggle('active', !!target);
    articles.forEach(article => { article.hidden = article !== target; });
    toc.forEach(link => {
      const active = link.dataset.toc === id;
      link.classList.toggle('active', active);
      if (active) link.setAttribute('aria-current', 'page'); else link.removeAttribute('aria-current');
    });
    if (target) {
      document.title = target.querySelector('h2').textContent + ' | 反重力使用指南';
      document.querySelector('#reading-label').textContent = toc[index].dataset.section;
      [['#previous-article', index - 1, '上一篇'], ['#next-article', index + 1, '下一篇']].forEach(([selector, position, label]) => {
        const link = document.querySelector(selector);
        const adjacent = articles[position];
        link.hidden = !adjacent;
        if (adjacent) { link.href = '#' + adjacent.id; link.textContent = label + '：' + toc[position].textContent; }
      });
      window.scrollTo({top: 0, behavior: 'instant'});
      target.querySelector('h2').setAttribute('tabindex', '-1');
      target.querySelector('h2').focus({preventScroll: true});
    } else {
      document.title = originalTitle;
      if (id === 'catalog') document.querySelector('#catalog').scrollIntoView();
      else window.scrollTo({top: 0, behavior: 'instant'});
    }
  }
  window.addEventListener('hashchange', navigate);
  document.body.classList.add('js-ready');
  filterQuestions();
  navigate();
})();
