const $ = (q, r = document) => r.querySelector(q), $$ = (q, r = document) => [...r.querySelectorAll(q)]
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches
const clamp = (x, a, b) => Math.min(b, Math.max(a, x))

/* ---- The download: the newest release, straight to its zip ---- */
fetch('https://api.github.com/repos/sshahriazz/video-studio/releases/latest').then(r => r.ok ? r.json() : Promise.reject()).then(r => {
  const zip = r.assets.find(a => a.name.endsWith('.zip'))
  if (!zip) return
  $$('[data-download]').forEach(a => a.href = zip.browser_download_url)
  $('[data-version]').textContent = `Version ${r.tag_name.replace(/^v/, '')}, ${Math.round(zip.size / 1e6)} MB`
}).catch(() => {})

/* ---- Things that come in ---- */
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('on'); seen.unobserve(e.target) } }), { rootMargin: '0px 0px -8% 0px' })
$$('.in').forEach(x => seen.observe(x))

/* ---- The page's timeline ---- */
const line = $('#line'), clips = $$('[data-clip]')
line.innerHTML = clips.map(c => `<a href="#${c.id}" style="--c:${c.dataset.c};--k:${c.dataset.k}">${c.dataset.clip}</a>`).join('') + '<i class="head"></i>'
const head = $('.head'), marks = $$('a', line)
let spans = []
function measure() {
  const top = clips.map(c => c.getBoundingClientRect().top + scrollY), end = document.documentElement.scrollHeight
  spans = top.map((t, i) => [t, (top[i + 1] ?? end) - t])
  // Long parts would push the short ones out of sight, so widths follow the square root.
  spans.forEach((s, i) => marks[i].style.setProperty('--n', Math.sqrt(s[1]).toFixed(1)))
  place()
}
// The playhead is where the middle of the screen is, and reaches both ends.
const reach = () => Math.max(1, document.documentElement.scrollHeight - innerHeight)
function place() {
  const at = scrollY + innerHeight * clamp(scrollY / reach(), 0, 1)
  let i = spans.findIndex(s => at < s[0] + s[1]); if (i < 0) i = spans.length - 1
  if (!marks[i]) return
  const part = clamp((at - spans[i][0]) / spans[i][1], 0, 1)
  head.style.transform = `translateX(${marks[i].offsetLeft + part * marks[i].offsetWidth}px)`
  marks.forEach((m, n) => n === i ? m.setAttribute('aria-current', 'true') : m.removeAttribute('aria-current'))
}
function goTo(x) {
  let i = marks.findIndex(m => x < m.offsetLeft + m.offsetWidth); if (i < 0) i = marks.length - 1
  const at = spans[i][0] + clamp((x - marks[i].offsetLeft) / marks[i].offsetWidth, 0, 1) * spans[i][1], h = document.documentElement.scrollHeight
  scrollTo({ top: at * reach() / h, behavior: 'instant' })
}
let held = false, moved = false
line.addEventListener('pointerdown', e => { held = true; moved = false; line.dataset.x = e.clientX })
addEventListener('pointermove', e => { if (!held) return; if (Math.abs(e.clientX - line.dataset.x) > 4) moved = true; if (moved) goTo(e.clientX) })
addEventListener('pointerup', () => held = false); addEventListener('pointercancel', () => held = false)
line.addEventListener('click', e => { if (moved) e.preventDefault() }); line.addEventListener('dragstart', e => e.preventDefault())
new ResizeObserver(measure).observe(document.body)

/* ---- Scroll and pointer, once a frame ---- */
const film = $('.film'), win = $('.win'), root = document.documentElement
let px = 0, py = 0, due = false
function frame() {
  due = false; place()
  if (!calm && innerWidth > 760 && scrollY < innerHeight) film.style.transform = `translate3d(${px * -14}px, ${scrollY * .22 + py * -8}px, 0) scale(1.04)`
  win.style.setProperty('--mx', px); win.style.setProperty('--my', py)
}
const soon = () => { if (!due) { due = true; requestAnimationFrame(frame) } }
addEventListener('scroll', soon, { passive: true })
addEventListener('pointermove', e => { if (calm || e.pointerType === 'touch') return; px = e.clientX / innerWidth * 2 - 1; py = e.clientY / innerHeight * 2 - 1; soon() }, { passive: true })

