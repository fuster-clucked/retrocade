#[path = "../src/lib.rs"]
mod core_logic;

use core_logic::SnapshotIdentity;

#[no_mangle]
pub extern "C" fn check_identity() -> bool {
    let live = SnapshotIdentity {
        console: "nes",
        rom_sha256: [1; 32],
        engine: "test-engine",
        format_version: 1,
    };
    let mut other_rom = live.rom_sha256;
    other_rom[31] ^= 1;
    live == live.clone()
        && live != SnapshotIdentity { console: "snes", ..live }
        && live != SnapshotIdentity { rom_sha256: other_rom, ..live }
        && live != SnapshotIdentity { engine: "second", ..live }
        && live != SnapshotIdentity { format_version: 2, ..live }
}

#[test]
fn compares_all_fields() {
    assert!(check_identity());
}

#[no_mangle]
pub extern "C" fn check_restore() -> bool {
    let live = SnapshotIdentity {
        console: "nes",
        rom_sha256: [7; 32],
        engine: "test",
        format_version: 1,
    };
    let mut calls = 0;
    let mut encodes = 0;
    let mut engine = |bytes: &[u8]| {
        calls += 1;
        bytes == [2, 3]
    };
    for invalid in [
        SnapshotIdentity { console: "ne\0s", ..live },
        SnapshotIdentity { engine: "te\u{85}st", ..live },
        SnapshotIdentity { console: " ", ..live },
        SnapshotIdentity { engine: "", ..live },
        SnapshotIdentity { format_version: 0, ..live },
    ] {
        let captured = invalid.capture(|| {
            encodes += 1;
            Some(vec![2, 3])
        });
        if captured.is_some() || encodes != 0
            || invalid.restore(&invalid, &[2, 3], &mut engine) {
            return false;
        }
    }
    for other in [
        SnapshotIdentity { console: "snes", ..live },
        SnapshotIdentity { engine: "another", ..live },
        SnapshotIdentity { format_version: 2, ..live },
        SnapshotIdentity { rom_sha256: [8; 32], ..live },
    ] {
        if live.restore(&other, &[2, 3], &mut engine) {
            return false;
        }
    }
    live.restore(&live, &[2, 3], &mut engine) && calls == 1
}

#[test]
fn guards_engine_restore() {
    assert!(check_restore());
}

#[no_mangle]
pub extern "C" fn check_session() -> bool {
    let identity = SnapshotIdentity {
        console: "nes",
        rom_sha256: [7; 32],
        engine: "test",
        format_version: 1,
    };
    let other = SnapshotIdentity { format_version: 2, ..identity };
    let mut live = 42u16;
    let mut calls = 0;
    let mut decode = |bytes: &[u8]| {
        calls += 1;
        Some(u16::from_le_bytes(bytes.try_into().ok()?))
    };
    !identity.restore_into(&mut live, &other, &[1, 2], &mut decode)
        && live == 42
        && !identity.restore_into(&mut live, &identity, &[1], &mut decode)
        && live == 42
        && identity.restore_into(&mut live, &identity, &[1, 2], &mut decode)
        && live == 513
        && calls == 2
}

#[test]
fn replaces_only_after_successful_decode() {
    assert!(check_session());
}

#[no_mangle]
pub extern "C" fn check_capture() -> bool {
    let identity = SnapshotIdentity {
        console: "nes",
        rom_sha256: [7; 32],
        engine: "test",
        format_version: 1,
    };
    let invalid = SnapshotIdentity { format_version: 0, ..identity };
    let mut calls = 0;
    if invalid.capture(|| {
        calls += 1;
        Some(vec![1])
    }).is_some() || calls != 0 || identity.capture(|| None).is_some() {
        return false;
    }

    let mut live = 513u16;
    let Some(saved) = identity.capture(|| Some(live.to_le_bytes().to_vec())) else {
        return false;
    };
    live = 42;
    identity.restore_into(&mut live, &saved.identity, &saved.payload, |bytes| {
        Some(u16::from_le_bytes(bytes.try_into().ok()?))
    }) && live == 513
}

#[test]
fn captures_restorable_snapshots() {
    assert!(check_capture());
}

use core_logic::CaptureEngine;
use std::cell::Cell;

struct Adapter<const BYTE: u8> {
    version: u32,
    enabled: bool,
    calls: Cell<u32>,
}

impl<const BYTE: u8> CaptureEngine for Adapter<BYTE> {
    fn contract_version(&self) -> u32 { self.version }
    fn supports_capture(&self) -> bool { self.enabled }
    fn encode(&self) -> Option<Vec<u8>> {
        self.calls.set(self.calls.get() + 1);
        Some(vec![BYTE])
    }
}

fn capture_contract<const BYTE: u8>() -> bool {
    let identity = SnapshotIdentity {
        console: "nes",
        rom_sha256: [7; 32],
        engine: "test",
        format_version: 3,
    };
    for (version, enabled) in [(0, true), (2, true), (1, false), (1, true)] {
        let adapter = Adapter::<BYTE> { version, enabled, calls: Cell::new(0) };
        let saved = identity.capture_from(&adapter);
        if version == 1 && enabled {
            if adapter.calls.get() != 1 || !saved.is_some_and(|s| {
                s.identity == identity && s.payload == [BYTE]
            }) {
                return false;
            }
        } else if saved.is_some() || adapter.calls.get() != 0 {
            return false;
        }
    }
    true
}

#[no_mangle]
pub extern "C" fn check_contract() -> bool {
    capture_contract::<1>() && capture_contract::<2>()
}

#[test]
fn checks_capture_contract_before_encoding() {
    assert!(check_contract());
}

impl<const BYTE: u8> core_logic::RestoreEngine<u8> for Adapter<BYTE> {
    fn contract_version(&self) -> u32 { self.version }
    fn supports_restore(&self) -> bool { self.enabled }
    fn decode(&self, bytes: &[u8]) -> Option<u8> {
        self.calls.set(self.calls.get() + 1);
        (bytes == [BYTE]).then_some(BYTE)
    }
}

fn restore_contract<const BYTE: u8>() -> bool {
    let identity = SnapshotIdentity {
        console: "nes",
        rom_sha256: [7; 32],
        engine: "test",
        format_version: 3,
    };
    for (version, enabled) in [(0, true), (2, true), (1, false), (1, true)] {
        let adapter = Adapter::<BYTE> { version, enabled, calls: Cell::new(0) };
        let mut live = 42;
        let mut saved = identity.capture(|| Some(vec![BYTE])).unwrap();
        saved.identity.format_version += 1;
        if identity.restore_with(&mut live, &saved, &adapter)
            || live != 42 || adapter.calls.get() != 0 {
            return false;
        }
        saved.identity = identity.clone();
        let supported = version == 1 && enabled;
        if identity.restore_with(&mut live, &saved, &adapter) != supported
            || live != (if supported { BYTE } else { 42 })
            || adapter.calls.get() != u32::from(supported) {
            return false;
        }
        saved.payload.clear();
        live = 42;
        if identity.restore_with(&mut live, &saved, &adapter)
            || live != 42 || adapter.calls.get() != 2 * u32::from(supported) {
            return false;
        }
    }
    true
}

#[no_mangle]
pub extern "C" fn check_restore_contract() -> bool {
    restore_contract::<1>() && restore_contract::<2>()
}

#[test]
fn checks_restore_contract_before_decoding() {
    assert!(check_restore_contract());
}
