const TAU = Math.PI * 2
const add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]
const length = v => Math.hypot(...v)
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
const unit = v => v.map(x => x / length(v))

const segment = (a, b, weight = length(add(b, a, -1))) => ({weight, at: r => add(a, add(b, a, -1), r())})
const panel = (corner, u, v, weight) => ({weight, at: r => add(add(corner, u, r()), v, r())})
const frame = (corner, u, v, weight = 1) => {
  const far = add(add(corner, u), v)
  return [[corner, add(corner, u)], [add(corner, u), far], [far, add(corner, v)], [add(corner, v), corner]]
    .map(([a, b]) => segment(a, b, length(add(b, a, -1)) * weight))
}
const ring = (centre, radius, axis = [0, 1, 0], weight = radius * 5) => {
  const u = unit(cross(axis, Math.abs(axis[1]) > .9 ? [1, 0, 0] : [0, 1, 0])), v = cross(unit(axis), u)
  return {weight, at: r => { const t = r() * TAU; return add(add(centre, u, Math.cos(t) * radius), v, Math.sin(t) * radius) }}
}
const tube = (a, b, radius, weight) => {
  const axis = add(b, a, -1)
  return {weight, at: r => add(ring(a, radius, axis).at(r), axis, r())}
}
const disc = (centre, radius, axis, weight) => ({weight, at: r => ring(centre, radius * Math.sqrt(r()), axis).at(r)})
const ball = (centre, radius, weight) => ({weight, at: r => {
  const y = r() * 2 - 1, t = r() * TAU, k = Math.sqrt(1 - y * y)
  return add(centre, [k * Math.cos(t), y, k * Math.sin(t)], radius)
}})
const box = ([x, y, z], [w, h, d], weight) => [
  ...frame([x, y, z], [w, 0, 0], [0, h, 0], weight), ...frame([x, y, z + d], [w, 0, 0], [0, h, 0], weight),
  ...[[x, y], [x + w, y], [x, y + h], [x + w, y + h]].map(([a, b]) => segment([a, b, z], [a, b, z + d], d * weight)),
  panel([x, y, z + d], [w, 0, 0], [0, h, 0], w * h * weight * .5)
]

const universe = () => [
  {weight: 7, at: r => {
    const far = Math.pow(r(), .6) * 17, arm = Math.floor(r() * 3) * TAU / 3
    const t = arm + far * .34 + (r() + r() - 1) * (.9 - far * .025), lift = (r() + r() - 1) * (2.4 / (1 + far * .4))
    return [Math.cos(t) * far, lift + Math.sin(t) * far * .42, Math.sin(t) * far * .8]
  }},
  ball([0, 0, 0], 1.1, .8),
  {weight: 3, at: r => [(r() - .5) * 46, (r() - .5) * 26, (r() - .5) * 26]}
]

const instruction = () => {
  const widths = [3, 2.7, 2.95, 1.6, 0, 3, 2.8, 2.9, 2.2, 0, 3, 2.6, 1.9]
  return [
    ...frame([-2.1, -2.8, 0], [4.2, 0, 0], [0, 5.6, 0], 2.4),
    ...frame([-1.7, -3.1, -.6], [4.2, 0, 0], [0, 5.6, 0], .8),
    panel([-2.1, -2.8, 0], [4.2, 0, 0], [0, 5.6, 0], 7),
    segment([-1.5, 2.2, .05], [.4, 2.2, .05], 9), segment([-1.5, 2.1, .05], [.4, 2.1, .05], 9),
    ...widths.filter(Boolean).map((w, i) => segment([-1.5, 1.6 - (i + (i > 3) + (i > 7)) * .27, .05], [-1.5 + w, 1.6 - (i + (i > 3) + (i > 7)) * .27, .05], w * 1.7)),
    {weight: 5, at: r => { const t = r(); return [-1.5 + t * 1.5, -2.25 + Math.sin(t * 19) * .17 * (1 - t * .6), .05] }}
  ]
}

