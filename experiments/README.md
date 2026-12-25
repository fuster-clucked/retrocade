# Isolated NES browser trial

On Linux x86_64 with Node 24.22.2, Python 3.14.2 and the system libraries
required by headless Chromium, extract the following npm package members
into a disposable environment. Check each tarball with
`openssl dgst -sha512 -binary package.tgz | openssl base64 -A` before extraction.

| npm package | member | SHA-512 (base64) |
| --- | --- | --- |
| jsnes@1.2.1 | package/dist/jsnes.js as /tmp/jsnes.cjs | Gn+lnv5B5c/TVwFSc8vzo7amiSogRyfMI9UL7VjYgKDrlTLf7GKuK2WD+t0gEcLbzh/NfMpkIlopzN/3cq760A== |
| @sparticuz/chromium@131.0.1 | package/bin/chromium.br | VfmHkQmb/Px0zjwdSQwjRMwFw63Qfj+g4Giumz4jiAGEpXHgIZk6xEwlUz6yiUHVDveK2TEgMR2MR6I3okOE7w== |

Decompress chromium.br with Brotli to /tmp/chromium and make it executable.
The experiment checks both final SHA-256 digests. Use only the local fixture
with this historical browser. No remote pages or debugging port are needed.

```sh
python3 fixtures/controller.py | node experiments/browser.mjs
```

After eight frames per stage, all 61,440 canvas pixels must match. The
diamond moves from x=64 to x=160 while Z is down and returns on release.
The debugging protocol supplies the keyboard events. This checks canvas
readback in one headless browser. It cannot establish physical input latency,
compositor presentation, sustained speed or Rust application behavior.

After those 24 warmup frames the trial times 300 unpaced engine calls
with the browser monotonic clock. It counts completed canvas writes.
The minimum is 60 updates/s because the engine must process at least
one nominal NTSC frame per 16.7 ms on average. Five seconds of emulated
time amortizes timer rounding while keeping the smoke test short.
This measures throughput on the current host. It excludes audio output,
display pacing and application overhead. The diagnostic is a light load.

The timed run also counts finite stereo pairs from the engine callback
within each frame. At 48,000 Hz and nominal 60 fps the target is 800
pairs per frame. A 1% margin (792–808 inclusive) accommodates NTSC timing
near 60.1 fps and integer sample boundaries while detecting a missed
frame even if later callbacks compensate. Silence passes this check.
No samples reach an audio device, so playback continuity remains untested.

After timing, the trial holds A for eight frames and serializes the engine
through JSON. A fresh instance loads the same ROM and restores that snapshot.
The trial reapplies A, then compares every RGB pixel with the uninterrupted
instance for eight held frames and eight released frames. Each stage uses
the same settling time as the keyboard check. A white diamond pixel at the
expected position confirms movement at each stage.

The fixture responds directly to input. A matching picture alone cannot
prove that all hidden state survived. This checks engine API interoperability
within one page. Application restart, durable storage, audio restoration and
compatibility checks remain outside this experiment.

### Rust keyboard trial

With the same prerequisites, use Rust 1.90.0 on x86_64 Linux with the
native and wasm32-unknown-unknown standard libraries and a native linker.
Run `sh experiments/input.sh` from the repository root with rustc on PATH.
The script compiles a native contract test and a temporary Wasm module
from the same source. Chromium runs the module synchronously and passes
physical letter key codes as uppercase ASCII and press flags as 0 or 1.
Rust returns 1 for A down, 0 for A up and -1 to ignore the event.
The original command without a module retains the JS-only comparison.
The keyboard checks exercise mapping independently of the timed loop.

SHA-256 pins for the trial archives from
`https://static.rust-lang.org/dist/2025-09-18/` follow.

```text
e6e3964f4a9639688577d5a3609633b983c795ad8de43c9eceb878a84d1aeb78  rust-std-1.90.0-wasm32-unknown-unknown.tar.xz
663f4ab7945b392d5e5294dec1b050a66820a20e86f084ec37eeb0f2f7ff5569  rust-std-1.90.0-x86_64-unknown-linux-gnu.tar.xz
48c2a42de9e92fcae8c24568f5fe40d5734696a6f80e83cc6d46eef1a78f13c9  rustc-1.90.0-x86_64-unknown-linux-gnu.tar.xz
```

