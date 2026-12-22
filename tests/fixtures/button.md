# NES button diagnostic

Original Retrocade test data, copyright 2026 Retrocade. Distributed under
the [project MIT license](../../LICENSE). No external code or artwork.

After warmup the expected backdrop is palette index $11 when released
and $21 while player one holds A. Allow two frames after changing input.
Compare palette values or use the engine's palette for RGB comparisons.

The iNES header is 4e 45 53 1a 01 followed by eleven zero bytes.
One 16 KiB NROM bank starts with the bytes below at $C000. Fill with
zeros through $FFF9 and append 00 c0 three times for the vectors.
There is no CHR ROM.

~~~
78 d8 a2 ff 9a    SEI CLD LDX #ff TXS
a9 00 8d 00 20    disable NMI
8d 01 20          disable rendering
2c 02 20          clear vblank
2c 02 20 10 fb    wait for first vblank
2c 02 20 10 fb    frame: wait for next vblank
a9 01 8d 16 40    latch controller
a9 00 8d 16 40    release latch
ad 16 40 29 01    read player one A bit
0a 0a 0a 0a       shift into palette brightness
18 69 11 aa          X = color
a9 3f 8d 06 20    palette high address
a9 00 8d 06 20    palette low address
8e 07 20          set universal backdrop
a9 00 8d 06 20    move address outside palette
8d 06 20          finish address
4c 15 c0          repeat
~~~

SHA-256 `76b14b48dc1957cf10a315784518fef017097c458a25375113cdfcfc19cbbff5`