/* ---- The live editor ---- */
const fr = $('#frame'), stage = $('.stage'), els = Object.fromEntries($$('[data-el]', fr).map(x => [x.dataset.el, x]))
const NAMES = { title: 'Title', price: 'Price', btn: 'Button', photo: 'Picture' }
const BRANDS = [['#ffd23f', '#1b1a17', '#c81d3a'], ['#103c2d', '#f3f7ee', '#3f8f3a'], ['#d5edf5', '#0d2b36', '#d1421c'], ['#0d1117', '#f4f6fa', '#e0501c'], ['#c81d3a', '#ffffff', '#1b1a17']]
const first = Object.fromEntries(Object.entries(els).map(([k, x]) => [k, [x.getAttribute('style'), k === 'photo' ? '' : x.textContent]]))
let now = 'title', ratio = [9, 16]
const val = (x, k, d) => parseFloat(x.style.getPropertyValue(k)) || d
const fill = r => r.style.setProperty('--p', (r.value - r.min) / (r.max - r.min) * 100 + '%')
function size() {
  const b = stage.getBoundingClientRect(), h = Math.min(b.height * .94, b.width * .92 * ratio[1] / ratio[0]), w = h * ratio[0] / ratio[1]
  fr.style.setProperty('--fw', w + 'px'); fr.style.setProperty('--fh', h + 'px'); fr.style.setProperty('--fu', Math.min(w, h * .8) + 'px')
}
function pick(k) {
  now = k; for (const [n, x] of Object.entries(els)) x.classList.toggle('pick', n === k)
  const x = els[k], pic = k === 'photo'
  $('#what').textContent = NAMES[k]; $('#f-words').hidden = pic; $('#f-size').style.display = pic ? 'none' : 'grid'; $('#f-pic').style.display = pic ? 'grid' : 'none'
  if (!pic) { $('#words').value = x.textContent; $('#size').value = val(x, '--s', 1) * 100; $('#turn').value = val(x, '--t', 0) }
  $$('.panel input[type=range]').forEach(fill)
}
function brand(i) { ['--bg', '--tx', '--ac'].forEach((n, k) => fr.style.setProperty(n, BRANDS[i][k])); $$('#brands button').forEach((b, k) => b.setAttribute('aria-pressed', k === i)) }
function shape(r) { ratio = r.split(':').map(Number); $$('#formats button').forEach(b => b.setAttribute('aria-pressed', b.dataset.r === r)); size() }
function apart(n) { $('#apart').value = n; fill($('#apart')); fr.style.setProperty('--z', n / 100) }
function replay() { fr.classList.remove('play'); void fr.offsetWidth; fr.classList.add('play') }
fr.addEventListener('animationend', e => { if (e.animationName === 'a-zoom') fr.classList.remove('play') })
$('#brands').innerHTML = BRANDS.map((b, i) => `<button style="--c:${b[0]}" aria-label="Colours ${i + 1}"></button>`).join('')
$$('#brands button').forEach((b, i) => b.onclick = () => brand(i)); $$('#formats button').forEach(b => b.onclick = () => shape(b.dataset.r))
$('#words').oninput = e => els[now].textContent = e.target.value || ' '
$('#size').oninput = e => els[now].style.setProperty('--s', e.target.value / 100)
$('#turn').oninput = e => els[now].style.setProperty('--t', e.target.value + 'deg')
$('#bright').oninput = e => els.photo.style.setProperty('--br', e.target.value / 100)
$('#sat').oninput = e => els.photo.style.setProperty('--sa', e.target.value / 100)
$('#apart').oninput = e => { shown = true; apart(+e.target.value) }
$('#playit').onclick = () => { apart(0); replay() }
$('#undo').onclick = () => { for (const [k, x] of Object.entries(els)) { x.setAttribute('style', first[k][0]); if (k !== 'photo') x.textContent = first[k][1] } $('#bright').value = $('#sat').value = 100; brand(0); shape('9:16'); apart(0); pick('title') }
$$('input[type=range]').forEach(r => { fill(r); r.addEventListener('input', () => fill(r)) })
for (const [k, x] of Object.entries(els)) {
  x.addEventListener('pointerdown', e => {
    pick(k); if (k === 'photo') return
    e.preventDefault(); x.focus({ preventScroll: true }); x.setPointerCapture(e.pointerId)
    const [x0, y0, a, b] = [e.clientX, e.clientY, val(x, '--x', 0), val(x, '--y', 50)], w = fr.offsetWidth, h = fr.offsetHeight
    const move = m => {
      let nx = a + (m.clientX - x0) / w * 100, ny = b + (m.clientY - y0) / h * 100
      const snap = !m.metaKey && Math.abs(nx) < 2.2; if (snap) nx = 0
      $('#guide').classList.toggle('on', snap); x.style.setProperty('--x', clamp(nx, -48, 48)); x.style.setProperty('--y', clamp(ny, 3, 97))
    }
    const up = () => { x.removeEventListener('pointermove', move); $('#guide').classList.remove('on') }
    x.addEventListener('pointermove', move); x.addEventListener('pointerup', up, { once: true }); x.addEventListener('pointercancel', up, { once: true })
  })
  x.addEventListener('focus', () => pick(k)); x.addEventListener('dblclick', () => $('#words').focus())
  x.addEventListener('keydown', e => { const d = { ArrowLeft: ['--x', -1, 0], ArrowRight: ['--x', 1, 0], ArrowUp: ['--y', -1, 50], ArrowDown: ['--y', 1, 50] }[e.key]; if (d) { e.preventDefault(); x.style.setProperty(d[0], val(x, d[0], d[2]) + d[1] * (e.shiftKey ? 10 : 1)) } })
}
stage.addEventListener('pointermove', e => { if (calm || e.pointerType === 'touch') return; const b = stage.getBoundingClientRect(); fr.style.setProperty('--ry', ((e.clientX - b.left) / b.width - .5) * 9 + 'deg'); fr.style.setProperty('--rx', ((e.clientY - b.top) / b.height - .5) * -7 + 'deg') })
stage.addEventListener('pointerleave', () => { fr.style.setProperty('--ry', '0deg'); fr.style.setProperty('--rx', '0deg') })
new ResizeObserver(size).observe(stage); pick('title'); brand(0)
// Once, when it comes into view: the scene opens up and closes again, so people see that it is made of parts.
let shown = false
new IntersectionObserver((es, o) => { if (!es[0].isIntersecting) return; o.disconnect(); if (calm) return; replay()
  setTimeout(() => { if (shown) return; const t0 = performance.now(); const go = t => { if (shown) return; const k = (t - t0) / 3200; if (k >= 1) return apart(0); apart(Math.sin(Math.PI * k) ** .7 * 100); requestAnimationFrame(go) }; requestAnimationFrame(go) }, 1900) }, { threshold: .6 }).observe(stage)

