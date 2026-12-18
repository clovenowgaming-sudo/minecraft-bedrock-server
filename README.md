# Termux Toolkit

33 tools dalam satu file Python untuk Termux: downloader YouTube/TikTok, konverter media, dan banyak utilitas sehari-hari. Tanpa kebutuhan root, cukup Python.

## Fitur

**Downloader** (pakai `yt-dlp`)
- YouTube: video MP4, audio MP3, playlist
- TikTok: video, audio MP3
- Instagram, Facebook, Twitter/X
- Downloader generik untuk URL video lain

**Media** (pakai `ffmpeg`)
- Video → MP3, Video → GIF
- Potong video, kompres video, info file media

**File & Teks**
- Download file dari URL (dengan progress bar)
- Zip / ekstrak zip
- Hash MD5 / SHA1 / SHA256 / SHA512
- Base64 & URL encode/decode
- Statistik teks, generator Lorem ipsum
- Generator password & UUID
- Konverter timestamp, generator QR code

**Ekstra**
- Gambar → ASCII art, resize gambar
- Clipboard copy/paste & text-to-speech (butuh `termux-api`)
- Cuaca (wttr.in), info jaringan/IP, info sistem & dependensi

## Instalasi

Cara cepat:

```bash
cd /path/ke/folder/project
bash install.sh
```

Lalu jalankan dari mana saja:

```bash
tt          # menu interaktif
```

Cara manual:

```bash
pkg install python ffmpeg python-pillow
pip install yt-dlp qrcode
python toolkit.py
```

Opsional untuk fitur clipboard/TTS:

```bash
pkg install termux-api
# + install app "Termux:API" dari F-Droid
```

## Pemakaian

```bash
tt                                    # menu interaktif
tt --list                             # daftar semua tool
tt yt-video "https://youtu.be/xxxx"    # download video YouTube
tt tiktok "https://vt.tiktok.com/xxxx" # download TikTok
tt yt-audio "https://youtu.be/xxxx"    # audio YouTube → MP3
tt mp3 video.mp4                      # video lokal → MP3
tt hash file.txt                      # hash sebuah file
tt password                           # password acak
tt qr "https://termux.dev"             # QR code
```

Tanpa `install.sh` pun bisa: `python toolkit.py yt-video "URL"`.

File hasil download disimpan ke `~/storage/downloads` (kalau `termux-setup-storage` sudah dijalankan), atau `~/Downloads`. Bisa dioverride lewat argumen folder atau environment variable `TT_OUTDIR`.

## Catatan

- Kalau tool downloader gagal, cek `tt sysinfo` untuk memastikan `yt-dlp` dan `ffmpeg` terpasang.
- Kalau `ffmpeg` error soal library setelah install, jalankan `pkg upgrade -y` lalu coba lagi.
- Unduh hanya konten yang kamu berhak atau yang diizinkan pemiliknya.
