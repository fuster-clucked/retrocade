/// Identifiers must describe the exact game content and compatible engine build.
#[derive(Clone, Copy, PartialEq, Eq)]
pub struct Compatibility<'a> {
    pub game: &'a str,
    pub console: &'a str,
    pub engine: &'a str,
    pub format: u32,
}

pub struct SaveState {
    game: String,
    console: String,
    engine: String,
    format: u32,
    payload: Vec<u8>,
}

impl SaveState {
    pub fn new(id: Compatibility<'_>, payload: Vec<u8>) -> Self {
        Self {
            game: id.game.into(),
            console: id.console.into(),
            engine: id.engine.into(),
            format: id.format,
            payload,
        }
    }

    pub fn capture<E: StateCapture + ?Sized>(engine: &E) -> Result<Self, E::Error> {
        Ok(Self::new(engine.compatibility(), engine.save()?))
    }

    pub fn payload_for(&self, current: Compatibility<'_>) -> Option<&[u8]> {
        if [current.game, current.console, current.engine]
            .iter()
            .any(|id| id.trim().is_empty())
        {
            return None;
        }
        let saved = Compatibility {
            game: &self.game,
            console: &self.console,
            engine: &self.engine,
            format: self.format,
        };
        (saved == current).then_some(self.payload.as_slice())
    }
}

pub trait StateCapture: StateEngine {
    fn save(&self) -> Result<Vec<u8>, Self::Error>;
}

pub trait StateEngine {
    type Error;

    fn compatibility(&self) -> Compatibility<'_>;
    fn load(&mut self, bytes: &[u8]) -> Result<(), Self::Error>;
}

#[derive(Debug, PartialEq, Eq)]
pub enum RestoreError<E> {
    Incompatible,
    Engine(E),
}

impl SaveState {
    pub fn restore<E: StateEngine + ?Sized>(
        &self,
        engine: &mut E,
    ) -> Result<(), RestoreError<E::Error>> {
        let bytes = self.payload_for(engine.compatibility())
            .ok_or(RestoreError::Incompatible)?;
        engine.load(bytes).map_err(RestoreError::Engine)
    }
}
