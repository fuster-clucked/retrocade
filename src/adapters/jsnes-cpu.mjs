function isByte(value) {
  return Number.isInteger(value) && value >= 0 && value <= 255
}

// JSNES 3.1.0 serializes CPU memory as a plain JSON array.
// Checks the PC, byte registers and memory. Decode into a disposable engine.
export function readCpuChecked(state, read) {
  const { REG_PC: pc, mem } = state?.cpu ?? {}
  if (!Number.isInteger(pc) || pc < 0 || pc > 0xffff) return false
  for (const key of ['REG_ACC', 'REG_X', 'REG_Y', 'REG_SP']) {
    const byte = state.cpu[key]
    if (!isByte(byte)) return false
  }
  if (!Array.isArray(mem) || mem.length !== 0x10000) return false
  for (const byte of mem) {
    if (!isByte(byte)) return false
  }
  read(state)
  return true
}

// create must supply an independent engine loaded with the matching ROM.
export function decodeSnapshot(bytes, create) {
  try {
    const state = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(bytes))
    if (state?.version !== 2) return null
    let candidate = null
    readCpuChecked(state, value => {
      candidate = create()
      candidate.fromJSON(value)
    })
    return candidate
  } catch {
    return null
  }
}

export function encodeSnapshot(engine) {
  try {
    let bytes = null
    readCpuChecked(engine.toJSON(), state => {
      bytes = new TextEncoder().encode(JSON.stringify(state))
    })
    return bytes
  } catch {
    return null
  }
}
