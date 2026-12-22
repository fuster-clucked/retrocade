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
    let mut engine = |bytes: &[u8]| {
        calls += 1;
        bytes == [2, 3]
    };
    for invalid in [
        SnapshotIdentity { console: " ", ..live },
        SnapshotIdentity { engine: "", ..live },
        SnapshotIdentity { format_version: 0, ..live },
    ] {
        if invalid.restore(&invalid, &[2, 3], &mut engine) {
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
