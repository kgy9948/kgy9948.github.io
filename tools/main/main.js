(() => {
  const d = document, body = d.body, $ = (s, r = d) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  // 들어올 때 셔터: 켜는 것은 main.html 의 짧은 스크립트, 여기서는 끝내기와 다시 보기
  let tm; const end = () => { clearTimeout(tm); body.classList.remove('intro-on'); try { sessionStorage.setItem('kgyIntro', '1'); } catch (e) {} };
  const play = () => { if (reduce) return; body.classList.remove('intro-on'); void body.offsetWidth; scrollTo(0, 0); body.classList.add('intro-on'); tm = setTimeout(end, 1900); };
  if (body.classList.contains('intro-on')) tm = setTimeout(end, 1900);
  d.getElementById('intro').addEventListener('click', end);
  addEventListener('keydown', e => { if (body.classList.contains('intro-on')) end(); });
  d.getElementById('replay').addEventListener('click', play);
  // 옛 이름으로 된 주소 (#app-renow) 도 새 카드로
  const old = /^#app-(\w+)$/.exec(location.hash), to = old && !d.getElementById(old[0].slice(1)) && $('.app[data-was]').find(e => e.dataset.was === old[1]); if (to) location.replace('#' + to.id);
  // 화면 밖 구역의 움직임은 멈춤
  const io = new IntersectionObserver(es => es.forEach(e => e.target.classList.toggle('off', !e.isIntersecting)), { rootMargin: '80px' });
  $('.z').forEach(z => io.observe(z));
  // 최신 버전
  $('.ver[data-repo]').forEach(el => kgyRel(el.dataset.repo).then(j => { if (j && j.tag_name) el.textContent = j.tag_name; }).catch(() => {}));
  // Recording LABS: 타임코드
  const tc = d.getElementById('tc'), t0 = performance.now(), p2 = n => String(n).padStart(2, '0');
  if (!reduce) setInterval(() => { if (tc.closest('.off')) return; const s = (performance.now() - t0) / 1000; tc.textContent = [s / 3600, s / 60 % 60, s % 60, s % 1 * 30].map(x => p2(Math.floor(x))).join(':'); }, 66);
  // PC FIX BUILDING: 엘리베이터가 보고 있는 층으로
  const car = d.getElementById('car'), fl = $('.flr'); let hold = null, cur = null;
  const go = f => { if (!f || f === cur) return; cur = f; car.textContent = f.dataset.floor; car.style.setProperty('--y', f.offsetTop + f.offsetHeight / 2 - car.offsetHeight / 2 + 'px'); };
  const near = () => { if (hold) return; const m = innerHeight / 2; let b, bd = 1e9; fl.forEach(f => { const r = f.getBoundingClientRect(), x = Math.abs(r.top + r.height / 2 - m); if (x < bd) { bd = x; b = f; } }); go(b); };
  fl.forEach(f => { ['pointerenter', 'focusin'].forEach(v => f.addEventListener(v, () => { hold = f; go(f); })); ['pointerleave', 'focusout'].forEach(v => f.addEventListener(v, () => { hold = null; })); });
  let tk = 0; addEventListener('scroll', () => { if (!tk) tk = requestAnimationFrame(() => { tk = 0; near(); }); }, { passive: true });
  // Connect mix: 고른 기기를 모두 잇는 앱끼리 선으로 연결
  const net = d.getElementById('net'), svg = net.querySelector('svg'), nodes = $('.node', net), out = d.getElementById('mixout'), bs = $('.patch button');
  const cable = () => { const o = net.getBoundingClientRect(), on = nodes.filter(n => !n.classList.contains('dim')); let h = '';
    for (let i = 1; i < on.length; i++) { const a = on[i - 1].getBoundingClientRect(), b = on[i].getBoundingClientRect(); let p;
      if (Math.abs(a.top - b.top) < 8) { const y = a.top - o.top + 55, x1 = a.right - o.left, x2 = b.left - o.left; p = `M${x1} ${y}C${x1 + 26} ${y + 34} ${x2 - 26} ${y + 34} ${x2} ${y}`; }
      else { const x1 = a.left + a.width / 2 - o.left, x2 = b.left + b.width / 2 - o.left, y1 = a.bottom - o.top, y2 = b.top - o.top; p = `M${x1} ${y1}C${x1} ${y1 + 34} ${x2} ${y2 - 34} ${x2} ${y2}`; }
      h += `<path d="${p}"/><path class="s" d="${p}"/>`; }
    svg.innerHTML = h; };
  const mix = () => { const s = bs.filter(b => b.getAttribute('aria-pressed') === 'true'), E = d.documentElement.lang === 'en', hit = [];
    nodes.forEach(n => { const k = n.dataset.links.split(' '), ok = s.every(b => k.includes(b.dataset.k)); n.classList.toggle('dim', !ok); if (ok) hit.push(n.dataset.name); });
    out.textContent = !s.length ? '' : hit.length ? hit.join(' · ') : (E ? 'No app connects all of these yet.' : '모두 한꺼번에 잇는 앱은 아직 없습니다.'); cable(); };
  bs.forEach(b => b.addEventListener('click', () => { b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') !== 'true'); mix(); }));
  addEventListener('kgy:lang', () => { mix(); cur = null; near(); });
  new ResizeObserver(() => { cable(); cur = null; near(); }).observe(net); near();
})();
