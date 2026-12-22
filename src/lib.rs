/// Identifies the session and state format needed to interpret a snapshot.
/// Equality checks compatibility only. It does not validate payload bytes.
#[derive(Clone, Debug, Eq, PartialEq)]
pub struct SnapshotIdentity<'a> {
    pub console: &'a str,
    pub rom_sha256: [u8; 32],
    pub engine: &'a str,
    pub format_version: u32,
}