/* ---- The tour of the window ---- */
const steps = $$('.steps li'), shots = $$('.win img')
function look(li) {
  steps.forEach(s => s.classList.toggle('now', s === li))
  const [x, y, k] = li.dataset.view.split(',').map(Number), W = win.clientWidth, H = win.clientHeight, ih = W * 1800 / 2880
  // The picture always covers the window.
  const s = Math.max(k, H / ih), tx = clamp(-x * W * s, W - W * s, 0), ty = clamp(-y * ih * s, H - ih * s, 0)
  shots.forEach((im, i) => { im.style.transform = `translate(${tx}px, ${ty}px) scale(${s})`; im.classList.toggle('off', i !== +li.dataset.shot) })
}
const pass = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) look(e.target) }), { rootMargin: !matchMedia('(max-width: 760px), (max-width: 1080px) and (orientation: portrait)').matches ? '-48% 0px -48% 0px' : '-70% 0px -26% 0px' })
steps.forEach(s => pass.observe(s)); look(steps[0]); addEventListener('resize', () => look($('.steps .now')))

/* ---- Videos ---- */
const load = v => { if (v.dataset.src) { v.src = v.dataset.src; delete v.dataset.src } }
const watch = new IntersectionObserver(es => es.forEach(e => { const v = e.target; if (e.isIntersecting) { load(v); if (!calm || !v.muted) v.play().catch(() => {}) } else { v.pause(); if (!v.muted) quiet() } }), { threshold: .3 })
const reels = $$('.reel')
function quiet() { reels.forEach(r => { const v = $('video', r); v.muted = true; r.classList.remove('loud'); $('.hear', r).textContent = 'Hear it' }) }
reels.forEach(r => { const v = $('video', r); watch.observe(v); $('button', r).onclick = () => { const on = v.muted; quiet(); hush(); load(v); if (on) { v.muted = false; v.currentTime = 0; v.play(); r.classList.add('loud'); $('.hear', r).textContent = 'Mute' } } })
const hero = $('.film video'); if (calm) { hero.removeAttribute('autoplay'); hero.pause() } else watch.observe(hero)

