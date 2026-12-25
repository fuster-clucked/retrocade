#[test]
fn only_z_controls_a() {
    assert_eq!(map_key(b'Z', true), 1);
    assert_eq!(map_key(b'Z', false), 0);
    assert_eq!(map_key(b'X', true), -1);
    assert_eq!(map_key(b'X', false), -1);
}
