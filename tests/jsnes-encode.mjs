import assert from 'node:assert/strict'
import { encodeSnapshot, decodeSnapshot } from '../src/adapters/jsnes-cpu.mjs'

const state = { version: 2, label: '遊戲', cpu: {
  REG_ACC: 0, REG_X: 1, REG_Y: 2, REG_SP: 255, REG_PC: 42, mem: Array(65536).fill(0)
} }
const engine = { toJSON: () => state }
const bytes = encodeSnapshot(engine)
assert.ok(bytes instanceof Uint8Array)
assert.deepEqual(bytes, new TextEncoder().encode(JSON.stringify(state)))
state.cpu.mem[0] = 1
const copy = decodeSnapshot(bytes, () => ({ fromJSON(value) { this.state = value } }))
assert.equal(copy.state.cpu.mem[0], 0)
state.circular = state
assert.equal(encodeSnapshot(engine), null)
delete state.circular
state.cpu.REG_PC = -1
assert.equal(encodeSnapshot(engine), null)
assert.equal(encodeSnapshot({ toJSON() { throw Error('capture failed') } }), null)
console.log('JSNES snapshot encoding passed')
