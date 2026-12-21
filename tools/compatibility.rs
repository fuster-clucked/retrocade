use retrocade::{Compatibility, SaveState};

#[unsafe(no_mangle)]
pub extern "C" fn compatible_only() -> bool {
    let current = Compatibility {
        game: "game-a",
        console: "nes",
        engine: "engine-v1",
        format: 1,
    };
    let saved = SaveState::new(current, vec![7, 42]);
    saved.payload_for(current) == Some(&[7, 42][..])
        && [
            Compatibility { game: "game-b", ..current },
            Compatibility { console: "snes", ..current },
            Compatibility { engine: "engine-v2", ..current },
            Compatibility { format: 2, ..current },
        ].into_iter().all(|other| saved.payload_for(other).is_none())
}

#[cfg(not(target_arch = "wasm32"))]
fn main() {
    assert!(compatible_only());
}