/* ---- The 3D shot under your finger ---- */
const orbit = $('#orbit'), ov = $('video', orbit), mo = $('#moment')
let want = 0, touched = false
function moment(k) { k = clamp(k, 0, 1); mo.value = k * 1000; fill(mo); $('#secs').textContent = (k * 6).toFixed(1) + ' s'; want = k; seek() }
function seek() { if (ov.readyState < 1 || ov.seeking) return; const t = want * (ov.duration - .05); if (Math.abs(ov.currentTime - t) > .01) ov.currentTime = t }
ov.addEventListener('seeked', seek); ov.addEventListener('loadedmetadata', seek)
new IntersectionObserver(es => { if (es[0].isIntersecting) { ov.preload = 'auto'; load(ov) } }, { rootMargin: '600px' }).observe(orbit)
mo.oninput = () => { touched = true; moment(mo.value / 1000) }
orbit.addEventListener('pointermove', e => { if (e.target === mo || (e.pointerType !== 'mouse' && !e.buttons)) return; touched = true; const b = orbit.getBoundingClientRect(); moment((e.clientX - b.left) / b.width) })
addEventListener('scroll', () => { if (touched || calm) return; const b = orbit.getBoundingClientRect(); if (b.top < innerHeight && b.bottom > 0) moment(1 - (b.bottom) / (innerHeight + b.height)) }, { passive: true })

/* ---- Close-ups ---- */
const VOICES = [['af_heart', 'Heart'], ['af_bella', 'Bella'], ['am_michael', 'Michael'], ['am_fenrir', 'Fenrir'], ['bf_emma', 'Emma, British'], ['bm_george', 'George, British'], ['hf_alpha', 'Alpha, Hindi'], ['ef_dora', 'Dora, Spanish'], ['ff_siwis', 'Siwis, French'], ['if_sara', 'Sara, Italian'], ['pf_dora', 'Dora, Portuguese']]
const chips = (id, dir, all) => { $(id).innerHTML = all.map(v => `<button data-v="${dir}/${v[0]}"><i><b></b></i>${v[1]}</button>`).join('') }
chips('#voices', 'voice', VOICES)
chips('#tunes', 'music', [['warm', 'Warm'], ['upbeat', 'Upbeat'], ['luxury', 'Luxury'], ['cinematic', 'Cinematic'], ['tech', 'Tech'], ['lofi', 'Lo-fi']])
chips('#noises', 'sound', [['whoosh', 'Whoosh'], ['pop', 'Pop'], ['impact', 'Impact'], ['register', 'Cash register'], ['camera', 'Camera'], ['sparkle', 'Sparkle']])
const say = new Audio()
function hush() { say.pause(); $$('.chips .on').forEach(x => x.classList.remove('on')) }
say.onended = hush
$$('.chips button').forEach(b => b.onclick = () => { const on = b.classList.contains('on'); hush(); if (on) return; quiet(); say.src = `media/${b.dataset.v}.m4a`; say.play().then(() => b.classList.add('on')).catch(hush) })

