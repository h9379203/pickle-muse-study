/* 교안의 놀이 부품. 진짜 AI를 부르지 않고, 바깥으로 아무것도 보내지 않는다. 진행 상황만 이 브라우저에 저장한다. */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const el = (t, c, h) => { const n = document.createElement(t); if (c) n.className = c; if (h != null) n.innerHTML = h; return n; };
  const db = { get(k, d) { try { return JSON.parse(localStorage.getItem('pm-' + k)) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem('pm-' + k, JSON.stringify(v)); } catch { /* 저장이 막힌 브라우저 */ } } };
  const data = r => JSON.parse($('script[type="application/json"]', r).textContent);
  const say = (box, ok, html) => { box.hidden = false; box.className = 'say ' + (ok ? 'ok' : 'no'); box.innerHTML = html; };

  /* 설명 수준 */
  const setLevel = v => { document.documentElement.dataset.level = v; db.set('level', v); $$('.level button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v)); };
  $$('.level button').forEach(b => b.onclick = () => setLevel(b.dataset.v));
  setLevel(db.get('level', 'easy'));

  /* 도장 */
  const paint = () => { const s = db.get('stamps', []); $$('[data-stamp]').forEach(a => a.classList.toggle('got', s.includes(a.dataset.stamp))); const c = $('#stampCount'); if (c) c.textContent = s.length ? `도장 7개 가운데 ${s.length}개를 모았어요.` : '단원 끝의 확인 문제를 모두 맞히면 도장이 찍혀요.'; };
  paint();
  const reset = $('#reset'); if (reset) reset.onclick = () => { db.set('stamps', []); db.set('todo', {}); paint(); };

  /* 문제: 틀리면 까닭을 보여 주고 다시 고르게 한다 */
  $$('.quiz').forEach(q => {
    const box = $('.say', q);
    $$('.opts button', q).forEach(b => b.onclick = () => {
      const ok = 'ok' in b.dataset; b.classList.add(ok ? 'ok' : 'no');
      say(box, ok, `<b>${ok ? '맞아요!' : '다시 생각해 봐요.'}</b> ${b.dataset.why}`);
      if (!ok) { b.disabled = true; return; }
      $$('.opts button', q).forEach(x => x.disabled = true); q.dataset.done = '1';
      const c = q.closest('.check');
      if (c && $$('.quiz', c).every(x => x.dataset.done)) {
        const s = new Set(db.get('stamps', [])); s.add(c.dataset.lesson); db.set('stamps', [...s]); paint(); $('.done', c).hidden = false;
      }
    });
  });

  /* 카드 나누기 */
  $$('.sort').forEach(r => {
    const { bins, items } = data(r); let i = 0, hit = 0;
    const cnt = el('p', 'count'), card = el('div', 'card'), row = el('div', 'bins'), box = el('div', 'say'), next = el('button', 'main', '다음 카드');
    box.setAttribute('aria-live', 'polite'); r.append(cnt, card, row, box, next);
    const show = () => {
      if (i >= items.length) {
        cnt.textContent = ''; card.innerHTML = `${items.length}장 가운데 ${hit}장을 한 번에 맞혔어요.`; row.hidden = box.hidden = true;
        next.hidden = false; next.textContent = '처음부터 다시'; next.onclick = () => { i = hit = 0; row.hidden = false; show(); }; return;
      }
      const it = items[i]; cnt.textContent = `${i + 1} / ${items.length}`; card.innerHTML = it.t; box.hidden = next.hidden = true; row.innerHTML = '';
      bins.forEach(b => {
        const x = el('button', b.c || '', b.n + (b.s ? `<small>${b.s}</small>` : ''));
        x.onclick = () => {
          const ok = it.a.includes(b.k); if (ok) hit++;
          $$('button', row).forEach((y, j) => { y.disabled = true; y.classList.toggle('dim', !it.a.includes(bins[j].k)); }); x.classList.add('pick');
          say(box, ok, `<b>${ok ? '맞아요!' : '이 카드는 “' + bins.filter(z => it.a.includes(z.k)).map(z => z.n).join('” 또는 “') + '” 쪽이에요.'}</b> ${it.w}`);
          next.hidden = false; next.textContent = i + 1 < items.length ? '다음 카드' : '결과 보기'; next.onclick = () => { i++; show(); if (i < items.length) $('button', row).focus({ preventScroll: true }); }; next.focus({ preventScroll: true });
        };
        row.append(x);
      });
    };
    show();
  });

  /* 같은 부탁, 두 결과 */
  $$('.race').forEach(r => {
    const st = data(r), [a, b] = $$('.lane ol', r), go = $('.main', r), box = $('.say', r); let i = 0;
    go.onclick = () => {
      if (i >= st.length) { a.innerHTML = b.innerHTML = ''; i = 0; box.hidden = true; go.textContent = '한 걸음 더'; }
      $$('li.new', r).forEach(x => x.classList.remove('new'));
      const s = st[i++]; if (s.a) a.append(el('li', 'new', s.a)); if (s.b) b.append(el('li', 'new' + (s.ask ? ' ask' : ''), s.b));
      box.hidden = false; box.className = 'say'; box.innerHTML = s.say; if (i >= st.length) go.textContent = '처음부터 다시';
    };
    go.click();
  });

  /* 누르면 설명이 바뀌는 버튼 묶음 */
  $$('.tabs').forEach(r => {
    const bs = $$('.pill', r), box = $('.say', r);
    const pick = b => { bs.forEach(x => x.setAttribute('aria-pressed', x === b)); box.hidden = false; box.className = 'say'; box.innerHTML = b.dataset.say; if (b.dataset.level) setLevel(b.dataset.level); if (r.dataset.keep) db.set(r.dataset.keep, bs.indexOf(b)); };
    bs.forEach(b => b.onclick = () => pick(b));
    const k = r.dataset.keep ? db.get(r.dataset.keep, -1) : 0; if (bs[k]) { const lv = db.get('level', 'easy'); pick(bs[k]); setLevel(lv); }
  });

  /* 부탁 만들기 */
  $$('.build').forEach(r => {
    const M = data(r), pick = $('.pick', r), form = $('.pieces', r), note = $('.note', r), miss = $('.say', r), copy = $('.main', r); let m = 0, sel;
    const draw = () => {
      const P = M[m].p; note.textContent = P.map((x, i) => sel[i] < 0 ? '' : x.o[sel[i]]).filter(Boolean).join('\n') || '아직 빈 쪽지예요. 위에서 조각을 골라 보세요.';
      const gone = P.filter((_, i) => sel[i] < 0); copy.disabled = gone.length === P.length;
      miss.className = 'say ' + (gone.length ? '' : 'ok');
      miss.innerHTML = gone.length ? '<b>비서가 헷갈릴 일</b><br>' + gone.map(x => x.miss).join('<br>') : '<b>네 조각이 다 모였어요!</b> 이제 비서가 마음대로 짐작할 일이 줄었어요.';
      $$('.piece', form).forEach((f, i) => $$('button', f).forEach((b, j) => b.setAttribute('aria-pressed', sel[i] === j)));
    };
    const load = k => {
      m = k; sel = M[m].p.map(() => -1); form.innerHTML = ''; $$('button', pick).forEach((b, j) => b.setAttribute('aria-pressed', j === m));
      M[m].p.forEach((x, i) => { const f = el('fieldset', 'piece', `<legend>${x.n}</legend>`), row = el('div', 'row'); x.o.forEach((o, j) => { const b = el('button', 'pill', o); b.type = 'button'; b.onclick = () => { sel[i] = sel[i] === j ? -1 : j; draw(); }; row.append(b); }); f.append(row); form.append(f); });
      draw();
    };
    M.forEach((x, j) => { const b = el('button', 'pill', x.t); b.type = 'button'; b.onclick = () => load(j); pick.append(b); });
    copy.onclick = async () => { let ok = true; try { await navigator.clipboard.writeText(note.textContent); } catch { ok = false; const g = getSelection(); g.selectAllChildren(note); } copy.textContent = ok ? '복사했어요' : '글을 선택했어요. 직접 복사하세요'; setTimeout(() => copy.textContent = '쪽지 복사하기', 1800); };
    load(0);
  });
  $$('[data-copy]').forEach(b => b.onclick = async () => { const n = $(b.dataset.copy), t = b.textContent; try { await navigator.clipboard.writeText(n.textContent.trim()); b.textContent = '복사했어요'; } catch { getSelection().selectAllChildren(n); b.textContent = '글을 선택했어요. 직접 복사하세요'; } setTimeout(() => b.textContent = t, 1800); });

  /* 모의 휴대폰 */
  $$('.sim').forEach(r => {
    const S = data(r), log = $('.log', r), opts = $('.phone .opts', r), box = $('.say', r), end = $('.done', r), num = $('.top small', r); let i, first, tried;
    const add = (c, h) => { log.append(el('div', c, h)); log.scrollTop = log.scrollHeight; };
    const step = () => {
      if (i >= S.length) {
        opts.innerHTML = ''; num.textContent = '끝'; end.hidden = false;
        $('p', end).textContent = `${S.length}번의 결정 가운데 ${first}번을 처음에 바로 잘 골랐어요. ` + (first === S.length ? '비서를 이끄는 솜씨가 훌륭해요!' : '한 번 더 하면서 다른 선택도 눌러 보세요.');
        return;
      }
      const s = S[i]; tried = false; num.textContent = `${i + 1} / ${S.length}`; add('a', s.a); opts.innerHTML = '';
      s.o.forEach(o => {
        const b = el('button', '', o.t); b.onclick = () => {
          say(box, o.ok, `<b>${o.ok ? '좋은 결정이에요.' : '이런 일이 생겨요.'}</b> ${o.w}`);
          if (!o.ok) { tried = true; b.disabled = true; b.classList.add('no'); return; }
          if (!tried) first++; add('u', o.t); i++; step();
        }; opts.append(b);
      });
    };
    const start = () => { i = first = 0; log.innerHTML = ''; end.hidden = true; box.hidden = true; add('u', r.dataset.ask); step(); };
    $('.again', r).onclick = start; start();
  });

  /* 틀린 곳 찾기 */
  $$('.spot').forEach(r => {
    const box = $('.say', r), left = $('.count', r), all = $$('td button', r), bad = all.filter(b => 'bad' in b.dataset); let n = 0;
    all.forEach(b => b.onclick = () => {
      const x = 'bad' in b.dataset; if (x && !b.classList.contains('hit')) n++;
      b.classList.add(x ? 'hit' : 'fine'); say(box, x, `<b>${x ? '찾았어요!' : '여기는 맞아요.'}</b> ${b.dataset.why || '원래 안내문과 똑같아요.'}`);
      left.textContent = n < bad.length ? `틀린 곳 ${bad.length}개 가운데 ${n}개를 찾았어요.` : '세 군데를 모두 찾았어요!'; if (n === bad.length) $('.done', r).hidden = false;
    });
  });

  /* 활용법 갈래 고르기 */
  $$('.filter .pill').forEach(b => b.onclick = () => { $$('.filter .pill').forEach(x => x.setAttribute('aria-pressed', x === b)); $$('.tips li').forEach(x => { x.hidden = !!b.dataset.kind && x.dataset.kind !== b.dataset.kind; }); });

  /* 점검표 */
  const todo = db.get('todo', {}); $$('.todo input').forEach(c => { c.checked = !!todo[c.id]; c.onchange = () => { todo[c.id] = c.checked; db.set('todo', todo); }; });
})();
