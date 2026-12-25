set -eu
dir=$(mktemp -d)
trap 'rm -f "$dir/native" "$dir/input.wasm" "$dir/input.wasm.html" "$dir/controller.nes"; rmdir "$dir"' EXIT
rustc --edition=2021 --test experiments/input.rs -o "$dir/native"
"$dir/native"
rustc --edition=2021 --target wasm32-unknown-unknown --crate-type cdylib -O experiments/input.rs -o "$dir/input.wasm"
python3 fixtures/controller.py > "$dir/controller.nes"
node experiments/browser.mjs "$dir/input.wasm" < "$dir/controller.nes"
