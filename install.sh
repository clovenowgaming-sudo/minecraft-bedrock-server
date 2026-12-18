#!/data/data/com.termux/files/usr/bin/bash
# Installer Termux Toolkit
# Pemakaian: bash install.sh
set -e

DIR="$HOME/termux-toolkit"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "[*] Update & upgrade paket Termux..."
pkg update -y || true
DEBIAN_FRONTEND=noninteractive pkg upgrade -y -o Dpkg::Options::="--force-confold" || true

echo "[*] Install python, ffmpeg & pillow..."
pkg install -y python ffmpeg
pkg install -y python-pillow || pip install --upgrade pillow || true

echo "[*] Install modul Python..."
pip install --upgrade yt-dlp qrcode \
  || pip install --upgrade --break-system-packages yt-dlp qrcode

echo "[*] Salin toolkit ke $DIR ..."
mkdir -p "$DIR"
cp "$SCRIPT_DIR/toolkit.py" "$DIR/toolkit.py"

echo "[*] Buat perintah 'tt' ..."
cat > "$PREFIX/bin/tt" <<EOF
#!/data/data/com.termux/files/usr/bin/bash
exec python "$DIR/toolkit.py" "\$@"
EOF
chmod +x "$PREFIX/bin/tt"

echo
echo "[✔] Selesai! Jalankan:  tt"
echo "    (opsional) pkg install termux-api + app Termux:API untuk clipboard/TTS."