The timed frame loop also trials one running flag per Wasm instance.
Before timing, the harness requests one frame while stopped, one after
start, two after stop and one after resuming the same engine. Canvas
update counts must be 0, 1, 0 and 1 respectively. Keyboard warmup and
snapshot comparisons step the engine directly. This trial does not
test a cold restart or a user-facing application lifecycle.

After the keyboard and lifecycle checks, the trial presses Z again and
checks every held pixel. It dispatches a synthetic window blur without
keyup and expects the resting image after eight frames. This exercises
the release handler in both input variants. Real OS focus changes and
keyboard repeat across windows remain untested.

The Wasm trial also schedules one NES frame per requestAnimationFrame
callback until the Rust gate closes. An independent observer counts canvas
writes on each callback and checks the full image on the eighth, using
the same settling interval as the stepped test. Stopping must leave the
released image intact with zero writes for eight callbacks. This checks
scheduling and keyboard delivery only. Display refresh rates vary, so this
loop does not establish correct emulation speed or audio synchronization.

The Wasm trial adds a Pause button below the binding hint. After the
direct restart check, Chromium clicks the button twice. The label must
change to Resume and back to Pause. Eight callbacks per click must show
zero and then one canvas write per callback with the resting image intact.
The harness closes the page automatically after its checks.

### Open the isolated trial locally

With the same verified dependencies and Rust toolchain, run from the
repository root to retain the HTML after the checks finish.

```sh
trial=$(mktemp -d)
rustc --edition=2021 --target wasm32-unknown-unknown --crate-type cdylib -O experiments/input.rs -o "$trial/input.wasm" &&
python3 fixtures/controller.py | node experiments/browser.mjs "$trial/input.wasm" &&
printf '%s\n' "$trial/input.wasm.html"
```

Open the printed path in a browser. Hold Z to move the diamond right,
then release it to return left. The file embeds the engine, Wasm and ROM
for local evaluation. Audio samples are counted silently. The fresh-tab
check observes the canvas after eight callbacks per input stage without
injecting the session. Keep the generated file local pending distribution review.

Each animation callback passes its timestamp to Rust scheduled_tick. Rust invokes
the injected engine.frame function at most once per callback at a nominal 60 Hz and skips it while
paused. The harness counts calls at the Wasm import boundary over the same
eight callbacks used for canvas checks. The unpaced benchmark and replay
still step JSNES directly, so their rates exclude this dispatch path.

Hold the NES A button beside Pause to move the diamond without a keyboard.
The standalone test enables Chromium touch emulation and sends a touch at
the button center. It checks all pixels after eight callbacks each for
press, release, a second press and cancellation. This covers one contact
at a time. The test also overlaps Z with that contact in both orders.
Releasing either input keeps A down until the other releases. Physical
mobile devices and multiple simultaneous contacts remain untested.

The injected trial supplies deterministic 120 Hz timestamps, pauses and
resumes, then drives the eight-callback checks with 60 Hz timestamps.
The standalone page uses browser time. Native tests simulate ten minutes
at four refresh rates. These checks do not measure sustained real-time speed.
Slow displays and long stalls can still reduce gameplay speed.

The standalone file sets `default-src 'none'` before loading JSNES. It
allows inline scripts and styles, data scripts and Wasm compilation.
Chromium must report enforced connect-src, img-src and form-action violations for
loopback fetch, image and empty POST probes. Connection failure alone cannot pass.
These probes do not cover non-form navigation or other browsers.

For a standard browser gamepad, press the lower face button (button 0)
to hold NES A. Any connected standard pad can hold it. The standalone
test substitutes a sparse gamepad list in Chromium and checks the canvas
on press, release, disconnect and overlap with Z. This simulation bypasses
browser device discovery and cannot verify Bluetooth pairing or hardware.
