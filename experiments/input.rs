#[test]
fn only_z_controls_a() {
    assert_eq!(map_key(b'Z', true), 1);
    assert_eq!(map_key(b'Z', false), 0);
    assert_eq!(map_key(b'X', true), -1);
    assert_eq!(map_key(b'X', false), -1);
}

#[no_mangle]
pub extern "C" fn map_key(code: u8, pressed: bool) -> i32 {
    if code == b'Z' { i32::from(pressed) } else { -1 }
}

#[test]
fn frames_only_while_running() {
    assert!(!running());
    let mut calls = 0;
    tick(|| calls += 1);
    assert_eq!(calls, 0);
    set_running(true);
    tick(|| calls += 1);
    assert_eq!(calls, 1);
    assert!(running());
    set_running(false);
    assert!(!running());
    set_running(true);
    assert!(running());
    assert!(!toggle_running());
    assert!(!running());
    assert!(toggle_running());
    assert!(running());
}

use std::sync::atomic::{AtomicBool, Ordering};

static RUNNING: AtomicBool = AtomicBool::new(false);

#[no_mangle]
pub extern "C" fn running() -> bool {
    RUNNING.load(Ordering::Relaxed)
}

#[no_mangle]
pub extern "C" fn set_running(enabled: bool) {
    RUNNING.store(enabled, Ordering::Relaxed);
}

#[no_mangle]
pub extern "C" fn toggle_running() -> bool {
    // fetch_xor returns the previous flag. The button needs the new state.
    !RUNNING.fetch_xor(true, Ordering::Relaxed)
}

fn tick(frame: impl FnOnce()) {
    if running() {
        frame();
    }
}

fn frame_due(next: &std::cell::Cell<Option<f64>>, timestamp_ms: f64, enabled: bool) -> bool {
    const PERIOD: f64 = 1000.0 / 60.0;
    if !enabled {
        next.set(None);
        return false;
    }
    let deadline = next.get().unwrap_or(timestamp_ms);
    // Allow sub-millisecond browser timestamp rounding.
    if timestamp_ms + 0.5 < deadline {
        return false;
    }
    // Keep fractional phase, dropping missed frames after a long stall.
    next.set(Some(if timestamp_ms - deadline >= PERIOD {
        timestamp_ms + PERIOD
    } else {
        deadline + PERIOD
    }));
    true
}

#[test]
fn pace_at_common_refresh_rates() {
    for hz in [60, 90, 120, 144] {
        let next = std::cell::Cell::new(None);
        let frames = (0..hz * 600)
            .filter(|&i| frame_due(&next, i as f64 * 1000.0 / hz as f64, true))
            .count();
        assert_eq!(frames, 36000, "{hz} Hz");
        assert!(!frame_due(&next, 600000.0, false));
        assert!(frame_due(&next, 601000.0, true));
        assert!(!frame_due(&next, 601001.0, true));
    }
}

#[cfg(target_arch = "wasm32")]
#[no_mangle]
pub extern "C" fn scheduled_tick(timestamp_ms: f64) {
    thread_local! {
        static NEXT: std::cell::Cell<Option<f64>> = const { std::cell::Cell::new(None) };
    }
    if !NEXT.with(|next| frame_due(next, timestamp_ms, running())) {
        return;
    }
    #[link(wasm_import_module = "engine")]
    extern "C" {
        fn frame();
    }

    // The host binds a synchronous, zero-argument engine step at instantiation.
    tick(|| unsafe { frame() });
}
