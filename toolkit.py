#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Termux Toolkit - 33 tools dalam satu file Python.

Downloader (YouTube, TikTok, Instagram, Facebook, Twitter/X), konverter media
(ffmpeg), utilitas file & teks, QR code, clipboard, TTS, cuaca dan info sistem.

Pemakaian:
    python toolkit.py            # menu interaktif
    python toolkit.py --list     # daftar semua tool
    python toolkit.py yt-video "https://youtu.be/xxxx"
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import os
import platform
import random
import re
import secrets
import shutil
import socket
import string
import subprocess
import sys
import urllib.parse
import urllib.request
import uuid as uuidlib
import zipfile
from datetime import datetime, timezone
from pathlib import Path

VERSION = "1.0.0"
HOME = Path.home()


# ---------------------------------------------------------------------------
# Warna & output
# ---------------------------------------------------------------------------

def _supports_color() -> bool:
    return (
        sys.stdout.isatty()
        and os.environ.get("NO_COLOR") is None
        and os.environ.get("TERM") != "dumb"
    )


COLOR = _supports_color()


def _c(text, code):
    return f"\033[{code}m{text}\033[0m" if COLOR else str(text)


def bold(t):    return _c(t, "1")
def dim(t):     return _c(t, "2")
def red(t):     return _c(t, "31")
def green(t):   return _c(t, "32")
def yellow(t):  return _c(t, "33")
def cyan(t):    return _c(t, "36")
def magenta(t): return _c(t, "35")


def ok(msg):
    print(green("✔ ") + msg)


def warn(msg):
    print(yellow("⚠ ") + msg)


def err(msg):
    print(red("✖ ") + msg, file=sys.stderr)


def rule(title=""):
    if title:
        print(magenta(f"── {title} ") + dim("─" * max(0, 44 - len(title))))
    else:
        print(dim("─" * 47))


# ---------------------------------------------------------------------------
# Input & helper umum
# ---------------------------------------------------------------------------

def ask(message, default=None, required=True):
    suffix = dim(f" [{default}]") if default not in (None, "") else ""
    while True:
        try:
            raw = input(f"{cyan('?')} {message}{suffix}: ")
        except EOFError:
            err(f"Input dibutuhkan: {message}")
            raise SystemExit(1)
        except KeyboardInterrupt:
            print()
            raise
        raw = raw.strip()
        if raw:
            return raw
        if default not in (None, ""):
            return str(default)
        if not required:
            return ""
        print(yellow("  Wajib diisi, coba lagi."))


def take(argv, message, default=None, required=True):
    """Ambil argumen posisional; kalau habis, tanya interaktif.

    Saat stdin bukan terminal (dipipe/script), pakai default agar tidak menggantung.
    """
    if argv:
        return argv.pop(0)
    if not sys.stdin.isatty():
        if default is not None:
            return str(default)
        if not required:
            return ""
    return ask(message, default=default, required=required)


def to_int(value, default):
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def expand(path):
    return str(Path(os.path.expandvars(os.path.expanduser(str(path)))))


def have(cmd):
    return shutil.which(cmd) is not None


def has_module(name):
    return importlib.util.find_spec(name) is not None


def require(cmd, hint):
    if have(cmd):
        return True
    err(f"`{cmd}` belum terpasang.")
    print(dim("  Install: ") + hint)
    return False


def run_cmd(cmd):
    cmd = [str(c) for c in cmd]
    print(dim("$ " + " ".join(cmd)))
    try:
        return subprocess.call(cmd)
    except KeyboardInterrupt:
        print()
        return 130


def download_dir():
    for cand in (HOME / "storage" / "downloads", HOME / "Downloads", HOME / "Download"):
        if cand.is_dir():
            return cand
    target = HOME / "Downloads"
    target.mkdir(parents=True, exist_ok=True)
    return target


def out_path(src, suffix, tag=""):
    p = Path(src)
    out = p.with_name(p.stem + tag + suffix)
    if out == p:
        out = p.with_name(p.stem + "_out" + suffix)
    return out


def optional_dir(argv):
    if argv:
        return expand(argv.pop(0))
    return os.environ.get("TT_OUTDIR") or None


# ---------------------------------------------------------------------------
# Downloader (yt-dlp)
# ---------------------------------------------------------------------------

def ytdlp_cmd():
    if have("yt-dlp"):
        return ["yt-dlp"]
    if has_module("yt_dlp"):
        return [sys.executable, "-m", "yt_dlp"]
    return None


