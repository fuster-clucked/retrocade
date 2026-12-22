import assert from 'node:assert/strict'
import { readCpuChecked } from '../src/adapters/jsnes-cpu.mjs'

const mem = Array(65536).fill(255)
const registers = { REG_ACC: 0, REG_X: 0, REG_Y: 0, REG_SP: 0 }
const calls = []
const read = state => calls.push(state)
for (const cpu of [
  null, { mem }, ...[-1, 65536, 1.5, '0'].map(REG_PC => ({ REG_PC, mem })),
  ...[null, [], mem.slice(1), [...mem, 0], ...[-1, 256, 1.5, '0'].map(value =>
    [...mem.slice(1), value])].map(mem => ({ REG_PC: 0, mem }))
]) {
  assert.equal(readCpuChecked({ cpu: cpu && { ...registers, ...cpu } }, read), false)
}
for (const key of Object.keys(registers)) {
  for (const value of [undefined, null, -1, 256, 1.5, '0']) {
    const cpu = { ...registers, REG_PC: 1, mem, [key]: value }
    assert.equal(readCpuChecked({ cpu }, read), false, key + '=' + value)
  }
}
assert.equal(calls.length, 0)
mem[0] = 0
for (const REG_PC of [0, 65535]) {
  for (const key of Object.keys(registers)) registers[key] = REG_PC & 255
  const state = { cpu: { ...registers, REG_PC, mem } }
  assert.equal(readCpuChecked(state, read), true)
  assert.equal(calls.at(-1), state)
}
assert.equal(calls.length, 2)
console.log('JSNES CPU dispatch checks passed')
