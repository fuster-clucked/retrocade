// JSNES 3.1.0 serializes CPU memory as a plain JSON array.
// Only checks the PC and memory. Decode into a disposable engine.
export function readCpuChecked(state, read) {
  const { REG_PC: pc, mem } = state?.cpu ?? {}
  if (!Number.isInteger(pc) || pc < 0 || pc > 0xffff) return false
  if (!Array.isArray(mem) || mem.length !== 0x10000) return false
  for (const byte of mem) {
    if (!Number.isInteger(byte) || byte < 0 || byte > 255) return false
  }
  read(state)
  return true
}