def run_ytdlp(url, audio=False, playlist=False, outdir=None):
    base = ytdlp_cmd()
    if base is None:
        err("yt-dlp tidak ditemukan.")
        print(dim("  Install: pip install yt-dlp"))
        return 1
    outdir = Path(outdir) if outdir else download_dir()
    outdir.mkdir(parents=True, exist_ok=True)
    cmd = base + [
        url,
        "-o", str(outdir / "%(title).150B [%(id)s].%(ext)s"),
        "--newline",
        "--no-mtime",
    ]
    cmd += ["--yes-playlist"] if playlist else ["--no-playlist"]
    if audio:
        cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    else:
        cmd += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
    print(dim(f"  Simpan ke: {outdir}"))
    print()
    code = run_cmd(cmd)
    if code == 0:
        ok(f"Selesai! File ada di: {outdir}")
    else:
        err(f"yt-dlp berhenti dengan kode {code}.")
    return code


def tool_yt_video(argv):
    return run_ytdlp(take(argv, "Link YouTube"), outdir=optional_dir(argv))


def tool_yt_audio(argv):
    return run_ytdlp(take(argv, "Link YouTube"), audio=True, outdir=optional_dir(argv))


def tool_yt_playlist(argv):
    return run_ytdlp(take(argv, "Link playlist YouTube"), playlist=True, outdir=optional_dir(argv))


def tool_tiktok(argv):
    return run_ytdlp(take(argv, "Link TikTok"), outdir=optional_dir(argv))


def tool_tiktok_audio(argv):
    return run_ytdlp(take(argv, "Link TikTok"), audio=True, outdir=optional_dir(argv))


def tool_instagram(argv):
    return run_ytdlp(take(argv, "Link Instagram (video/foto)"), outdir=optional_dir(argv))


def tool_facebook(argv):
    return run_ytdlp(take(argv, "Link Facebook"), outdir=optional_dir(argv))


def tool_twitter(argv):
    return run_ytdlp(take(argv, "Link Twitter/X"), outdir=optional_dir(argv))


def tool_generic(argv):
    return run_ytdlp(take(argv, "URL video"), outdir=optional_dir(argv))


# ---------------------------------------------------------------------------
# Media (ffmpeg)
# ---------------------------------------------------------------------------

FFMPEG_HINT = "pkg install ffmpeg"


def _need_file(src):
    if not Path(src).is_file():
        err(f"File tidak ditemukan: {src}")
        return False
    return True


def tool_mp3(argv):
    if not require("ffmpeg", FFMPEG_HINT):
        return 1
    src = expand(take(argv, "File video"))
    if not _need_file(src):
        return 1
    out = out_path(src, ".mp3")
    code = run_cmd(["ffmpeg", "-hide_banner", "-y", "-i", src, "-vn", "-q:a", "0", out])
    if code == 0:
        ok(f"MP3 tersimpan: {out}")
    return code


def tool_gif(argv):
    if not require("ffmpeg", FFMPEG_HINT):
        return 1
    src = expand(take(argv, "File video"))
    if not _need_file(src):
        return 1
    fps = take(argv, "FPS", default="12")
    width = take(argv, "Lebar (px)", default="480")
    out = out_path(src, ".gif")
    vf = f"fps={fps},scale={width}:-1:flags=lanczos"
    code = run_cmd(["ffmpeg", "-hide_banner", "-y", "-i", src, "-vf", vf, out])
    if code == 0:
        ok(f"GIF tersimpan: {out}")
    return code


def tool_trim(argv):
    if not require("ffmpeg", FFMPEG_HINT):
        return 1
    src = expand(take(argv, "File video"))
    if not _need_file(src):
        return 1
    start = take(argv, "Mulai (detik atau mm:ss)", default="0")
    dur = take(argv, "Durasi (detik/mm:ss, Enter = sampai akhir)", required=False)
    out = out_path(src, Path(src).suffix, "_trim")
    cmd = ["ffmpeg", "-hide_banner", "-y", "-ss", start, "-i", src]
    if dur:
        cmd += ["-t", dur]
    cmd += ["-c", "copy", out]
    code = run_cmd(cmd)
    if code == 0:
        ok(f"Hasil: {out}")
    return code


