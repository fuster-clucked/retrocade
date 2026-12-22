/// Identifies the session and state format needed to interpret a snapshot.
/// Equality checks compatibility only. It does not validate payload bytes.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SnapshotIdentity<'a> {
    pub console: &'a str,
    pub rom_sha256: [u8; 32],
    pub engine: &'a str,
    pub format_version: u32,
}

impl SnapshotIdentity<'_> {
    /// Dispatch a compatible snapshot. Version zero denotes an unspecified format.
    /// The engine must reject invalid payloads without changing live execution.
    pub fn restore(
        &self,
        saved: &SnapshotIdentity<'_>,
        payload: &[u8],
        apply: impl FnOnce(&[u8]) -> bool,
    ) -> bool {
        self == saved
            && !saved.console.trim().is_empty()
            && !saved.engine.trim().is_empty()
            && saved.format_version != 0
            && apply(payload)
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