const route = () => {
  const start = [-3.4, 0, 0], choose = [-1.5, 0, 0], end = [3.4, 0, 0]
  const middle = [2.4, 1.2, 0, -1.2, -2.4].map((y, i) => [.9, y, [.5, -.6, .3, -.5, .6][i]])
  const bend = (a, b, weight) => ({weight, at: r => {
    const t = r(), s = t * t * (3 - 2 * t)
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * s, a[2] + (b[2] - a[2]) * s]
  }})
  return [
    ball(start, .36, 6), ball(choose, .52, 9), ball(end, .62, 12), ring(end, .95, [0, .3, 1], 7), ring(choose, .8, [.2, .2, 1], 5),
    bend(start, choose, 4),
    ...middle.flatMap((m, i) => [ball(m, .27, 4), ring(m, .42, [0, 0, 1], 2), bend(choose, m, i === 1 ? 10 : 3.5), bend(m, end, i === 1 ? 10 : 3.5)])
  ]
}

const book = () => {
  const lift = x => .95 * Math.sin(Math.min(1, Math.abs(x) / 3.4) * Math.PI) * .75 + .25
  const tilt = (x, z, y = lift(x)) => [x, y * .9 + z * -.62 - .3, z * .78 + y * .5]
  const across = (z, from, to, weight, drop = 0) => ({weight, at: r => { const x = from + (to - from) * r(); return tilt(x, z, lift(x) - drop) }})
  const down = (x, weight, drop = 0) => ({weight, at: r => tilt(x, r() * 4.4 - 2.2, lift(x) - drop)})
  const lines = Array.from({length: 11}, (_, i) => -1.75 + i * .35)
  return [-1, 1].flatMap(side => [
    ...[0, .12, .24].flatMap(drop => [across(-2.2, 0, side * 3.4, 4, drop), across(2.2, 0, side * 3.4, 6, drop), down(side * 3.4, 5, drop)]),
    ...lines.map((z, i) => across(z, side * .45, side * (i % 4 === 3 ? 2 : 3), 4.4)),
    {weight: 9, at: r => tilt(side * r() * 3.4, r() * 4.4 - 2.2)}
  ]).concat(down(0, 7))
}

const scales = () => {
  const pan = (x, y) => [
    ring([x, y, 0], 1.15, [0, 1, 0], 8),
    {weight: 9, at: r => { const t = r() * TAU, k = Math.sqrt(r()); return [x + Math.cos(t) * k * 1.15, y - (1 - k * k) * .5, Math.sin(t) * k * 1.15] }},
    ...[0, 1, 2].map(i => segment([x, 2.05 + (y + .55) * .45, 0], [x + Math.cos(i * TAU / 3 + .5) * 1.15, y, Math.sin(i * TAU / 3 + .5) * 1.15], 2.6))
  ]
  return [
    tube([0, -2.7, 0], [0, 2.3, 0], .1, 11), ball([0, 2.6, 0], .24, 4), ball([0, -.4, 0], .22, 2), ball([0, 1.95, 0], .22, 3),
    tube([-2.4, 1.75, 0], [0, 2.05, 0], .06, 7), tube([0, 2.05, 0], [2.4, 2.35, 0], .06, 7),
    ...[[1.5, -3], [1.2, -2.85], [.7, -2.7]].flatMap(([radius, y]) => [ring([0, y, 0], radius, [0, 1, 0], radius * 4), disc([0, y, 0], radius, [0, 1, 0], radius * 2)]),
    ...pan(-2.4, -1.2), ...pan(2.4, -.1)
  ]
}

const gavel = () => {
  const axis = unit([.55, -.83, .1]), handle = unit([.83, .55, .05]), centre = [-1, .75, 0]
  const along = k => add(centre, axis, k)
  return [
    tube(along(-1.15), along(1.15), .72, 20), ...[-1.15, 1.15].map(k => disc(along(k), .86, axis, 7)),
    ...[-1.4, -1.15, -.8, .8, 1.15, 1.4].map(k => ring(along(k), .86, axis, 6)),
    tube(along(-1.4), along(-1.15), .86, 5), tube(along(1.15), along(1.4), .86, 5),
    tube(add(centre, handle, .7), add(centre, handle, 4.6), .15, 13), tube(add(centre, handle, 4.2), add(centre, handle, 5), .23, 5),
    ...[[-1.75, 1.5], [-2.05, 1.5], [-2.05, 1.85], [-2.4, 1.85]].map(([y, radius]) => ring([.1, y, 0], radius, [0, 1, 0], radius * 4)),
    disc([.1, -1.75, 0], 1.5, [0, 1, 0], 7), tube([.1, -2.05, 0], [.1, -1.75, 0], 1.5, 5), tube([.1, -2.4, 0], [.1, -2.05, 0], 1.85, 6)
  ]
}