def tool_compress(argv):
    if not require("ffmpeg", FFMPEG_HINT):
        return 1
    src = expand(take(argv, "File video"))
    if not _need_file(src):
        return 1
    crf = take(argv, "CRF (18 = bagus, 28 = kecil)", default="28")
    out = out_path(src, ".mp4", "_compressed")
    code = run_cmd([
        "ffmpeg", "-hide_banner", "-y", "-i", src,
        "-vcodec", "libx264", "-crf", crf, "-preset", "veryfast",
        "-acodec", "aac", "-b:a", "128k", out,
    ])
    if code == 0:
        ok(f"Video terkompresi: {out}")
    return code


def tool_mediainfo(argv):
    if not require("ffprobe", FFMPEG_HINT):
        return 1
    src = expand(take(argv, "File media"))
    if not _need_file(src):
        return 1
    try:
        raw = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_format", "-show_streams",
            "-of", "json", src,
        ])
        info = json.loads(raw)
    except Exception as exc:
        err(f"Gagal membaca media: {exc}")
        return 1
    fmt = info.get("format", {})
    dur = float(fmt.get("duration") or 0)
    size = float(fmt.get("size") or 0)
    print(f"{bold('File')}    : {src}")
    print(f"{bold('Durasi')}  : {int(dur // 60)}m {dur % 60:.1f}s")
    print(f"{bold('Ukuran')}  : {size / 1e6:.2f} MB")
    if fmt.get("bit_rate"):
        print(f"{bold('Bitrate')} : {int(fmt['bit_rate']) / 1000:.0f} kbps")
    for stream in info.get("streams", []):
        kind = stream.get("codec_type")
        if kind == "video":
            print(green("  video") + f" : {stream.get('codec_name')} "
                  f"{stream.get('width')}x{stream.get('height')} "
                  f"{stream.get('r_frame_rate', '')} fps")
        elif kind == "audio":
            print(green("  audio") + f" : {stream.get('codec_name')} "
                  f"{stream.get('sample_rate')} Hz {stream.get('channels')} ch")
    return 0


# ---------------------------------------------------------------------------
# File & teks
# ---------------------------------------------------------------------------

def tool_wget(argv):
    url = take(argv, "URL file")
    name = Path(urllib.parse.urlparse(url).path).name or "download.bin"
    dest = expand(take(argv, "Simpan sebagai", default=name))
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 TermuxToolkit"})
        with urllib.request.urlopen(req, timeout=30) as resp, open(dest, "wb") as fh:
            total = int(resp.headers.get("Content-Length") or 0)
            got = 0
            while True:
                chunk = resp.read(1 << 16)
                if not chunk:
                    break
                fh.write(chunk)
                got += len(chunk)
                if total:
                    pct = got * 100 // total
                    sys.stdout.write(f"\r  {got / 1e6:6.1f} / {total / 1e6:.1f} MB ({pct:3d}%)")
                else:
                    sys.stdout.write(f"\r  {got / 1e6:6.1f} MB")
                sys.stdout.flush()
        print()
        ok(f"Tersimpan: {dest} ({Path(dest).stat().st_size / 1e6:.2f} MB)")
        return 0
    except Exception as exc:
        err(f"Gagal download: {exc}")
        return 1


def tool_zip(argv):
    src = expand(take(argv, "File/folder yang di-zip"))
    path = Path(src)
    if not path.exists():
        err(f"Tidak ditemukan: {src}")
        return 1
    out = take(argv, "Nama file zip", default=path.name + ".zip")
    if not out.endswith(".zip"):
        out += ".zip"
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        if path.is_dir():
            for item in path.rglob("*"):
                if item.is_file():
                    zf.write(item, item.relative_to(path.parent))
                    count += 1
        else:
            zf.write(path, path.name)
            count = 1
    ok(f"{count} file → {out} ({Path(out).stat().st_size / 1e6:.2f} MB)")
    return 0


def tool_unzip(argv):
    src = expand(take(argv, "File zip"))
    if not Path(src).is_file():
        err(f"File tidak ditemukan: {src}")
        return 1
    dest = expand(take(argv, "Ekstrak ke folder", default=Path(src).stem))
    try:
        with zipfile.ZipFile(src) as zf:
            names = zf.namelist()
            zf.extractall(dest)
        ok(f"{len(names)} entri diekstrak ke: {dest}")
        return 0
    except Exception as exc:
        err(f"Gagal ekstrak: {exc}")
        return 1


