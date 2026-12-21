/// Identifiers must describe the exact game content and compatible engine build.
#[derive(Clone, Copy, PartialEq, Eq)]
pub struct Compatibility<'a> {
    pub game: &'a str,
    pub console: &'a str,
    pub engine: &'a str,
    pub format: u32,
}

pub struct SaveState<'a> {
    compatibility: Compatibility<'a>,
    payload: Vec<u8>,
}

impl<'a> SaveState<'a> {
    pub fn new(compatibility: Compatibility<'a>, payload: Vec<u8>) -> Self {
        Self { compatibility, payload }
    }

    pub fn payload_for(&self, current: Compatibility<'_>) -> Option<&[u8]> {
        (self.compatibility == current).then_some(self.payload.as_slice())
    }
}
