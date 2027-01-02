(() => {
  const d = document;
  const $ = (s, r = d) => [...r.querySelectorAll(s)];
  const appDataEl = d.getElementById('app-data');
  const APPS = appDataEl ? JSON.parse(appDataEl.textContent) : {};
  const lang = () => (d.documentElement.lang === 'en' ? 'en' : 'ko');

  // Refresh live release tags via KIT's kgyRel()
  const versions = {};
  const updateVerEls = (repo, tag) => {
    versions[repo] = tag;
    $(`.ver[data-repo="${repo}"]`).forEach(el => { el.textContent = tag; });
  };
  const reposSeen = new Set();
  $('.ver[data-repo]').forEach(el => {
    const r = el.dataset.repo;
    if (reposSeen.has(r)) return;
    reposSeen.add(r);
    if (window.kgyRel) {
      window.kgyRel(r).then(j => { if (j && j.tag_name) updateVerEls(r, j.tag_name); }).catch(() => {});
    }
  });

  // Search shortcut button in navbar
  const searchInput = d.getElementById('app-search');
  const navSearchBtn = d.getElementById('nav-search-btn');
  const focusSearch = () => {
    if (!searchInput) return;
    d.getElementById('catalog').scrollIntoView({ behavior: 'smooth', block: 'start' });
    setTimeout(() => searchInput.focus({ preventScroll: true }), 220);
  };
  if (navSearchBtn) navSearchBtn.addEventListener('click', focusSearch);

  // Placeholders bilingual sync
  const syncPlaceholders = () => {
    if (!searchInput) return;
    searchInput.placeholder = lang() === 'en'
      ? (searchInput.dataset.enPh || 'Search apps… (/)')
      : '앱 이름, 옛 이름, 기능 검색… (/)';
  };
  syncPlaceholders();

  // State for zone / platform / query / view
  let state = { zone: 'all', plat: 'all', q: '', view: 'cards' };
  try {
    const saved = localStorage.getItem('namu.view');
    if (saved === 'compact' || saved === 'cards') state.view = saved;
  } catch (e) {}

  const zonesWrap = d.getElementById('zones-wrap');
  const filterMeta = d.getElementById('filter-meta');
  const emptyState = d.getElementById('empty-state');
  const ztabs = $('.ztab');
  const pchips = $('.pchip');
  const vbtns = $('.vbtn');
  const cards = $('.card[data-slug]');
  const zoneBlocks = $('.zone-block[data-zone]');

  const applyView = () => {
    if (!zonesWrap) return;
    zonesWrap.classList.toggle('compact', state.view === 'compact');
    vbtns.forEach(b => {
      const on = b.dataset.view === state.view;
      b.classList.toggle('active', on);
      b.setAttribute('aria-pressed', String(on));
    });
  };

  const applyFilters = () => {
    const q = state.q.trim().toLowerCase();
    let shown = 0;

    cards.forEach(card => {
      const zOk = state.zone === 'all' || card.dataset.zone === state.zone;
      const pList = (card.dataset.plats || '').split(' ');
      const pOk = state.plat === 'all' || pList.includes(state.plat);
      const qOk = !q || (card.dataset.search || '').includes(q);
      const visible = zOk && pOk && qOk;
      card.hidden = !visible;
      if (visible) shown++;
    });

    zoneBlocks.forEach(zb => {
      const visInZone = $('.card[data-slug]', zb).filter(c => !c.hidden).length;
      zb.hidden = visInZone === 0;
      const cnt = zb.querySelector('.zcnt');
      if (cnt) cnt.textContent = visInZone;
    });

    if (emptyState) emptyState.hidden = shown > 0;
    if (filterMeta) {
      if (state.zone === 'all' && state.plat === 'all' && !q) {
        filterMeta.textContent = '';
      } else {
        filterMeta.textContent = lang() === 'en'
          ? `Showing ${shown} app${shown === 1 ? '' : 's'}`
          : `${shown}개 앱 표시 중`;
      }
    }
  };

  ztabs.forEach(b => b.addEventListener('click', () => {
    state.zone = b.dataset.zone;
    ztabs.forEach(t => {
      const on = t === b;
      t.classList.toggle('active', on);
      t.setAttribute('aria-selected', String(on));
    });
    applyFilters();
  }));

  pchips.forEach(b => b.addEventListener('click', () => {
    state.plat = b.dataset.plat;
    pchips.forEach(c => {
      const on = c === b;
      c.classList.toggle('active', on);
      c.setAttribute('aria-pressed', String(on));
    });
    applyFilters();
  }));

  vbtns.forEach(b => b.addEventListener('click', () => {
    state.view = b.dataset.view;
    try { localStorage.setItem('namu.view', state.view); } catch (e) {}
    applyView();
  }));

  if (searchInput) {
    searchInput.addEventListener('input', () => {
      state.q = searchInput.value;
      applyFilters();
    });
  }

  const resetBtn = d.getElementById('reset-filters');
  if (resetBtn) resetBtn.addEventListener('click', () => {
    state = { ...state, zone: 'all', plat: 'all', q: '' };
    if (searchInput) searchInput.value = '';
    ztabs.forEach(t => { const on = t.dataset.zone === 'all'; t.classList.toggle('active', on); t.setAttribute('aria-selected', String(on)); });
    pchips.forEach(c => { const on = c.dataset.plat === 'all'; c.classList.toggle('active', on); c.setAttribute('aria-pressed', String(on)); });
    applyFilters();
  });

  // Navbar zone shortcuts select the matching tab cleanly
  $('.nav-links a[data-jump-zone]').forEach(a => a.addEventListener('click', e => {
    const z = a.dataset.jumpZone;
    const btn = d.querySelector(`.ztab[data-zone="${z}"]`);
    if (btn) btn.click();
  }));

  // ── App Detail Modal ──
  const modal = d.getElementById('app-modal');
  const modalBody = d.getElementById('modal-body');
  const modalClose = d.getElementById('modal-close');
  let lastFocus = null;

  const esc = s => String(s || '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

  const openModal = slug => {
    const a = APPS[slug];
    if (!a || !modal || !modalBody) return;
    lastFocus = d.activeElement;
    const en = lang() === 'en';
    const ver = versions[a.repo] || a.ver || '';
    const shots = a.shots || [];
    const mainShot = shots[0];
    const thumbs = shots.length > 1
      ? `<div class="modal-thumbs">${shots.map((s, i) => `<button type="button" class="modal-thumb${i === 0 ? ' active' : ''}" data-shot-idx="${i}" aria-label="Screenshot ${i + 1}"><img src="${esc(s.src)}" alt=""></button>`).join('')}</div>`
      : '';
    const plats = a.platBadges.map(p => `<span class="plat-tag">${esc(p)}</span>`).join('');
    const wasHtml = a.was ? `<span class="was">${en ? '(formerly ' + esc(a.was) + ')' : '(옛 이름: ' + esc(a.was) + ')'}</span>` : '';

    let btnHtml = '';
    if (a.go) {
      btnHtml += `<a class="btn p" href="${esc(a.go[1])}">${esc(en ? a.go[0][1] : a.go[0][0])}</a>`;
    } else if (a.dlUrl) {
      btnHtml += `<a class="btn p" data-repo="${esc(a.repo)}" data-kdl="${esc(a.kdl)}" href="${esc(a.dlUrl)}">${en ? 'Download' : '다운로드'}</a>`;
    }
    if (a.site && !a.site.startsWith('https://github.com/')) {
      btnHtml += `<a class="btn" href="${esc(a.site)}">${en ? 'Visit site' : '자세히 보기'}</a>`;
    }
    (a.more || []).forEach(m => {
      if (m.href) btnHtml += `<a class="btn" href="${esc(m.href)}">${esc(en ? m.label[1] : m.label[0])}</a>`;
      else if (m.dlUrl) btnHtml += `<a class="btn" data-repo="${esc(m.repo)}" data-kdl="${esc(m.kdl)}" href="${esc(m.dlUrl)}">${esc(en ? m.label[1] : m.label[0])}</a>`;
    });
    btnHtml += `<a class="btn g" href="https://github.com/kgy9948/${esc(a.repo)}" target="_blank" rel="noopener">GitHub</a>`;

    modalBody.innerHTML = `
      <div class="modal-hd">
        <img src="${esc(a.icon)}" alt="" width="62" height="62">
        <div>
          <h2 id="modal-title">${esc(a.name)} ${ver ? `<span class="ver" data-repo="${esc(a.repo)}">${esc(ver)}</span>` : ''}</h2>
          <p class="one">${esc(en ? a.one[1] : a.one[0])}</p>
        </div>
      </div>
      ${mainShot ? `<div class="modal-shot"><img id="modal-main-img" src="${esc(mainShot.src)}" alt="${esc(en ? mainShot.alt[1] : mainShot.alt[0])}"></div>` : ''}
      ${thumbs}
      <p class="modal-desc">${en ? a.desc[1] : a.desc[0]}</p>
      <div class="modal-meta">${plats}${wasHtml}</div>
      <div class="modal-btns">${btnHtml}</div>
    `;

    // Wire multi-screenshot switcher
    $('.modal-thumb', modalBody).forEach(tb => {
      tb.addEventListener('click', () => {
        const s = shots[Number(tb.dataset.shotIdx)];
        if (!s) return;
        const mi = d.getElementById('modal-main-img');
        if (mi) { mi.src = s.src; mi.alt = en ? s.alt[1] : s.alt[0]; }
        $('.modal-thumb', modalBody).forEach(x => x.classList.toggle('active', x === tb));
      });
    });

    modal.hidden = false;
    d.body.style.overflow = 'hidden';
    modalClose.focus();
  };

  const closeModal = () => {
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    d.body.style.overflow = '';
    if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
  };

  if (modalClose) modalClose.addEventListener('click', closeModal);
  if (modal) modal.addEventListener('click', e => { if (e.target === modal) closeModal(); });

  d.addEventListener('click', e => {
    const opener = e.target.closest('[data-open-app]');
    if (!opener) return;
    if (e.target.closest('a.btn')) return;
    e.preventDefault();
    openModal(opener.dataset.openApp);
  });

  // Keyboard shortcuts: '/' focuses search, 'Esc' closes modal
  d.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      closeModal();
      return;
    }
    if (e.key === '/' && searchInput && !/INPUT|TEXTAREA/.test((d.activeElement || {}).tagName || '')) {
      e.preventDefault();
      focusSearch();
    }
  });

  // Re-sync on language toggle
  addEventListener('kgy:lang', () => {
    syncPlaceholders();
    applyFilters();
  });

  // Legacy hash redirect (#app-renow -> #app-rewynd)
  const checkHash = () => {
    const m = /^#app-([a-z0-9]+)$/i.exec(location.hash);
    if (!m) return;
    const key = m[1].toLowerCase();
    let target = d.getElementById('app-' + key);
    if (!target) {
      target = cards.find(c => (c.dataset.was || '').split(' ').includes(key));
    }
    if (target) {
      if (state.zone !== 'all' || state.plat !== 'all' || state.q) {
        if (resetBtn) resetBtn.click();
      }
      target.scrollIntoView({ behavior: 'smooth', block: 'center' });
      target.classList.add('flash');
      setTimeout(() => target.classList.remove('flash'), 2200);
    }
  };

  applyView();
  applyFilters();
  setTimeout(checkHash, 120);
  addEventListener('hashchange', checkHash);
})();
