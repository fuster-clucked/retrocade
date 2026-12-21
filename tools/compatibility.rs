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
    assert!(identified_only());
    assert!(restore_contract());
    assert!(replay_contract());
}

use retrocade::{RestoreError, StateEngine};

struct Counter {
    value: u8,
    attempts: usize,
}

impl StateEngine for Counter {
    type Error = &'static str;

    fn compatibility(&self) -> Compatibility<'_> {
        Compatibility { game: "counter", console: "test", engine: "v1", format: 1 }
    }

    fn load(&mut self, bytes: &[u8]) -> Result<(), Self::Error> {
        self.attempts += 1;
        let [value] = bytes else { return Err("invalid length") };
        self.value = *value;
        Ok(())
    }
}

#[unsafe(no_mangle)]
pub extern "C" fn restore_contract() -> bool {
    let source = Counter { value: 42, attempts: 0 };
    let id = source.compatibility();
    let mut target = Counter { value: 0, attempts: 0 };
    let wrong = SaveState::new(Compatibility { format: 2, ..id }, vec![9]);
    wrong.restore(&mut target) == Err(RestoreError::Incompatible)
        && target.attempts == 0
        && SaveState::new(id, vec![]).restore(&mut target)
            == Err(RestoreError::Engine("invalid length"))
        && target.value == 0
        && SaveState::new(id, vec![42]).restore(&mut target) == Ok(())
        && target.value == 42 && target.attempts == 2
}

use retrocade::StateCapture;

impl StateCapture for Counter {
    fn save(&self) -> Result<Vec<u8>, Self::Error> {
        if self.value == 255 { Err("capture failed") } else { Ok(vec![self.value]) }
    }
}

#[unsafe(no_mangle)]
pub extern "C" fn replay_contract() -> bool {
    let mut engine = Counter { value: 41, attempts: 0 };
    let Ok(snapshot) = SaveState::capture(&engine) else { return false };
    engine.value += 1;
    let expected = engine.value;
    engine.value = 255;
    if !matches!(SaveState::capture(&engine), Err("capture failed"))
        || snapshot.restore(&mut engine).is_err() {
        return false;
    }
    engine.value += 1;
    engine.value == expected
}

#[unsafe(no_mangle)]
pub extern "C" fn identified_only() -> bool {
    let valid = Compatibility {
        game: "game-a",
        console: "nes",
        engine: "engine-v1",
        format: 1,
    };
    ["", " \t"].into_iter().all(|blank| {
        [
            Compatibility { game: blank, ..valid },
            Compatibility { console: blank, ..valid },
            Compatibility { engine: blank, ..valid },
        ].into_iter().all(|id| SaveState::new(id, vec![1]).payload_for(id).is_none())
    })
}