const courthouse = () => [
  ...[[7.2, -2.7], [6.7, -2.45], [6.2, -2.2]].flatMap(([w, y]) => box([-w / 2, y, -w / 5], [w, .25, w / 2.5], 1.1)),
  ...[-2.6, -1.56, -.52, .52, 1.56, 2.6].flatMap(x => [
    tube([x, -1.8, .8], [x, 1, .8], .22, 8), ring([x, -1.85, .8], .32, [0, 1, 0], 1.6), ring([x, 1.05, .8], .32, [0, 1, 0], 1.6),
    segment([x, -1.8, -1], [x, 1, -1], 1.3)
  ]),
  ...box([-3, 1.15, -1.2], [6, .4, 2.3], 1.4),
  ...[1.1, -1.2].flatMap((z, i) => [segment([-3.2, 1.6, z], [0, 2.95, z], 6 - i * 4), segment([3.2, 1.6, z], [0, 2.95, z], 6 - i * 4), segment([-3.2, 1.6, z], [3.2, 1.6, z], 6 - i * 4)]),
  segment([0, 2.95, 1.1], [0, 2.95, -1.2], 2), ring([0, 2.05, 1.12], .34, [0, 0, 1], 3), ...frame([-.42, -1.9, -1], [.84, 0, 0], [0, 1.9, 0], 1)
]

const missing = () => {
  const four = x => [
    tube([x + .5, -1.9, 0], [x + .5, 1.9, 0], .2, 14), tube([x + .5, 1.9, 0], [x - 1.1, -.7, 0], .2, 11), tube([x - 1.1, -.7, 0], [x + 1.05, -.7, 0], .2, 8)
  ]
  const zero = {weight: 34, at: r => {
    const t = r() * TAU, u = r() * TAU, k = 1 + Math.cos(u) * .16
    return [Math.cos(t) * 1.15 * k, Math.sin(t) * 1.9 * (1 + Math.cos(u) * .1), Math.sin(u) * .2]
  }}
  return [...four(-2.7), zero, ...four(2.7)]
}

const seeded = seed => () => {
  seed = seed + 0x6D2B79F5 | 0
  let t = Math.imul(seed ^ seed >>> 15, 1 | seed)
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t
  return ((t ^ t >>> 14) >>> 0) / 4294967296
}
const scatter = (parts, count, seed) => {
  const r = seeded(seed), total = parts.reduce((sum, p) => sum + p.weight, 0), out = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    let pick = r() * total, k = 0
    while (k < parts.length - 1 && (pick -= parts[k].weight) > 0) k++
    out.set(parts[k].at(r).map(x => x + (r() + r() - 1) * .022), i * 3)
  }
  return out
}

export const FIGURES = {
  universe: {parts: universe, near: 25, scale: 2.3, side: 0, spin: 0},
  instruction: {parts: instruction, near: 11, scale: 1, side: 1, spin: -.32},
  route: {parts: route, near: 13, scale: 1.15, side: 1, spin: .16},
  book: {parts: book, near: 13, scale: 1.15, side: 1, spin: .22},
  scales: {parts: scales, near: 11.8, scale: 1, side: 1, spin: -.3},
  gavel: {parts: gavel, near: 12, scale: 1, side: 1, spin: .28},
  courthouse: {parts: courthouse, near: 12.5, scale: 1.1, side: 1, spin: -.42},
  missing: {parts: missing, near: 13, scale: 1.1, side: 1, spin: -.2}
}
export const buildFigure = (name, count) => scatter(FIGURES[name].parts(), count, Object.keys(FIGURES).indexOf(name) + 1)
