# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Retrocade
"""Original NROM-128 diagnostic. Run python3 fixtures/controller.py > controller.nes.

Hold controller one's A button to move the diamond from x=64 to x=160.
Release to return. All program and tile bytes below are covered by ../LICENSE.
"""


def image():
    # 6502 source in hexadecimal, loaded at $C000.
    program = bytes.fromhex("""
        78 d8 a2 ff 9a e8
        8e 00 20 8e 01 20
        2c 02 20 10 fb
        2c 02 20 10 fb
    """)  # Disable interrupts and rendering, set stack, wait for PPU.
    program += bytes.fromhex("""
        8e 03 20 8e 04 20 e8 d0 fa
        a9 3f 8d 06 20 a9 00 8d 06 20
        a9 0f a2 11 8d 07 20 ca d0 fa
        a9 30 8d 07 20
        a9 10 8d 01 20
    """)  # Clear OAM. Black backdrop, white sprite ink. Enable sprites.
    loop = 0xC000 + len(program)
    # LDX changes Z. Set default X before AND so BEQ tests only the A bit.
    program += bytes.fromhex("""
        2c 02 20 10 fb
        a9 01 8d 16 40 a9 00 8d 16 40
        a2 40 ad 16 40 29 01 f0 02 a2 a0
    """)  # On vblank latch pad 1, read A, select X coordinate.
    program += bytes.fromhex("""
        a9 00 8d 03 20 a9 6f 8d 04 20
        a9 01 8d 04 20 a9 00 8d 04 20
        8e 04 20 4c
    """) + loop.to_bytes(2, "little")  # Sprite zero at y=112, tile 1, repeat.
    vectors = b"\x00\xc0" * 3
    tiles = bytes(16) + bytes.fromhex("18 3c 7e ff ff 7e 3c 18")
    header = b"NES\x1a\x01\x01" + bytes(10)
    prg = program.ljust(16384 - len(vectors), b"\0") + vectors
    return header + prg + tiles.ljust(8192, b"\0")


if __name__ == "__main__":
    import sys

    sys.stdout.buffer.write(image())
