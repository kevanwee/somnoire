import * as THREE from 'https://cdn.jsdelivr.net/npm/three@0.186.0/build/three.module.min.js'
import {FIGURES, buildFigure} from './shapes.js'

const canvas = document.getElementById('universe')
const scenes = [...document.querySelectorAll('[data-scene]')]
const alone = scenes.length === 1
const names = [...(alone ? ['universe'] : []), ...scenes.map(s => s.dataset.scene)]
const still = matchMedia('(prefers-reduced-motion: reduce)')
const small = innerWidth < 800
const COUNT = small ? 9000 : 22000

const renderer = new THREE.WebGLRenderer({canvas, alpha: true, antialias: false, powerPreference: 'high-performance'})
const world = new THREE.Scene(), figure = new THREE.Group()
const camera = new THREE.PerspectiveCamera(42, 1, .1, 120)
world.add(figure)

const vertexShader = `
attribute vec3 next; attribute vec4 seed;
uniform float mixing, time, size, glow, wander;
varying float light;
void main() {
  float own = clamp(mixing * 1.5 - seed.x * .5, 0., 1.);
  own = own * own * (3. - 2. * own);
  vec3 p = mix(position, next, own);
  float loose = sin(own * 3.14159);
  float turn = loose * (seed.y - .3) * 1.6, c = cos(turn), s = sin(turn);
  p.xz = mat2(c, -s, s, c) * p.xz;
  p += (seed.yzw - .5) * loose * 5.;
  p += sin(time * (.4 + seed.y) + seed.zwx * 40.) * wander;
  vec4 view = modelViewMatrix * vec4(p, 1.);
  gl_Position = projectionMatrix * view;
  gl_PointSize = size * (.55 + seed.w * seed.w * 1.5) / max(-view.z, .4);
  light = glow * (.4 + .6 * seed.w) * (.82 + .18 * sin(time * 1.6 + seed.x * 60.)) * smoothstep(.4, 3., -view.z);
}`
const fragmentShader = `
varying float light;
void main() {
  float d = length(gl_PointCoord - .5) * 2.;
  if (d > 1.) discard;
  gl_FragColor = vec4(.74, .68, .575, light * (1. - smoothstep(.25, 1., d)));
}`
const dots = (positions, next, glow, wander) => {
  const geometry = new THREE.BufferGeometry(), count = positions.length / 3
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  geometry.setAttribute('next', new THREE.BufferAttribute(next, 3))
  geometry.setAttribute('seed', new THREE.BufferAttribute(Float32Array.from({length: count * 4}, Math.random), 4))
  const material = new THREE.ShaderMaterial({
    vertexShader, fragmentShader, transparent: true, depthWrite: false,
    uniforms: {mixing: {value: 0}, time: {value: 0}, size: {value: 1}, glow: {value: glow}, wander: {value: wander}}
  })
  const points = new THREE.Points(geometry, material)
  points.frustumCulled = false
  return points
}

const shapes = names.map(name => buildFigure(name, COUNT))
const body = dots(shapes[0].slice(), shapes[1].slice(), .9, .018)
figure.add(body)
const field = Float32Array.from({length: 1500 * 3}, (_, i) => (Math.random() - .5) * [70, 44, 60][i % 3])
const stars = dots(field, field, .32, .05)
world.add(stars)

let stage = 0, position = 0, wide = true, dot = 1
const pointer = {x: 0, y: 0}
const stretch = (a, b, t) => a + (b - a) * t
const ease = t => t * t * (3 - 2 * t)
const [near, scale, side, spin] = ['near', 'scale', 'side', 'spin'].map(key => names.map(name => FIGURES[name][key]))

const target = () => {
  if (alone) return 1
  const middle = scrollY + innerHeight / 2
  const centres = scenes.map(s => { const box = s.getBoundingClientRect(); return box.top + scrollY + Math.min(box.height, innerHeight) / 2 })
  if (middle <= centres[0]) return 0
  const i = centres.findLastIndex(c => c <= middle)
  if (i >= scenes.length - 1) return scenes.length - 1
  return i + Math.min(1, Math.max(0, ((middle - centres[i]) / (centres[i + 1] - centres[i]) - .3) / .65))
}
const load = to => {
  stage = to
  for (const [name, shape] of [['position', shapes[to]], ['next', shapes[to + 1]]]) {
    body.geometry.attributes[name].array.set(shape)
    body.geometry.attributes[name].needsUpdate = true
  }
}
const size = () => {
  wide = innerWidth > 900
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.75))
  renderer.setSize(innerWidth, innerHeight, false)
  camera.aspect = innerWidth / innerHeight
  camera.updateProjectionMatrix()
  dot = innerHeight * renderer.getPixelRatio() * (small ? .056 : .036)
  stars.material.uniforms.size.value = dot * 1.7
}
const draw = now => {
  const time = still.matches ? 0 : now / 1000, goal = still.matches ? Math.round(target()) : target()
  position = still.matches || Math.abs(goal - position) > 1.5 ? goal : stretch(position, goal, alone ? .025 : .09)
  const from = Math.min(Math.floor(position), shapes.length - 2), t = position - from
  if (from !== stage) load(from)
  const between = list => stretch(list[from], list[from + 1], ease(t)), plunge = !alone && from && from < shapes.length - 2 ? Math.sin(t * Math.PI) * 4.5 : 0
  for (const points of [body, stars]) points.material.uniforms.time.value = time
  body.material.uniforms.mixing.value = t
  body.material.uniforms.size.value = dot * between(scale)
  body.material.uniforms.glow.value = wide ? stretch(.6, .95, between(side)) : stretch(.42, .7, between(side))
  camera.position.set(pointer.x * .5, -pointer.y * .35, between(near) * (wide ? 1 : stretch(1, 2.1, between(side))) - plunge)
  camera.lookAt(0, 0, 0)
  figure.position.set(wide ? stretch(8, Math.min(3.1, camera.aspect * 1.75), between(side)) : 0, wide ? 0 : stretch(-4.5, 5, between(side)), 0)
  figure.rotation.set(Math.sin(time * .23) * .05, between(spin) + Math.sin(time * .3) * .16 + (1 - between(side)) * time * .012, 0)
  stars.position.z = position * 5
  renderer.render(world, camera)
  requestAnimationFrame(draw)
}
addEventListener('resize', size)
addEventListener('pointermove', e => { if (!still.matches) { pointer.x = e.clientX / innerWidth - .5; pointer.y = e.clientY / innerHeight - .5 } })
size()
position = alone && !still.matches ? 0 : target()
load(Math.min(Math.floor(position), shapes.length - 2))
requestAnimationFrame(draw)
