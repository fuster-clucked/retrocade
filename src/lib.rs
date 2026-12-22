/// Identifies the session and state format needed to interpret a snapshot.
/// Equality checks compatibility only. It does not validate payload bytes.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SnapshotIdentity<'a> {
    pub console: &'a str,
    pub rom_sha256: [u8; 32],
    pub engine: &'a str,
    pub format_version: u32,
}

pub struct Snapshot<'a> {
    pub identity: SnapshotIdentity<'a>,
    pub payload: Vec<u8>,
}

impl<'a> SnapshotIdentity<'a> {
    fn is_valid(&self) -> bool {
        let valid_name = |name: &str| !name.trim().is_empty() && !name.contains(char::is_control);
        valid_name(self.console)
            && valid_name(self.engine)
            && self.format_version != 0
    }

    pub fn capture(&self, encode: impl FnOnce() -> Option<Vec<u8>>) -> Option<Snapshot<'a>> {
        if !self.is_valid() {
            return None;
        }
        Some(Snapshot {
            identity: self.clone(),
            payload: encode()?,
        })
    }

    /// Dispatch a compatible snapshot. Version zero denotes an unspecified format.
    /// The engine must reject invalid payloads without changing live execution.
    pub fn restore(
        &self,
        saved: &SnapshotIdentity<'_>,
        payload: &[u8],
        apply: impl FnOnce(&[u8]) -> bool,
    ) -> bool {
        self == saved && saved.is_valid() && apply(payload)
    }

    /// Decode into independent execution state before replacing the live value.
    pub fn restore_into<T>(
        &self,
        live: &mut T,
        saved: &SnapshotIdentity<'_>,
        payload: &[u8],
        decode: impl FnOnce(&[u8]) -> Option<T>,
    ) -> bool {
        self.restore(saved, payload, |bytes| {
            let Some(candidate) = decode(bytes) else {
                return false;
            };
            *live = candidate;
            true
        })
    }
}

/// Snapshot encoding port. Contract versions are independent of save formats.
pub trait CaptureEngine {
    fn contract_version(&self) -> u32;
    fn supports_capture(&self) -> bool;
    fn encode(&self) -> Option<Vec<u8>>;
}

impl<'a> SnapshotIdentity<'a> {
    pub fn capture_from(&self, engine: &dyn CaptureEngine) -> Option<Snapshot<'a>> {
        if engine.contract_version() != 1 || !engine.supports_capture() {
            return None;
        }
        self.capture(|| engine.encode())
    }
}

/// Decode into independent state so a rejected save leaves gameplay intact.
pub trait RestoreEngine<T> {
    fn contract_version(&self) -> u32;
    fn supports_restore(&self) -> bool;
    fn decode(&self, payload: &[u8]) -> Option<T>;
}

impl SnapshotIdentity<'_> {
    pub fn restore_with<T>(
        &self,
        live: &mut T,
        saved: &Snapshot<'_>,
        engine: &dyn RestoreEngine<T>,
    ) -> bool {
        if engine.contract_version() != 1 || !engine.supports_restore() {
            return false;
        }
        self.restore_into(live, &saved.identity, &saved.payload, |bytes| engine.decode(bytes))
    }
}