const caps = $('#caps'); caps.innerHTML = 'Every word lights up right on time'.split(' ').map(w => `<span>${w}</span>`).join(' ')
let word = 0; const visible = new Set(), vis = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)))
const fits = $('.fits'); let fit = 0
const nextScene = () => fits.style.setProperty('--s', ++fit % 4)
;[caps, fits].forEach(x => vis.observe(x))
const HOOKS = ['Paying too much?', '$1,500 a year on coffee', 'Your office brew is ruining it']
$$('#tries button').forEach((b, i) => b.onclick = () => { const h = $('#hooks'); h.textContent = HOOKS[i]; h.classList.remove('go-in'); void h.offsetWidth; h.classList.add('go-in'); $$('#tries button').forEach(x => x.setAttribute('aria-pressed', x === b)) })
if (!calm) { setInterval(() => { if (visible.has(caps)) { const s = $$('span', caps); s.forEach((x, i) => x.classList.toggle('on', i === word % (s.length + 1))); word++ } }, 360); setInterval(() => visible.has(fits) && nextScene(), 1900) }

$('.bars').innerHTML = Array.from({ length: 34 }, (_, i) => `<i style="--h:${(22 + 70 * Math.abs(Math.sin(i * .71) * Math.cos(i * .29 + 1))).toFixed(0)}"></i>`).join('')
$('#duck .mini').onclick = e => { const on = $('#duck').classList.toggle('ducked'); $('span', e.currentTarget).textContent = on ? 'Nobody speaks' : 'Someone speaks' }
$('#guides .mini').onclick = e => { const on = $('.phone').classList.toggle('on'); $('span', e.currentTarget).textContent = on ? 'Hide guides' : 'Show guides' }
$$('#ways button').forEach(b => b.onclick = () => { const c = $('#cuts'); c.className = 'cuts'; void c.offsetWidth; c.classList.add(b.textContent.toLowerCase()); $$('#ways button').forEach(x => x.classList.toggle('on', x === b)) })
const SAY = { ' ': 'Play or pause', z: 'Undo', b: 'Split at the playhead', d: 'Duplicate', e: 'Export' }, ks = $('#keysay'), ks0 = ks.textContent
$$('#keys kbd').forEach(k => { const a = () => { k.classList.add('on'); ks.textContent = SAY[k.dataset.k] }, z = () => { k.classList.remove('on'); ks.textContent = ks0 }; k.addEventListener('pointerenter', a); k.addEventListener('pointerleave', z) })

/* ---- Copy, and the name at the end ---- */
$('#copy').onclick = async e => { const b = e.currentTarget; try { await navigator.clipboard.writeText($('#cmd').textContent); b.textContent = 'Copied' } catch { getSelection().selectAllChildren($('#cmd')); b.textContent = 'Press ⌘C' } setTimeout(() => b.textContent = 'Copy', 2200) }
const C = [['#ffd23f', '#1b1a17'], ['#103c2d', '#9be15d'], ['#d5edf5', '#d1421c'], ['#0d1117', '#ff6b35'], ['#f3f7ee', '#c81d3a'], ['#9be15d', '#103c2d']]
const wd = $('#word'); wd.innerHTML = [...'Video Studio'].map((l, i) => l === ' ' ? '<b class="gap"></b>' : `<b style="--i:${i};--c:${C[i % 6][0]};--k:${C[i % 6][1]}">${l}</b>`).join('')
new IntersectionObserver((es, o) => { if (es[0].isIntersecting) { wd.classList.add('on'); setTimeout(() => wd.classList.add('set'), 1300); o.disconnect() } }, { threshold: .25 }).observe(wd)
