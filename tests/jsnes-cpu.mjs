import assert from 'node:assert/strict'
import { readCpuChecked } from '../src/adapters/jsnes-cpu.mjs'

const mem = Array(65536).fill(255)
const calls = []
const read = state => calls.push(state)
for (const cpu of [
  null, { mem }, ...[-1, 65536, 1.5, '0'].map(REG_PC => ({ REG_PC, mem })),
  ...[null, [], mem.slice(1), [...mem, 0], ...[-1, 256, 1.5, '0'].map(value =>
    [...mem.slice(1), value])].map(mem => ({ REG_PC: 0, mem }))
]) {
  assert.equal(readCpuChecked({ cpu }, read), false)
}
assert.equal(calls.length, 0)
mem[0] = 0
for (const REG_PC of [0, 65535]) {
  const state = { cpu: { REG_PC, mem } }
  assert.equal(readCpuChecked(state, read), true)
  assert.equal(calls.at(-1), state)
}
assert.equal(calls.length, 2)
console.log('JSNES CPU dispatch checks passed')
