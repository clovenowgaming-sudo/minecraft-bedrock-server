# Neon Dash — Geometry Dash Remake (Rust)

Remake Geometry Dash dari nol pakai **Rust + [macroquad](https://macroquad.rs)**,
dengan semua **9 gamemode** versi 2.2: Cube, Ship, Ball, UFO, Wave, Robot,
Spider, Swing Copter, dan Jetpack.

> Fan remake tidak resmi, tidak berafiliasi dengan RobTop Games.
> Karena aset asli Geometry Dash (tekstur, ikon, lagu seperti Stereo Madness)
> adalah karya berhak cipta, repo ini **tidak** mengambil aset dari Google/GitHub
> milik orang lain. Semua sprite digambar prosedural pakai kode (gaya neon),
> levelnya layout orisinal, dan musiknya loop synth orisinal yang digenerate
> oleh [`tools/generate_music.py`](tools/generate_music.py) — jadi aman dibagi
> dan di-build ulang kapan saja.

## Gamemode (9)

| Mode | Cara main |
|---|---|
| Cube | Tap/hold untuk lompat (hold = lompat lagi saat mendarat) |
| Ship | Hold untuk terbang naik, lepas untuk turun |
| Ball | Tap untuk membalik gravitasi (lantai ↔ langit-langit) |
| UFO | Tap berulang untuk flap kecil |
| Wave | Hold = diagonal naik, lepas = diagonal turun |
| Robot | Hold untuk charge lompatan, lepas untuk melompat sejauh charge-nya |
| Spider | Tap untuk teleport ke permukaan seberangnya |
| Swing Copter | Hold untuk naik, lepas untuk menyelam (lebih berat dari Ship) |
| Jetpack | Hold untuk thrust, karakter tetap tegak |

Termasuk juga: portal antar-mode, yellow pad, yellow orb, practice mode
(checkpoint otomatis), pause, retry cepat, dan progress % per level.

## Level bawaan

1. **Neon Madness** — Easy ★1 — Cube + Ship
2. **Pulse Runner** — Normal ★3 — Cube, UFO, Ball, Wave, Robot
3. **Polaris Verdict** — Hard ★7 — semua 9 mode di satu level

## Kontrol

- **Keyboard**: `Space` / `↑` / `W` (tap, hold, lepas — sama seperti GD)
- **Mouse**: klik kiri (tap & hold)
- **Layar sentuh (Android)**: sentuh untuk tap/hold, lepas untuk release
- `P` pause, `R` retry, `Esc` ke menu (dari pause), tombol di layar untuk pause/menu

## Build & jalan lokal

Butuh Rust (via [rustup](https://www.rust-lang.org/tools/install)).

```bash
cd geometry-dash
cargo run --release        # desktop (Windows/Linux/macOS)
cargo test                 # unit test core: physics kesembilan mode
```

## Build Android (.apk)

Mengikuti panduan resmi macroquad: <https://macroquad.rs/articles/android>

Prasyarat: Android SDK + NDK, dan `cargo-quad-apk`:

```bash
cargo install cargo-quad-apk
export ANDROID_HOME=/path/ke/android-sdk
export NDK_HOME=/path/ke/android-ndk
cd geometry-dash/app
cargo quad-apk build --release
# APK keluar di target/android-artifacts/release/apk/
```

## Build di GitHub (Windows + Android) — sudah disiapkan

Di root repo ada workflow
[`.github/workflows/geometry-dash-rust.yml`](../.github/workflows/geometry-dash-rust.yml)
yang:

1. menjalankan `cargo test` untuk core (physics 9 mode),
2. build **Windows** `.exe` (di-zip) di `windows-latest`,
3. build **Android** `.apk` (aarch64) pakai `cargo-quad-apk` + Android SDK/NDK,
4. kalau push tag `v*` (mis. `v0.1.0`), otomatis membuat **GitHub Release**
   berisi zip Windows + APK Android.

Cara pakai: push perubahan di folder `geometry-dash/` ke `main`, lalu buka
tab **Actions → Neon Dash (Geometry Dash Rust) → Run workflow** (atau tunggu
build otomatis dari push). Hasil build bisa diunduh dari **Artifacts** di
halaman run workflow tersebut. Bisa juga jalan manual kapan saja lewat
**Run workflow**.

## Struktur proyek

```
geometry-dash/
├── Cargo.toml          # workspace
├── core/               # gameplay murni (tanpa grafis): physics 9 mode,
│   └── src/            #   tabrakan, portal/pad/orb, dan 3 level bawaan
│       ├── lib.rs      #   engine + unit test tiap mode
│       └── level.rs    #   LevelBuilder + definisi level
├── app/                # binary macroquad (rendering, menu, input, musik)
│   ├── assets/neon_loop.wav   # musik loop orisinal (generate sendiri)
│   └── src/main.rs
└── tools/generate_music.py    # generator musiknya (pure python)
```

## Musik

`app/assets/neon_loop.wav` digenerate dari nol (progression Am–F–C–G,
140 BPM) oleh skrip di atas, lalu di-embed ke binary pakai `include_bytes!`
dan diputar ulang dari awal di setiap attempt — mirip GD yang musiknya
restart tiap mati. Jalankan ulang generatornya kapan saja:

```bash
python3 geometry-dash/tools/generate_music.py
```