def tool_hash(argv):
    target = take(argv, "File atau teks")
    path = Path(expand(target))
    algos = ["md5", "sha1", "sha256", "sha512"]
    if path.is_file():
        hs = {a: hashlib.new(a) for a in algos}
        with open(path, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                for h in hs.values():
                    h.update(chunk)
        print(f"{bold('File')} : {path} ({path.stat().st_size} bytes)")
    else:
        hs = {a: hashlib.new(a, target.encode()) for a in algos}
        print(f"{bold('Teks')} : {target}")
    for algo, h in hs.items():
        print(f"  {algo.ljust(7)} {h.hexdigest()}")
    return 0


def tool_base64(argv):
    mode = take(argv, "Mode (1=encode, 2=decode)", default="1")
    data = take(argv, "Teks")
    decoding = mode.startswith("2") or mode.lower().startswith("d")
    if decoding:
        try:
            padded = data + "=" * (-len(data) % 4)
            print(base64.b64decode(padded).decode("utf-8", "replace"))
        except Exception as exc:
            err(f"Base64 tidak valid: {exc}")
            return 1
    else:
        print(base64.b64encode(data.encode()).decode())
    return 0


def tool_urlcodec(argv):
    mode = take(argv, "Mode (1=encode, 2=decode)", default="1")
    data = take(argv, "Teks/URL")
    decoding = mode.startswith("2") or mode.lower().startswith("d")
    print(urllib.parse.unquote_plus(data) if decoding else urllib.parse.quote(data, safe=""))
    return 0


def tool_textstats(argv):
    raw = take(argv, "Teks atau path file")
    path = Path(expand(raw))
    text = path.read_text(errors="replace") if path.is_file() else raw
    chars = len(text)
    words = len(re.findall(r"\S+", text))
    lines = len(text.splitlines())
    sentences = len(re.findall(r"[.!?]+(?:\s|$)", text)) or (1 if text.strip() else 0)
    read_min = words / 200
    print(f"{bold('Karakter')} : {chars}")
    print(f"{bold('Kata')}     : {words}")
    print(f"{bold('Baris')}    : {lines}")
    print(f"{bold('Kalimat')}  : {sentences}")
    print(f"{bold('Baca ±')}   : {read_min:.1f} menit")
    return 0


LOREM_WORDS = (
    "lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor "
    "incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud "
    "exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute "
    "irure in reprehenderit voluptate velit esse cillum fugiat nulla pariatur "
    "excepteur sint occaecat cupidatat non proident sunt culpa qui officia deserunt "
    "mollit anim id est laborum"
).split()


def tool_lorem(argv):
    count = max(1, to_int(take(argv, "Jumlah paragraf", default="1"), 1))
    for _ in range(count):
        sentences = []
        for _ in range(random.randint(3, 5)):
            n = random.choice([8, 12, 16])
            words = [random.choice(LOREM_WORDS) for _ in range(n)]
            sentences.append(" ".join(words).capitalize() + ".")
        print(" ".join(sentences))
        print()
    return 0


def tool_password(argv):
    length = max(4, to_int(take(argv, "Panjang", default="16"), 16))
    mode = take(argv, "Karakter (1=semua, 2=huruf+angka, 3=hex)", default="1")
    if mode.startswith("3"):
        pool = string.hexdigits.lower()
    elif mode.startswith("2"):
        pool = string.ascii_letters + string.digits
    else:
        pool = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{};:,.?"
    pwd = "".join(secrets.choice(pool) for _ in range(length))
    print(bold(pwd))
    return 0


def tool_uuid(argv):
    count = max(1, to_int(take(argv, "Jumlah", default="1"), 1))
    for _ in range(count):
        print(uuidlib.uuid4())
    return 0


def tool_timestamp(argv):
    raw = take(argv, "Unix timestamp / ISO date (Enter = sekarang)", required=False)
    if not raw:
        dt = datetime.now(timezone.utc)
    elif re.fullmatch(r"\d+(\.\d+)?", raw):
        dt = datetime.fromtimestamp(float(raw), tz=timezone.utc)
    else:
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            if dt.tzinfo is None:
                dt = dt.astimezone()
        except ValueError:
            err("Format tidak dikenal. Contoh: 1700000000 atau 2024-05-01T12:30:00")
            return 1
    utc = dt.astimezone(timezone.utc)
    print(f"{bold('Lokal')} : {dt.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}")
    print(f"{bold('UTC')}   : {utc.strftime('%Y-%m-%d %H:%M:%S')} UTC")
    print(f"{bold('ISO')}   : {utc.isoformat()}")
    print(f"{bold('Unix')}  : {int(utc.timestamp())}")
    return 0


def tool_qr(argv):
    data = take(argv, "Teks/URL untuk QR")
    out = expand(take(argv, "Simpan PNG sebagai", default="qrcode.png"))
    try:
        import qrcode  # type: ignore
    except ImportError:
        qrcode = None
    if qrcode is not None:
        qr = qrcode.QRCode(border=2)
        qr.add_data(data)
        qr.make(fit=True)
        try:
            qr.print_ascii(invert=True)
        except Exception:
            pass
        try:
            qr.make_image().save(out)
            ok(f"QR tersimpan: {out}")
        except Exception:
            warn("QR tampil di terminal, tapi PNG tidak bisa disimpan (butuh Pillow).")
            print(dim("  Install: pip install pillow"))
        return 0
    try:
        import segno  # type: ignore

        segno.make(data).save(out)
        ok(f"QR tersimpan: {out}")
        return 0
    except ImportError:
        err("Butuh modul qrcode (atau segno).")
        print(dim("  Install: pip install qrcode"))
        return 1


# ---------------------------------------------------------------------------
# Ekstra
# ---------------------------------------------------------------------------

def tool_ascii(argv):
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        err("Butuh Pillow.")
        print(dim("  Install: pip install pillow"))
        return 1
    src = expand(take(argv, "Path gambar"))
    if not _need_file(src):
        return 1
    width = max(10, to_int(take(argv, "Lebar karakter", default="80"), 80))
    try:
        img = Image.open(src).convert("L")
        w, h = img.size
        height = max(1, int((h / w) * width * 0.5))
        img = img.resize((width, height))
        chars = " .:-=+*#%@"
        px = img.load()
        for y in range(height):
            print("".join(chars[px[x, y] * (len(chars) - 1) // 255] for x in range(width)))
        return 0
    except Exception as exc:
        err(f"Gagal memproses gambar: {exc}")
        return 1


def tool_imgresize(argv):
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        err("Butuh Pillow.")
        print(dim("  Install: pip install pillow"))
        return 1
    src = expand(take(argv, "Path gambar"))
    if not _need_file(src):
        return 1
    width = to_int(take(argv, "Lebar px (0 = auto)", default="0"), 0)
    height = to_int(take(argv, "Tinggi px (0 = auto)", default="0"), 0)
    if not width and not height:
        err("Lebar/tinggi tidak boleh 0 semua.")
        return 1
    out = take(argv, "Simpan sebagai", default=str(out_path(src, Path(src).suffix, "_resized")))
    try:
        img = Image.open(src)
        w, h = img.size
        if width and not height:
            height = round(h * width / w)
        elif height and not width:
            width = round(w * height / h)
        img = img.resize((width, height))
        img.save(out)
        ok(f"Tersimpan: {out} ({width}x{height})")
        return 0
    except Exception as exc:
        err(f"Gagal resize: {exc}")
        return 1


def tool_clipboard(argv):
    if not have("termux-clipboard-set"):
        err("Butuh termux-api.")
        print(dim("  Install: pkg install termux-api  (+ app Termux:API)"))
        return 1
    text = take(argv, "Teks untuk disalin (Enter = lihat clipboard)", required=False)
    if text:
        subprocess.run(["termux-clipboard-set"], input=text.encode(), check=False)
        ok("Teks disalin ke clipboard.")
    else:
        out = subprocess.run(
            ["termux-clipboard-get"], capture_output=True, check=False
        ).stdout.decode(errors="replace")
        print(out or dim("(clipboard kosong)"))
    return 0


def tool_tts(argv):
    if not have("termux-tts-speak"):
        err("Butuh termux-api.")
        print(dim("  Install: pkg install termux-api  (+ app Termux:API)"))
        return 1
    text = take(argv, "Teks yang dibacakan")
    subprocess.run(["termux-tts-speak", text], check=False)
    ok("Sedang dibacakan...")
    return 0


def tool_weather(argv):
    city = take(argv, "Kota", default="Jakarta")
    url = f"https://wttr.in/{urllib.parse.quote(city)}?format=%l:+%c+%t+feels+%f,+humidity+%h,+wind+%w"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "curl/8.0"})
        data = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", "replace")
        print(data.strip())
        return 0
    except Exception as exc:
        err(f"Gagal ambil cuaca: {exc}")
        print(dim("  Cek koneksi internet atau nama kota."))
        return 1


def tool_netinfo(argv):
    host = socket.gethostname()
    print(f"{bold('Hostname')}  : {host}")
    try:
        print(f"{bold('IP lokal')}  : {socket.gethostbyname(host)}")
    except OSError:
        pass
    if have("ip"):
        try:
            route = subprocess.check_output(
                ["ip", "route", "get", "1.1.1.1"], stderr=subprocess.DEVNULL
            ).decode()
            match = re.search(r"src (\S+)", route)
            if match:
                print(f"{bold('IP aktif')}  : {match.group(1)}")
        except Exception:
            pass
    try:
        public = urllib.request.urlopen("https://api.ipify.org", timeout=10).read().decode()
        print(f"{bold('IP publik')} : {public}")
    except Exception:
        print(f"{bold('IP publik')} : {dim('(offline / tidak tersedia)')}")
    return 0


def tool_sysinfo(argv):
    print(bold("Sistem"))
    print(f"  OS      : {platform.system()} {platform.release()}")
    print(f"  Mesin   : {platform.machine()}")
    print(f"  Python  : {platform.python_version()}  ({sys.executable})")
    print(f"  CPU     : {os.cpu_count()} core")
    mem = Path("/proc/meminfo")
    if mem.exists():
        txt = mem.read_text()
        total = re.search(r"MemTotal:\s+(\d+)", txt)
        avail = re.search(r"MemAvailable:\s+(\d+)", txt)
        if total and avail:
            print(f"  RAM     : {int(avail.group(1)) / 1e6:.1f} / "
                  f"{int(total.group(1)) / 1e6:.1f} GB tersedia")
    try:
        usage = shutil.disk_usage(HOME)
        print(f"  Disk    : {usage.free / 1e9:.1f} GB bebas dari {usage.total / 1e9:.1f} GB")
    except OSError:
        pass
    print()
    print(bold("Tools"))
    for name in ("yt-dlp", "ffmpeg", "ffprobe", "termux-api", "git", "pip"):
        print(f"  {green('✔') if have(name) else red('✖')} {name}")
    print(bold("Modul Python"))
    for name in ("yt_dlp", "qrcode", "PIL"):
        print(f"  {green('✔') if has_module(name) else red('✖')} {name}")
    return 0


# ---------------------------------------------------------------------------
# Menu & dispatch
# ---------------------------------------------------------------------------

GROUPS = [
    ("Downloader", [
        ("yt-video", "YouTube - video (MP4)", tool_yt_video),
        ("yt-audio", "YouTube - audio (MP3)", tool_yt_audio),
        ("yt-playlist", "YouTube - playlist", tool_yt_playlist),
        ("tiktok", "TikTok - video", tool_tiktok),
        ("tiktok-audio", "TikTok - audio (MP3)", tool_tiktok_audio),
        ("instagram", "Instagram - video/foto", tool_instagram),
        ("facebook", "Facebook - video", tool_facebook),
        ("twitter", "Twitter/X - video", tool_twitter),
        ("download", "Downloader lain (URL apa saja)", tool_generic),
    ]),
    ("Media" + dim(" (butuh ffmpeg)"), [
        ("mp3", "Video → MP3", tool_mp3),
        ("gif", "Video → GIF", tool_gif),
        ("trim", "Potong video", tool_trim),
        ("compress", "Kompres video", tool_compress),
        ("mediainfo", "Info file media", tool_mediainfo),
    ]),
    ("File & Teks", [
        ("wget", "Download file dari URL", tool_wget),
        ("zip", "Zip file/folder", tool_zip),
        ("unzip", "Ekstrak zip", tool_unzip),
        ("hash", "Hash md5/sha1/sha256/sha512", tool_hash),
        ("base64", "Base64 encode/decode", tool_base64),
        ("urlcodec", "URL encode/decode", tool_urlcodec),
        ("textstats", "Statistik teks", tool_textstats),
        ("lorem", "Lorem ipsum generator", tool_lorem),
        ("password", "Password generator", tool_password),
        ("uuid", "UUID generator", tool_uuid),
        ("timestamp", "Timestamp converter", tool_timestamp),
        ("qr", "QR code generator", tool_qr),
    ]),
    ("Ekstra", [
        ("ascii", "Gambar → ASCII art", tool_ascii),
        ("imgresize", "Resize gambar", tool_imgresize),
        ("clipboard", "Clipboard (copy/paste)", tool_clipboard),
        ("tts", "Text to speech", tool_tts),
        ("weather", "Cuaca (wttr.in)", tool_weather),
        ("netinfo", "Info jaringan / IP", tool_netinfo),
        ("sysinfo", "Info sistem & dependensi", tool_sysinfo),
    ]),
]


def all_tools():
    items = []
    for group, entries in GROUPS:
        for tid, title, fn in entries:
            items.append((tid, title, fn, re.sub(r"\033\[[0-9;]*m", "", group)))
    return items


def banner():
    print(cyan(r"""
  ████████╗████████╗
  ╚══██╔══╝╚══██╔══╝""") + f"   {bold('TERMUX TOOLKIT')} {dim('v' + VERSION)}" + cyan(r"""
     ██║      ██║""")    + f"   {dim(str(len(all_tools())) + ' tools • Python • Termux')}" + cyan(r"""
     ██║      ██║
     ╚═╝      ╚═╝"""))
    print()


def menu():
    banner()
    index = {}
    number = 1
    for group, entries in GROUPS:
        rule(group)
        for tid, title, fn in entries:
            print(f"  {cyan(str(number).rjust(2))}. {title}")
            index[str(number)] = (title, fn)
            number += 1
        print()
    print(dim("  Ketik nomor tool, atau 'q' untuk keluar."))
    while True:
        try:
            choice = input(f"\n{bold('tt')} {dim('›')} ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSampai jumpa!")
            return 0
        if choice.lower() in ("q", "quit", "exit"):
            print("Sampai jumpa!")
            return 0
        if choice not in index:
            warn("Pilihan tidak dikenal. Ketik nomor tool atau 'q'.")
            continue
        title, fn = index[choice]
        print()
        rule(title)
        try:
            fn([])
        except KeyboardInterrupt:
            print("\n" + yellow("Dibatalkan."))
        except SystemExit:
            raise
        except Exception as exc:  # jangan biarkan satu tool mematikan menu
            err(f"Error: {exc}")
        print()
        try:
            input(dim("↩ Enter untuk kembali ke menu..."))
        except (EOFError, KeyboardInterrupt):
            print()
            return 0


def usage():
    prog = Path(sys.argv[0]).name
    print(f"""{bold('Termux Toolkit')} v{VERSION} - {len(all_tools())} tools dalam satu file.

{bold('Pemakaian')}
  python {prog}              menu interaktif
  python {prog} --list       daftar semua tool
  python {prog} <tool> ...   jalankan tool langsung

{bold('Contoh')}
  python {prog} yt-video "https://youtu.be/xxxx"
  python {prog} tiktok "https://vt.tiktok.com/xxxx"
  python {prog} yt-audio "https://youtu.be/xxxx" ~/Music
  python {prog} mp3 video.mp4
  python {prog} hash file.txt
  python {prog} password
  python {prog} qr "https://termux.dev"

Nomor menu juga bisa dipakai: python {prog} 1 "https://youtu.be/xxxx\"""")


def main():
    argv = sys.argv[1:]
    if not argv:
        return menu()
    if argv[0] in ("-h", "--help", "help"):
        usage()
        return 0
    if argv[0] in ("-l", "--list", "list"):
        for i, (tid, title, _fn, group) in enumerate(all_tools(), 1):
            print(f"{i:2}. {cyan(tid.ljust(13))} {title} {dim('· ' + group)}")
        return 0
    if argv[0] in ("-v", "--version"):
        print(f"Termux Toolkit {VERSION}")
        return 0

    key = argv.pop(0)
    tools = all_tools()
    selected = None
    if key.isdigit():
        idx = int(key)
        if 1 <= idx <= len(tools):
            selected = tools[idx - 1]
    else:
        for item in tools:
            if item[0] == key:
                selected = item
                break
    if selected is None:
        err(f"Tool '{key}' tidak ditemukan.")
        print(dim(f"  Lihat daftar: python {Path(sys.argv[0]).name} --list"))
        return 1
    try:
        result = selected[2](argv)
        return result if isinstance(result, int) else 0
    except KeyboardInterrupt:
        print("\nDibatalkan.")
        return 130
    except Exception as exc:
        err(f"Error: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
