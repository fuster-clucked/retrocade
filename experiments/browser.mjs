// Isolated capability trial. Run with controller.py bytes on stdin.
import {spawn} from 'node:child_process'
import {readFileSync,writeFileSync} from 'node:fs'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {pathToFileURL} from 'node:url'

function readPixels(ctx,x) {
  const screen = new Uint32Array(ctx.getImageData(0,0,256,240).data.buffer)
  return screen.findIndex((pixel,i) => {
    const distance = Math.abs(i%256-x-3.5) + Math.abs(Math.floor(i/256)-115.5)
    return pixel !== (distance <= 4 ? 0xffffffff : 0xff000000)
  })
}

function verified(path, digest) {
  const bytes = readFileSync(path)
  assert.equal(createHash('sha256').update(bytes).digest('hex'), digest)
  return bytes
}
const source = verified('/tmp/jsnes.cjs','00e288a3f888a2f6ac5fb97c111b3abf661ffa6069cde589a1d69e99b9f5f2f5')
verified('/tmp/chromium','3b8ba7e7ed7d10820b3c721047ed31c285b7d62f239bd074665bf501903464e6')
const rom = readFileSync(0).toString('base64')
const bytes = process.argv[2] && readFileSync(process.argv[2]).toString('base64')
const bindings = `
      const wasm = Uint8Array.from(atob('${bytes}'), c => c.charCodeAt(0))
      const imports = {engine: {frame: () => nes.frame()}}
      const instance = new WebAssembly.Instance(new WebAssembly.Module(wasm), imports)
      const {map_key, running, set_running, toggle_running, scheduled_tick} = instance.exports
`
const display = `
    const canvas = document.body.appendChild(document.createElement('canvas'))
    canvas.width = 256
    canvas.height = 240
    document.body.appendChild(document.createElement("p")).textContent = "Z = NES A"
    const ctx = canvas.getContext('2d')
    const image = ctx.createImageData(256,240)
    const rgba = new Uint32Array(image.data.buffer)
    let updates = 0
    let pairs = 0
    const nes = new jsnes.NES({sampleRate:48000, onAudioSample(left,right) {
      if (!Number.isFinite(left) || !Number.isFinite(right)) throw Error("invalid stereo sample")
      pairs++
    }, onFrame(pixels) {
      for (let i=0;i<rgba.length;i++) rgba[i] = pixels[i] | 0xff000000
      ctx.putImageData(image,0,0)
      updates++
    }})
    const cartridge = atob('${rom}')
    nes.loadROM(cartridge)
`
const keyboard = `
    const heldA = new Set()
    function updateA() {
      nes[heldA.size ? "buttonDown" : "buttonUp"](1,jsnes.Controller.BUTTON_A)
    }
    function setA(source, pressed) {
      if (pressed) heldA.add(source)
      else heldA.delete(source)
      updateA()
    }
    const mapInput = typeof map_key === "function"
      ? map_key
      : (code, pressed) => code === 90 ? Number(pressed) : -1
    for (const event of ["keydown","keyup"]) {
      window.addEventListener(event, key => {
        if (!/^Key[A-Z]$/.test(key.code)) return
        const state = mapInput(key.code.charCodeAt(3), event === "keydown")
        if (state !== -1) setA("keyboard", state)
      })
    }
    window.addEventListener("blur", () => {
      heldA.clear()
      updateA()
    })
    const canAdvance = typeof running === "function" ? running : () => true
`
const play = `
      const control = document.body.appendChild(document.createElement("button"))
      control.textContent = "Pause"
      control.onclick = () => {
        control.textContent = toggle_running() ? "Pause" : "Resume"
      }
      const action = document.body.appendChild(document.createElement("button"))
      action.textContent = "NES A"
      action.style.cssText = "touch-action:none;user-select:none;padding:1rem;margin-left:1rem"
      action.onpointerdown = event => {
        action.setPointerCapture(event.pointerId)
        setA(event.pointerId, true)
      }
      action.onlostpointercapture = event => setA(event.pointerId, false)
      function pollGamepads() {
        const pressed = navigator.getGamepads?.().some(pad =>
          pad?.connected && pad.mapping === "standard" && pad.buttons[0]?.pressed
        ) ?? false
        if (pressed !== heldA.has("gamepad")) setA("gamepad", pressed)
      }
      function animate(timestamp) {
        pollGamepads()
        scheduled_tick(timestamp)
        requestAnimationFrame(animate)
      }
      requestAnimationFrame(animate)
`

