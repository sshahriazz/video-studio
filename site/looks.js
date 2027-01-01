(() => {
/* ---- Templates: the app's own, in a rail that turns towards the middle ---- */
const rail = $('#rail'), GOALS = ['All', ...new Set(TEMPLATES.map(t => t.group))]
let cards = [], middle = null, goal = 'All'
$('#goals').innerHTML = GOALS.map(g => `<button aria-pressed="${g === goal}">${g}</button>`).join('')
const plays = new IntersectionObserver(es => es.forEach(e => { const v = e.target.firstChild; if (e.isIntersecting) { load(v); if (!calm) v.play().catch(() => {}) } else v.pause() }), { rootMargin: '0px 120px' })
function turn() {
  const w = rail.clientWidth, c = rail.scrollLeft + w / 2; let best = null, near = 1e9
  for (const x of cards) {
    const d = x.offsetLeft - rail.offsetLeft + x.offsetWidth / 2 - c, k = clamp(d / (w * .55), -1, 1)
    if (!calm) { x.style.setProperty('--off', k.toFixed(3)); x.style.setProperty('--near', (1 - Math.min(1, Math.abs(d) / x.offsetWidth)).toFixed(3)) }
    if (Math.abs(d) < near) { near = Math.abs(d); best = x }
  }
  if (best && best !== middle) {
    middle = best; const t = TEMPLATES.find(t => t.id === best.dataset.id)
    $('#asks').innerHTML = `<h3>${t.title}</h3><p>${t.about}. It asks for:</p><ul>${t.asks.map((a, i) => `<li style="--i:${i}">${a}</li>`).join('')}</ul>`
  }
}
const centre = (x, how) => rail.scrollTo({ left: x.offsetLeft - rail.offsetLeft + x.offsetWidth / 2 - rail.clientWidth / 2, behavior: calm ? 'instant' : how })
function fillRail() {
  cards.forEach(c => plays.unobserve(c)); middle = null
  rail.innerHTML = TEMPLATES.filter(t => goal === 'All' || t.group === goal).map(t => `<button class="card" data-id="${t.id}" style="--c:${t.ground}" aria-label="${t.title}"><video muted loop playsinline preload="none" data-src="made/${t.id}.mp4"></video></button>`).join('')
  cards = $$('.card', rail); cards.forEach(c => { plays.observe(c); c.onclick = () => dragged || centre(c, 'smooth') })
  centre(cards[Math.min(2, Math.floor((cards.length - 1) / 2))], 'instant'); turn()
}
$$('#goals button').forEach(b => b.onclick = () => { goal = b.textContent; $$('#goals button').forEach(x => x.setAttribute('aria-pressed', x === b)); fillRail() })
rail.addEventListener('scroll', () => requestAnimationFrame(turn), { passive: true }); addEventListener('resize', turn)
rail.addEventListener('keydown', e => { const d = { ArrowLeft: -1, ArrowRight: 1 }[e.key]; if (!d) return; e.preventDefault(); const x = cards[clamp(cards.indexOf(middle) + d, 0, cards.length - 1)]; centre(x, 'smooth') })
// A mouse can pull the rail too. Fingers scroll it by themselves.
let pulled = null, dragged = false
rail.addEventListener('pointerdown', e => { dragged = false; if (e.pointerType === 'mouse') pulled = [e.clientX, rail.scrollLeft] })
addEventListener('pointermove', e => { if (!pulled) return; const d = e.clientX - pulled[0]; if (Math.abs(d) > 4) { dragged = true; rail.classList.add('held') } if (dragged) rail.scrollLeft = pulled[1] - d })
addEventListener('pointerup', () => { if (pulled && dragged && middle) centre(middle, 'smooth'); pulled = null; rail.classList.remove('held') })
rail.addEventListener('dragstart', e => e.preventDefault())
fillRail()

/* ---- Looks: the app's settings, drawn with SVG ---- */
const FONTS = [['Bricolage', 'Bricolage', 800], ['Anton', 'Anton', 400], ['Titan One', 'Titan One', 400], ['Bangers', 'Bangers', 400], ['Righteous', 'Righteous', 400], ['Monoton', 'Monoton', 400], ['Abril Fatface', 'Abril Fatface', 400], ['Pacifico', 'Pacifico', 400], ['Marker', 'Permanent Marker', 400]]
const ring = (n, f) => Array.from({ length: n }, (_, i) => { const a = i / n * 2 * Math.PI - Math.PI / 2, r = f(i, a); return `${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)}` }).join(' ')
const BEHIND = { Nothing: '', Burst: `<polygon class="back" points="${ring(40, i => i % 2 ? 250 : 205)}"/>`, Flower: `<polygon class="back" points="${ring(180, (i, a) => 215 + 32 * Math.cos(a * 9))}"/>`, Blob: `<polygon class="back" points="${ring(120, (i, a) => 222 + 26 * Math.sin(a * 2 + 1) + 18 * Math.cos(a * 3))}"/>`, Heart: '<path class="back still" d="M0 225C-310 40-250-215-105-215-45-215-12-175 0-140 12-175 45-215 105-215 250-215 310 40 0 225Z"/>' }
const COMES = { Pop: 'pop', Bounce: 'bounce', 'Fly together': 'fly', 'Spin in': 'spin', Typed: 'typed' }
const look = { set: LOOKS[0], font: FONTS[2], behind: 'Nothing', comes: 'pop' }, bill = $('#bill'), pen = document.createElement('canvas').getContext('2d'), dress = $('.dress')
const lum = h => { const n = parseInt(h.slice(1), 16); return (.299 * (n >> 16) + .587 * (n >> 8 & 255) + .114 * (n & 255)) / 255 }
// One unit in the app is a percent of the frame's short side; the word here stands in a frame of about 620.
const U = 6.2
function paint(p, id, box) {
  const names = { accent: '#e4572e', text: lum(look.set.ground) > .5 ? '#1b1a17' : '#ffffff', background: look.set.ground }
  const one = c => names[c] || c, m = p.match(/^(\w+)\((.*)\)$/)
  if (!m) return [one(p), '']
  const ps = m[2].split(',').map(x => x.trim())
  if (m[1] === 'linear') {
    const a = (+ps[0] - 90) * Math.PI / 180, [x, y, w, h] = box, cx = x + w / 2, cy = y + h / 2, r = Math.abs(Math.cos(a)) * w / 2 + Math.abs(Math.sin(a)) * h / 2, st = ps.slice(1)
    return [`url(#${id})`, `<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${cx - Math.cos(a) * r}" y1="${cy - Math.sin(a) * r}" x2="${cx + Math.cos(a) * r}" y2="${cy + Math.sin(a) * r}">${st.map((s, i) => { const [c, at] = s.split(' '); return `<stop offset="${at || i / (st.length - 1) * 100 + '%'}" stop-color="${one(c)}"/>` }).join('')}</linearGradient>`]
  }
  if (m[1] === 'stripes') { const w = ps[1] * U; return [`url(#${id})`, `<pattern id="${id}" width="${w * 2}" height="20" patternUnits="userSpaceOnUse" patternTransform="rotate(${ps[0]})"><rect width="${w * 2}" height="20" fill="${one(ps[2])}"/><rect width="${w}" height="20" fill="${one(ps[3])}"/></pattern>`] }
  const w = ps[0] * U * 1.6; return [`url(#${id})`, `<pattern id="${id}" width="${w}" height="${w}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="${w}" height="${w}" fill="${one(ps[1])}"/><circle cx="${w / 2}" cy="${w / 2}" r="${w * .3}" fill="${one(ps[2])}"/></pattern>`]
}
function drawWord(again) {
  const s = look.set.set, letters = [...($('#lw').value.trim() || 'Video')], px = 200, [, fam, wt] = look.font, bend = +$('#lc').value
  pen.font = `${wt} ${px}px "${fam}"`
  const ends = letters.map((_, i) => pen.measureText(letters.slice(0, i + 1).join('')).width), total = ends.at(-1), at = letters.map((l, i) => ends[i] - pen.measureText(l).width / 2)
  const rad = bend ? total / (Math.abs(bend) * Math.PI / 180) : 0, up = bend < 0 ? -1 : 1
  const spot = at.map(x => { if (!bend) return [x - total / 2, 0, 0]; const a = (x - total / 2) / rad; return [Math.sin(a) * rad, up * (1 - Math.cos(a)) * rad, up * a * 180 / Math.PI] })
  const ys = spot.map(p => p[1]), y0 = Math.min(...ys) - px * .85, y1 = Math.max(...ys) + px * .3, box = [-total / 2, -px * .78, total, px * .95]
  let defs = '', n = 0
  const fillOf = p => { const [f, d] = paint(p, 'p' + n++, box); defs += d; return f }
  const word = (attr, dx = 0, dy = 0, cls = '') => `<g ${cls && `class="${cls}"`}><g transform="translate(${dx.toFixed(1)} ${dy.toFixed(1)})" ${attr}>${letters.map((l, i) => l === ' ' ? '' : `<g transform="translate(${spot[i][0].toFixed(1)} ${spot[i][1].toFixed(1)}) rotate(${spot[i][2].toFixed(1)})"><text class="l" text-anchor="middle" style="--i:${i};--fx:${(i * 97 % 7 - 3) * 60}px;--fy:${(i * 53 % 5 - 2) * 90}px;--fr:${(i * 71 % 9 - 4) * 40}deg">${l.replace(/[<&]/g, c => c === '<' ? '&lt;' : '&amp;')}</text></g>`).join('')}</g></g>`
  const lines = s.outline || [], wide = lines.reduce((a, o) => a + o.wide, 0) * U, edge = (c, w) => `fill="${c}" stroke="${c}" stroke-width="${(w * 2).toFixed(1)}" stroke-linejoin="round"`
  let out = ''
  // A gradient would follow each letter's own turn, so a bent or moving word keeps its place by using the word's box.
  const inside = s.color === 'none' ? 'none' : fillOf(s.color)
  if (s.shadow) { defs += `<filter id="sh" x="-20%" y="-40%" width="140%" height="200%"><feGaussianBlur stdDeviation="${8 * s.shadow}"/></filter>`; out += `<g filter="url(#sh)" opacity="${.35 + s.shadow * .3}">${word(edge('#000', wide), 0, 12 * s.shadow + (s.shadowY || 0) * U)}</g>` }
  if (s.depth) { const a = (s.depthTurn - 90) * Math.PI / 180, len = s.depth * U, c = fillOf(s.depthColor), k = Math.ceil(len / 2.5); for (let i = k; i > 0; i--) out += word(edge(c, wide), Math.cos(a) * len * i / k, Math.sin(a) * len * i / k) }
  if (s.glow) { defs += `<filter id="gw" x="-40%" y="-80%" width="180%" height="260%"><feGaussianBlur stdDeviation="26"/></filter><filter id="gs" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="8"/></filter>`; out += `<g filter="url(#gw)" opacity="${inside === 'none' ? .55 : .9}">${word(edge(s.glowColor, 10))}</g><g filter="url(#gs)">${word(`fill="none" stroke="${s.glowColor}" stroke-width="9"`)}</g>` }
  if (s.glitch) out += word('fill="#25f4ee"', 0, 0, 'gl') + word('fill="#fe2c55"', 0, 0, 'gl b')
  let sum = wide
  for (const o of [...lines].reverse()) { const c = fillOf(o.color); out += inside === 'none' ? word(`fill="none" stroke="${c}" stroke-width="${o.wide * U * 1.6}" stroke-linejoin="round"`) : word(edge(c, sum)); sum -= o.wide * U }
  if (s.streak) { defs += `<filter id="st" x="-30%" width="160%"><feGaussianBlur stdDeviation="${s.streak * 11} 0"/></filter>`; out += `<g filter="url(#st)">${word(`fill="${inside}"`)}</g>` }
  if (inside !== 'none') out += word(`fill="${inside}"`)
  if (s.slant) out = `<g transform="skewX(${-s.slant})">${out}</g>`
  if (s.wobble) { defs += `<filter id="wo"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="1">${calm ? '' : '<animate attributeName="seed" values="1;5;9;3" dur=".9s" calcMode="discrete" repeatCount="indefinite"/>'}</feTurbulence><feDisplacementMap in="SourceGraphic" scale="${s.wobble * 26}"/></filter>`; out = `<g filter="url(#wo)">${out}</g>` }
  const g = look.set.ground, behind = BEHIND[look.behind], mid = (y0 + y1) / 2, back = behind ? `<g transform="translate(0 ${mid.toFixed(1)})" fill="${look.set.id === 'retro' || look.set.id === 'sticker' || look.set.id === 'block' ? '#ffd23f' : `color-mix(in srgb, ${g} 78%, ${lum(g) > .5 ? '#000' : '#fff'})`}">${behind}</g>` : ''
  const w = Math.max(total + 120, 900), h = Math.max(y1 - y0 + 60, behind ? 520 : 300)
  bill.setAttribute('viewBox', `${-w / 2} ${mid - h / 2} ${w} ${h}`)
  bill.innerHTML = `<defs>${defs}</defs>${back}<g font-family="${fam}" font-weight="${wt}" font-size="${px}">${out}</g>`
  dress.style.setProperty('--g', g); dress.style.setProperty('--fg', lum(g) > .5 ? '#1b1a17' : '#ffffff')
  const b = bill.parentNode; if (again && !calm) { b.className = 'bill'; void b.offsetWidth; b.classList.add(look.comes) }
}
function picks(id, all, on, tap) { const box = $(id); box.innerHTML = all.map(a => `<button aria-pressed="${a.name === on}"${a.style ? ` style="${a.style}"` : ''}>${a.dot ? `<i style="--c:${a.dot}"></i>` : ''}${a.name}</button>`).join(''); $$('button', box).forEach((b, i) => b.onclick = () => { idle = false; $$('button', box).forEach(x => x.setAttribute('aria-pressed', x === b)); tap(i) }) }
let idle = true
picks('#lk', LOOKS.map(l => ({ name: l.name, dot: l.ground })), LOOKS[0].name, i => { look.set = LOOKS[i]; drawWord(true) })
picks('#lf', FONTS.map(f => ({ name: f[0], style: `font-family:'${f[1]}'` })), look.font[0], i => { look.font = FONTS[i]; document.fonts.load(`${look.font[2]} 100px "${look.font[1]}"`).then(() => drawWord(true)) })
picks('#ls', Object.keys(BEHIND).map(name => ({ name })), 'Nothing', i => { look.behind = Object.keys(BEHIND)[i]; drawWord(false) })
picks('#la', Object.keys(COMES).map(name => ({ name })), 'Pop', i => { look.comes = Object.values(COMES)[i]; drawWord(true) })
$('#lw').oninput = () => { idle = false; drawWord(false) }; $('#lc').oninput = e => { idle = false; fill(e.target); drawWord(false) }; $('#lc').style.setProperty('--p', '50%')
document.fonts.load('400 100px "Titan One"').then(() => drawWord(false))
// Until somebody touches it, it goes through a few looks by itself.
let onStage = false, turnNo = 0
new IntersectionObserver(es => { if (es[0].isIntersecting && !onStage) drawWord(true); onStage = es[0].isIntersecting }, { threshold: .4 }).observe(bill.parentNode)
if (!calm) setInterval(() => { if (!onStage || !idle) return; const ids = ['comic', 'chrome', 'sticker', 'long-shadow', 'neon-pink', 'retro', 'pop-dots', 'gold', 'glitch', 'neon'], i = LOOKS.findIndex(l => l.id === ids[turnNo++ % ids.length]); if (i < 0) return; look.set = LOOKS[i]; look.comes = Object.values(COMES)[turnNo % 4]; $$('#lk button').forEach((b, k) => b.setAttribute('aria-pressed', k === i)); $$('#la button').forEach((b, k) => b.setAttribute('aria-pressed', k === turnNo % 4)); drawWord(true) }, 2600)
})()
