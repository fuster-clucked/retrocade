import assert from 'node:assert/strict'
import { decodeSnapshot } from '../src/adapters/jsnes-cpu.mjs'

const encode = value => new TextEncoder().encode(JSON.stringify(value))
const state = { version: 2, cpu: {
  REG_ACC: 0, REG_X: 1, REG_Y: 2, REG_SP: 255, REG_PC: 1, mem: Array(65536).fill(0)
} }
const bytes = encode(state)
const malformed = encode({ label: 'x', ...state })
malformed[malformed.indexOf(120)] = 255
let creations = 0
function create() {
  creations++
  return { fromJSON(value) { this.value = value } }
}
for (const bad of [bytes.slice(0, -1), malformed, encode({ cpu: {} })]) {
  assert.equal(decodeSnapshot(bad, create), null)
}
for (const version of [undefined, null, 1, 3, "2"]) {
  assert.ok(decodeSnapshot(encode({ ...state, version }), create) === null, String(version))
}
assert.equal(creations, 0)
const first = decodeSnapshot(bytes, create)
assert.deepEqual(first.value, state)
assert.notEqual(decodeSnapshot(bytes, create), first)
assert.equal(creations, 2)
assert.equal(decodeSnapshot(bytes, () => ({
  fromJSON() { throw new Error('invalid PPU') }
})), null)
console.log('JSNES candidate decoding passed')
