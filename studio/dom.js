// Browser adapter only: memory copies, DOM events, focus, history and Web Audio.
// The same compiled Blood functions provide the model, forecasts, text and PCM.
'use strict';
const el = (id) => document.getElementById(id),
  all = (selector) => Array.from(document.querySelectorAll(selector));
const decode = (x) => Uint8Array.from(atob(x), (c) => c.charCodeAt(0));
const encoder = new TextEncoder(),
  decoder = new TextDecoder('utf-8', { fatal: true });
async function mount() {
  const {
    instance: { exports: e },
  } = await WebAssembly.instantiate(decode(binary), {});
  e.__wasm_call_ctors();
  const bytes = (ptr, n) => new Uint8Array(e.memory.buffer, ptr, n);
  function put(data) {
    const ptr = e.blood_alloc(data.length, 16);
    if (!ptr) throw Error('allocation');
    bytes(ptr, data.length).set(data);
    return [ptr, data.length];
  }
  const atlas = put(decode(atlas64)),
    notes = put(decode(notes64)),
    outCap = 262144,
    out = e.blood_alloc(outCap, 16);
  function result(n) {
    const length = Number(n);
    if (length < 1 || length > outCap) throw Error('Blood refused this request');
    return decoder.decode(bytes(out, length));
  }
  function call(name, input, ...args) {
    const data = put(encoder.encode(JSON.stringify(input)));
    try {
      return result(e[name](...data, ...args, out, outCap));
    } finally {
      e.blood_free(...data);
    }
  }
  function run(brief, extra = {}) {
    return JSON.parse(call('hl_plan', { mode: 'rehearse', brief, ...extra }, ...atlas, ...notes));
  }
  // Render the Blood presentation grammar as fresh DOM nodes. The XML document
  // remains detached; never adopt script, event attributes, styles or user URLs.
  const tags = new Set(
    'p div h2 h3 span b strong button li details summary a small section option pre'.split(' ')
  );
  const attributes = new Set('class role aria-label data-event type value tabindex'.split(' '));
  function paint(id, markup) {
    const doc = new DOMParser().parseFromString('<output>' + markup + '</output>', 'application/xml');
    if (doc.documentElement.localName !== 'output' || doc.querySelector('parsererror'))
      throw Error('Unexpected presentation data');
    function copy(node) {
      if (node.nodeType === 3) return document.createTextNode(node.textContent);
      if (!tags.has(node.localName) || node.namespaceURI) throw Error('Unexpected presentation node');
      const fresh = document.createElement(node.localName);
      for (const { name, value } of node.attributes) {
        if (attributes.has(name)) fresh.setAttribute(name, value);
        if (
          node.localName === 'a' &&
          name === 'href' &&
          /^https:\/\/github\.com\/21ar\/open-ui\/blob\/[a-f0-9]{40}\/guides\/references\/[0-9]{10}\/DESIGN\.md$/.test(
            value
          )
        ) {
          fresh.href = value;
          fresh.rel = 'noopener noreferrer';
          fresh.target = '_blank';
        }
      }
      fresh.append(...Array.from(node.childNodes, copy));
      return fresh;
    }
    el(id).replaceChildren(...Array.from(doc.documentElement.childNodes, copy));
  }
  const show = (r, side) => call('hl_show', r, Number(side));
  document.querySelector('.skip').onclick = (ev) => {
    ev.preventDefault();
    el('main').focus();
    el('main').scrollIntoView({ block: 'start' });
  };
  const playback = el('play'),
    slider = el('balance'),
    info = el('audio-state'),
    volume = el('volume');
  const pcm = [0, 1].map((i) => {
    const n = 288000,
      p = e.blood_alloc(n * 4, 16);
    try {
      if (e.hl_sound(i, p, n) !== n) throw Error('PCM unavailable');
      el('wave' + i).setAttribute('d', result(e.hl_wave(p, n, out, outCap)));
      return new Float32Array(e.memory.buffer, p, n).slice();
    } finally {
      e.blood_free(p, n * 4);
    }
  });
  let ctx = null,
    master = null,
    tracks = [],
    running = false,
    started = 0,
    frame = 0,
    epoch = 0,
    model = {};
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  function gains() {
    tracks.forEach((t, i) =>
      t.gain.gain.setTargetAtTime([model.left, model.right][i], ctx.currentTime, 0.018)
    );
  }
  function mix(action, value) {
    model = JSON.parse(call('hl_mix', { action, value, model }));
    slider.value = model.value;
    slider.setAttribute('aria-valuetext', model.summary);
    el('scene').style.setProperty('--at', model.value + '%');
    el('harbor').textContent = model.value + '%';
    el('sea').textContent = model.sea + '%';
    el('recall').hidden = model.saved > 100;
    el('keep').disabled = model.dragging;
    el('wave0').style.opacity = 0.25 + 0.75 * model.left;
    el('wave1').style.opacity = 0.25 + 0.75 * model.right;
    if (action !== 'slide' && action !== 'begin') {
      info.textContent = (model.message ? model.message + ' ' : '') + model.status;
      info.dataset.saved = model.saved === model.value ? 'yes' : 'no';
    }
    gains();
  }
  mix('init');
  // Suppress the remainder of a canceled native range gesture until release.
  // A subsequent pointerdown or keyboard gesture starts its own transaction.
  let pointer = null,
    abandoned = false;
  slider.addEventListener('pointerdown', (ev) => {
    if (ev.isPrimary) {
      pointer = ev.pointerId;
      abandoned = false;
      mix('begin');
    }
  });
  slider.addEventListener('input', () => {
    if (abandoned) {
      slider.value = model.value;
      return;
    }
    mix('slide', slider.valueAsNumber);
  });
  const end = () => {
    if (model.dragging) mix('end');
  };
  const cancel = () => {
    if (model.dragging) {
      abandoned = pointer !== null;
      mix('cancel');
    }
  };
  window.addEventListener('pointerup', (ev) => {
    if (ev.pointerId === pointer) {
      pointer = null;
      abandoned = false;
      end();
    }
  });
  slider.addEventListener('change', () => {
    if (!abandoned) end();
  });
  window.addEventListener('pointercancel', (ev) => {
    if (ev.pointerId === pointer) {
      cancel();
      pointer = null;
    }
  });
  slider.addEventListener('blur', cancel);
  slider.addEventListener('keydown', (ev) => {
    if (ev.key !== 'Escape') abandoned = false;
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && !el('scene').closest('section').hidden) {
      event.preventDefault();
      if (model.dragging) cancel();
      else mix('cancel');
    }
  });
  all('[data-value]').forEach((b) =>
    b.addEventListener('click', () => mix('preset', Number(b.dataset.value)))
  );
  el('keep').onclick = () => mix('save');
  el('recall').onclick = () => mix('recall');
  function update() {
    if (!running) return;
    const seconds = Math.max(0, ctx.currentTime - started) % 12;
    if (!reduced.matches) el('needle').style.left = (seconds / 12) * 100 + '%';
    const label = '0:' + String(Math.floor(seconds)).padStart(2, '0');
    if (el('stamp').textContent !== label) el('stamp').textContent = label;
    frame = requestAnimationFrame(update);
  }
  function stop() {
    epoch++;
    running = false;
    cancelAnimationFrame(frame);
    for (const t of tracks) {
      t.gain.gain.setTargetAtTime(0, ctx.currentTime, 0.01);
      t.node.stop(ctx.currentTime + 0.06);
    }
    tracks = [];
    playback.disabled = false;
    playback.querySelector('span').textContent = 'Play mix';
    playback.setAttribute('aria-pressed', 'false');
    el('play-icon').setAttribute('d', 'M1 1L13 8 1 15Z');
    el('needle').style.left = '0';
    el('stamp').textContent = '0:00';
  }
  volume.oninput = () => {
    el('gain').textContent = volume.value + '%';
    if (master) master.gain.setTargetAtTime(volume.valueAsNumber / 100, ctx.currentTime, 0.015);
  };
  playback.onclick = async () => {
    if (running) {
      stop();
      return;
    }
    const token = ++epoch;
    playback.disabled = true;
    info.textContent = 'Starting audio…';
    try {
      if (!ctx) {
        ctx = new AudioContext();
        master = ctx.createGain();
        master.connect(ctx.destination);
      }
      await ctx.resume();
      if (token !== epoch) return;
      if (ctx.state !== 'running') throw Error('Audio suspended');
      master.gain.value = volume.valueAsNumber / 100;
      tracks = pcm.map((data) => {
        const buffer = ctx.createBuffer(1, data.length, 24000);
        buffer.copyToChannel(data, 0);
        const node = ctx.createBufferSource(),
          gain = ctx.createGain();
        node.buffer = buffer;
        node.loop = true;
        gain.gain.value = 0;
        node.connect(gain).connect(master);
        return { node, gain };
      });
      started = ctx.currentTime + 0.018;
      gains();
      tracks.forEach((t) => t.node.start(started));
      running = true;
      playback.disabled = false;
      playback.setAttribute('aria-pressed', 'true');
      playback.querySelector('span').textContent = 'Stop mix';
      el('play-icon').setAttribute('d', 'M1 2H13V14H1Z');
      info.textContent = model.status;
      update();
    } catch {
      if (token !== epoch) return;
      stop();
      info.textContent = 'Audio unavailable. Keep a mix from the descriptions or try Play again.';
    }
  };
  const leave = () => {
    stop();
    cancel();
    mix('leave');
  };
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) leave();
  });
  window.addEventListener('pagehide', leave);
  window.addEventListener('blur', cancel);
  let events = [];
  function payment(move) {
    events = move === 'reset' ? [] : [...events, move];
    const state = JSON.parse(call('hl_transfer', { events }));
    if (!state.ok) {
      el('tip').textContent = state.error;
      return;
    }
    el('outcome').textContent = state.title;
    el('receipt').dataset.stage = state.stage;
    el('explain').textContent = state.body;
    el('request').textContent = state.id;
    el('total').textContent = state.total;
    el('fee').textContent = state.fee;
    paint('transfer-buttons', state.controls);
    el('safe-count').textContent = state.count;
    el('risky-count').textContent = state.other;
    el('safe-count')
      .closest('.counts')
      .classList.toggle('split', state.count !== state.other);
    el('tip').textContent = state.tip;
    paint('events', state.log);
    el('event-box').hidden = !events.length;
  }
  el('transfer-buttons').onclick = (event) => {
    const b = event.target.closest('[data-event]');
    if (b) {
      payment(b.dataset.event);
      el('outcome').focus({ preventScroll: true });
    }
  };
  payment('reset');
  let flow,
    position = 0;
  function replay(next) {
    const s = JSON.parse(call('hl_replay', { flow, fault: el('scenario').value, step: next }));
    if (!s.ok) {
      el('lesson').textContent = s.error;
      return;
    }
    position = s.step;
    for (const id of ['proposed', 'competing', 'position', 'lesson']) el(id).textContent = s[id];
    el('step').disabled = s.done;
    el('step').textContent = s.next;
    el('rewind').disabled = !s.step;
    if (s.done) el('rewind').focus({ preventScroll: true });
  }
  el('scenario').onchange = () => replay(0);
  el('step').onclick = () => replay(position + 1);
  el('rewind').onclick = () => {
    replay(0);
    el('step').focus({ preventScroll: true });
  };
  function rehearse(focus, review = false) {
    const extra = { detail: 'full' };
    if (el('less').checked) extra.context = { constraints: ['No motion'] };
    if (el('retain').checked) extra.authority = 'extension';
    if (review) {
      extra.mode = 'review';
      const evidence = {};
      if (el('trace').value.trim()) extra.trace_text = el('trace').value;
      if (el('token').value.trim()) extra.tokens = { text: el('token').value.trim() };
      if (el('component').value.trim()) extra.components = [el('component').value.trim()];
      if (el('source').value) evidence.source = el('source').value;
      if (el('keys').value) evidence.keyboard = el('keys').value === 'yes';
      if (el('quiet').value) evidence.reduced_equivalent = el('quiet').value === 'yes';
      extra.evidence = evidence;
    }
    const packet = run(el('problem').value, extra);
    paint('answer', show(packet, false));
    el('json').textContent = JSON.stringify(packet, null, 2);
    el('copy').textContent = 'Copy JSON';
    el('answer-status').textContent = packet.intent?.job || packet.error;
    el('experiment').hidden = !packet.rehearsal?.found;
    if (!el('experiment').hidden) {
      flow = packet.intent.flow;
      paint('scenario', show(packet, 2));
      replay(0);
    }
    if (focus) el('answer').focus();
  }
  el('review').onclick = () => rehearse(true, true);
  el('sample').onclick = () => {
    el('source').value =
      '<style> .row:hover { transition: all 1s; font-size:9px } </style>\n<div class="row" onclick="moveUp()">Move up</div>';
    rehearse(true, true);
  };
  el('clear').onclick = () => {
    for (const id of ['source', 'keys', 'quiet', 'trace', 'token', 'component']) el(id).value = '';
    rehearse(false);
    el('source').focus();
  };
  el('ask').onsubmit = (event) => {
    event.preventDefault();
    rehearse(true);
  };
  all('[data-try]').forEach(
    (b) =>
      (b.onclick = () => {
        el('problem').value = b.dataset.try;
        rehearse(true);
      })
  );
  el('copy').onclick = async () => {
    try {
      await navigator.clipboard.writeText(el('json').textContent);
      el('copy').textContent = 'Copied';
    } catch {
      const r = document.createRange();
      r.selectNodeContents(el('json'));
      const s = getSelection();
      s.removeAllRanges();
      s.addRange(r);
      el('copy').textContent = 'Selected · copy with Ctrl+C';
    }
  };
  function route(focus) {
    const next = location.hash.slice(1);
    const page = ['soundings', 'transfer', 'brief'].includes(next) ? next : 'soundings';
    if (page !== 'soundings') leave();
    all('[data-route]').forEach((s) => (s.hidden = s.dataset.route !== page));
    all('nav a').forEach((a) =>
      a.hash === '#' + page ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current')
    );
    const heading = document.querySelector('section:not([hidden]) h1');
    document.title = heading.textContent + ' · Hardlight';
    if (focus) {
      heading.focus({ preventScroll: true });
      scrollTo(0, 0);
    }
  }
  all('[data-use]').forEach(
    (b) =>
      (b.onclick = () => {
        el('problem').value = el(b.dataset.use).textContent;
        el('less').checked = false;
        el('retain').checked = false;
        rehearse(false);
        location.hash = 'brief';
      })
  );
  paint('sound-notes', show(run(el('sound-prompt').textContent), true));
  paint('payment-notes', show(run(el('pay-prompt').textContent), true));
  rehearse(false);
  window.addEventListener('hashchange', () => route(true));
  route(false);
  el('local').textContent = 'Blood → WebAssembly · runs offline';
  document.body.dataset.ready = 'true';
}
mount().catch((error) => {
  el('unavailable').hidden = false;
  document.body.dataset.ready = 'failed';
  console.error(error.message);
});