if (bytes) {
  const page = `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>NES controller trial</title>
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; form-action 'none'; script-src data: 'unsafe-inline' 'wasm-unsafe-eval'; style-src 'unsafe-inline'">
<body><script src="data:text/javascript;base64,${source.toString('base64')}"></script>
<script>${bindings}${display}${keyboard}set_running(true)
${play}</script>`
  writeFileSync(process.argv[2]+'.html',page,{flag:'wx'})
}
const browser = spawn('/tmp/chromium', ['--remote-debugging-pipe','--disable-gpu','--disable-software-rasterizer'], {
  stdio:['ignore','ignore','inherit','pipe','pipe']
})
const watchdog = setTimeout(() => browser.kill('SIGKILL'), 15000)
const replies = browser.stdio[4].setEncoding('utf8')[Symbol.asyncIterator]()
let buffer = '', id = 0
async function call(method, params = {}, sessionId) {
  browser.stdio[3].write(JSON.stringify({method,params,sessionId,id:++id})+'\0')
  while (true) {
    while (!buffer.includes('\0')) {
      const chunk = await replies.next()
      assert(!chunk.done, 'Chromium disconnected during '+method)
      buffer += chunk.value
    }
    const end = buffer.indexOf('\0')
    const reply = JSON.parse(buffer.slice(0,end))
    buffer = buffer.slice(end+1)
    if (reply.id !== id) continue
    assert(!reply.error, JSON.stringify(reply.error))
    return reply.result
  }
}
try {
  console.log((await call('Browser.getVersion')).product)
  const {targetId} = await call('Target.createTarget',{url:'about:blank'})
  let {sessionId} = await call('Target.attachToTarget',{targetId,flatten:true})
  async function evaluate(expression) {
    const response = await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true},sessionId)
    assert(!response.exceptionDetails, response.result.description)
    return response.result.value
  }
  await evaluate(source.toString())
  if (process.argv[2]) {
    await evaluate(`
    let portCalls = 0
    const Instance = WebAssembly.Instance
    WebAssembly.Instance = class extends Instance {
      constructor(module, imports) {
        if (imports?.engine?.frame) {
          const frame = imports.engine.frame
          imports.engine.frame = () => { portCalls++; frame() }
        }
        super(module,imports)
      }
    }
    ${bindings}
    WebAssembly.Instance = Instance
    void 0
    `)
  }
  await evaluate(`
    ${display}
    function compareReplay() {
      const button = jsnes.Controller.BUTTON_A
      nes.buttonDown(1,button)
      for (let i=0;i<8;i++) nes.frame()
      const snapshot = JSON.stringify(nes.toJSON())
      let output
      const restored = new jsnes.NES({sampleRate:48000, onFrame(pixels) { output = pixels }})
      restored.loadROM(cartridge)
      restored.fromJSON(JSON.parse(snapshot))
      restored.buttonDown(1,button)
      let matched = 0, held = false
      for (let i=0;i<16;i++) {
        if (i === 8) {
          nes.buttonUp(1,button)
          restored.buttonUp(1,button)
        }
        const before = updates
        output = null
        nes.frame()
        restored.frame()
        if (updates !== before+1 || output?.length !== rgba.length) throw Error("missing frame")
        for (let j=0;j<rgba.length;j++) {
          if ((output[j] | 0xff000000) >>> 0 !== rgba[j]) throw Error("replay frame "+i+" pixel "+j)
        }
        matched++
        if (i === 7) held = rgba[115*256+163] === 0xffffffff
      }
      return {matched, held, released:rgba[115*256+67] === 0xffffffff}
    }
    ${keyboard}
    function measureFrames(count) {
      const before = updates
      const start = performance.now()
      const samples = []
      for (let i=0;i<count;i++) {
        if (!canAdvance()) break
        pairs = 0
        nes.frame()
        samples.push(pairs)
      }
      return {samples, updates: updates-before, elapsedMs: performance.now()-start}
    }
    function mismatch(x) {
      for (let i=0;i<8;i++) nes.frame()
      return readMismatch(x)
    }
    function readMismatch(x) { return (${readPixels})(ctx,x) }
    void 0
  `)
  for (const [type,x] of [['rest',64],['keyDown',160],['keyUp',64]]) {
    if (type !== 'rest') await call('Input.dispatchKeyEvent',{type,key:'z',code:'KeyZ'},sessionId)
    assert.equal(await evaluate(`mismatch(${x})`),-1,type+' first mismatched pixel')
    console.log(type,x,'all pixels match')
  }
  if (process.argv[2]) {
    assert.equal(await evaluate("mapInput === map_key"), true, "keyboard must use Rust export")
    assert.deepEqual(await evaluate("[map_key(90,1),map_key(90,0),map_key(88,1),map_key(88,0)]"), [1,0,-1,-1])
  }
  if (process.argv[2]) {
    assert.equal(await evaluate("canAdvance === running"), true)
    const before = await evaluate("updates")
    assert.deepEqual(await evaluate(`[
      measureFrames(1).updates,
      (set_running(true), measureFrames(1).updates),
      (set_running(false), measureFrames(2).updates),
      (set_running(true), measureFrames(1).updates)
    ]`), [0,1,0,1])
    assert.equal(await evaluate("updates"), before + 2)
    assert.deepEqual(await evaluate("[toggle_running(), running(), toggle_running(), running()]"), [0,0,1,1])
    console.log("Rust frame gate passed")
    await evaluate(`
      let nextFrame
      let clock = 0
      {
        const requestAnimationFrame = fn => { nextFrame = fn }
        ${play}
      }
      function simulate(count, hz) {
        const start = portCalls
        for (let i=0;i<count;i++) {
          nextFrame(clock)
          clock += 1000/hz
        }
        return portCalls-start
      }
    `)
    assert.equal(await evaluate("simulate(120,120)"),60,"high refresh")
    assert.deepEqual(await evaluate(`[
      (set_running(false), simulate(120,120)),
      (set_running(true), simulate(1,120)), simulate(1,120)
    ]`),[0,1,0],"resume without backlog")
    console.log("120 Hz pacing and resume passed")
    await evaluate(`
      requestAnimationFrame(function drive() {
        simulate(1,60)
        requestAnimationFrame(drive)
      })
    `)
    const stages = [
      ["rest",64], ["keyDown",160], ["keyUp",64], ["stop",64],
      ["restart",64], ["pauseClick",64], ["resumeClick",64]
    ]
    for (const [type,x] of stages) {
      if (type === "stop") await evaluate("set_running(false)")
      if (type === "restart") await evaluate("set_running(true); set_running(true)")
      if (type.endsWith("Click")) {
        const point = await evaluate(`(() => {
          const button = document.querySelector("button")
          if (!button?.checkVisibility() || button.disabled) return null
          const box = button.getBoundingClientRect()
          return {x:box.x + box.width/2, y:box.y + box.height/2}
        })()`)
        assert(point, "visible session control")
        for (const event of ["mousePressed","mouseReleased"]) {
          await call("Input.dispatchMouseEvent",{type:event,...point,button:"left",clickCount:1},sessionId)
        }
      }
      if (type.startsWith("key")) {
        await call("Input.dispatchKeyEvent",{type,key:"z",code:"KeyZ"},sessionId)
      }
      const [counts,pixel,dispatches] = await evaluate(`new Promise(resolve => {
        const initial = portCalls
        let previous = updates
        const deltas = []
        requestAnimationFrame(function observe() {
          deltas.push(updates - previous)
          previous = updates
          if (deltas.length === 8) resolve([deltas,readMismatch(${x}),portCalls-initial])
          else requestAnimationFrame(observe)
        })
      })`)
      assert.deepEqual(counts, Array(8).fill(type === "stop" || type === "pauseClick" ? 0 : 1), "animation update count")
      assert.equal(dispatches, counts.reduce((a,b) => a+b), "frame port bypassed")
      assert.equal(pixel, -1, type+" animation pixels")
      assert(await evaluate(`(() => {
        const hint = document.querySelector("p")
        if (!hint?.checkVisibility({opacityProperty:true,visibilityProperty:true})) return false
        const box = hint.getBoundingClientRect()
        return hint.innerText === "Z = NES A" && box.top >= canvas.getBoundingClientRect().bottom
          && box.bottom <= innerHeight && box.left >= 0 && box.right <= innerWidth
      })()`), type+" visible keyboard mapping")
      if (["restart","pauseClick","resumeClick"].includes(type)) {
        assert.equal(await evaluate('document.querySelector("button")?.innerText'),
          type === "pauseClick" ? "Resume" : "Pause", "visible session control")
      }
      console.log("animation",type,counts.join(""))
    }
  }
  await call("Input.dispatchKeyEvent",{type:"keyDown",key:"z",code:"KeyZ"},sessionId)
  assert.equal(await evaluate("mismatch(160)"),-1,"pre-blur held pixels")
  await evaluate('window.dispatchEvent(new FocusEvent("blur"))')
  assert.equal(await evaluate("mismatch(64)"),-1,"blur first mismatched pixel")
  console.log("blur released A")
  const batch = await evaluate("measureFrames(300)")
  assert(batch, "missing timed frame batch")
  assert.equal(batch.updates, 300)
  assert(batch.elapsedMs > 0)
  const fps = batch.updates * 1000 / batch.elapsedMs
  console.log({updates:batch.updates, elapsedMs:batch.elapsedMs, fps})
  assert(fps >= 60, "below real-time throughput")
  assert(Array.isArray(batch.samples), "missing stereo counts")
  assert.equal(batch.samples.length, 300)
  console.log("stereo pairs per frame", Math.min(...batch.samples), Math.max(...batch.samples))
  assert(batch.samples.every(n => n >= 792 && n <= 808))
  const replay = await evaluate("typeof compareReplay === 'function' ? compareReplay() : null")
  assert(replay, "missing replay")
  assert.deepEqual(replay, {matched:16, held:true, released:true})
  console.log("fresh engine replay", replay)
  if (process.argv[2]) {
    const page = process.argv[2]+'.html'
    const tab = await call('Target.createTarget',{url:'about:blank'})
    ;({sessionId} = await call('Target.attachToTarget',{targetId:tab.targetId,flatten:true}))
    await call('Page.navigate',{url:pathToFileURL(page).href},sessionId)
    for (let i=0;i<100;i++) {
      await new Promise(resolve => setTimeout(resolve,20))
      if (await evaluate('!!document.querySelector("canvas")')) break
    }
    assert(await evaluate('!!document.querySelector("canvas")'), 'standalone canvas missing')
    const probe = 'http://127.0.0.1:1/probe'
    for (const [directive, request] of [
      ['connect-src', 'fetch(url).catch(() => {})'],
      ['img-src', 'new Image().src = url'],
      ['form-action', `
        const form = document.body.appendChild(document.createElement('form'))
        form.method = 'post'
        form.action = url
        form.target = '_blank'
        form.submit()
      `]
    ]) {
      const blocked = await evaluate(`new Promise(resolve => {
        const url = ${JSON.stringify(probe)}
        document.addEventListener('securitypolicyviolation', event => {
          resolve([event.effectiveDirective, event.disposition, event.blockedURI])
        }, {once:true})
        ${request}
        setTimeout(() => resolve(null), 1000)
      })`)
      assert.deepEqual(blocked, [directive, 'enforce', probe], 'standalone ' + directive)
      console.log('standalone policy', blocked)
    }
    await call('Emulation.setTouchEmulationEnabled',{enabled:true},sessionId)
    for (const [type,x] of [
      ['rest',64], ['keyDown',160], ['keyUp',64],
      ['padUnknown',64], ['padDown',160], ['padUp',64],
      ['padDown',160], ['padDisconnect',64],
      ['padDown',160], ['keyDown',160], ['padDisconnect',160], ['keyUp',64],
      ['touchStart',160], ['touchEnd',64], ['touchStart',160], ['touchCancel',64],
      ['keyDown',160], ['touchStart',160], ['keyUp',160], ['touchEnd',64],
      ['touchStart',160], ['keyDown',160], ['touchEnd',160], ['keyUp',64]
    ]) {
      if (type.startsWith('pad')) {
        // Simulate a sparse browser gamepad list, without physical hardware.
        const pad = type === 'padDisconnect' ? null : {
          connected:true, mapping:type === 'padUnknown' ? '' : 'standard',
          buttons:[{pressed:type !== 'padUp'}]
        }
        await evaluate(`navigator.getGamepads = () => [null, ${JSON.stringify(pad)}]; true`)
      } else if (type.startsWith('key')) {
        await call('Input.dispatchKeyEvent',{type,key:'z',code:'KeyZ'},sessionId)
      } else if (type.startsWith('touch')) {
        const point = await evaluate(`(() => {
          const button = [...document.querySelectorAll('button')].find(b => b.innerText === 'NES A')
          if (!button?.checkVisibility() || button.disabled) return null
          const {x,y,width,height} = button.getBoundingClientRect()
          return {x:x+width/2,y:y+height/2}
        })()`)
        assert(point,'missing touch control')
        await call('Input.dispatchTouchEvent',{type,touchPoints:type === 'touchStart' ? [point] : []},sessionId)
      }
      const mismatch = await evaluate(`new Promise(resolve => {
        let ticks = 0
        requestAnimationFrame(function observe() {
          if (++ticks < 8) return requestAnimationFrame(observe)
          const ctx = document.querySelector('canvas').getContext('2d')
          resolve((${readPixels})(ctx,${x}))
        })
      })`)
      assert.equal(mismatch,-1,'standalone '+type)
      console.log('standalone',type,'all pixels match')
    }
  }
} finally {
  clearTimeout(watchdog)
  browser.kill()
}
