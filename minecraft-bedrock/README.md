# Minecraft Bedrock Server di GitHub Actions + Pinggy

Server **Minecraft Bedrock Dedicated Server (BDS) 1.26.71.1** yang jalan di
GitHub-hosted runner (`ubuntu-latest`), lalu diekspos ke publik lewat
**Pinggy** dengan **dua tunnel sekaligus**:

- **TCP** → signaling NetherNet di port lokal `19132`. Alamat TCP publik
  inilah yang diisi pemain di Minecraft (`Address` + `Port`).
- **UDP** → gameplay di port lokal `19132`. Alamat UDP publiknya diiklankan
  otomatis oleh BDS lewat `server-public-ip` + `server-udp-ports` di
  `server.properties`, pemain tidak perlu mengisinya.

Kenapa Pinggy, bukan Ngrok: Ngrok hanya bisa TCP dan TCP endpoint free-plan
Ngrok menolak jalan tanpa verifikasi kartu (`ERR_NGROK_8013`). Pinggy
meneruskan TCP **dan** UDP, dan tunnel gratisnya tidak butuh kartu/akun.

File utamanya: `.github/workflows/minecraft-bedrock.yml` di root repo.
Folder ini hanya berisi panduan — workflow-nya tidak akan terbaca GitHub
kalau tidak berada di `.github/workflows/`.

## Cara pakai

1. Push repo ini ke GitHub (workflow harus ada di `.github/workflows/minecraft-bedrock.yml`).
2. Buka tab **Actions** → **Minecraft Bedrock Server** → **Run workflow**.
3. Isi form-nya:
   - `pinggy_token` — **opsional, kosongkan saja** untuk tunnel gratis
     ephemeral Pinggy (tanpa akun). Isi token hanya kalau kamu pakai
     Pinggy Pro (misalnya untuk port cadangan/reserved).
   - `bedrock_version` — default `1.26.71.1`, biarkan saja kecuali mau ganti versi.
   - `server_name`, `gamemode`, `difficulty`, `max_players` — sesuai selera.
   - `online_mode` — biarkan `true` (auth Xbox Live).
   - `allow_cheats` — `true` kalau mau commands/cheats aktif.
   - `allow_list` — default `false`. Kalau `true`, hanya pemain yang ada di
     `allowlist.json` yang bisa join (file-nya ada di artifact run).
   - `level_name` / `level_seed` — world baru dibuat di setiap run.
   - `duration_hours` — durasi main server dalam jam, boleh desimal (mis. `5.5`), maksimal 5.5 jam. Server stop otomatis & graceful di akhir durasi.
4. Tunggu sampai step **"Jalankan server + Pinggy TCP sampai durasi habis"**
   mencetak address server. Address publik juga muncul di **Run summary**,
   formatnya:

   ```
   SERVER ADDRESS : xyz123.a.pinggy.link
   SERVER PORT    : 40527
   ```

5. Join dari Minecraft Bedrock **versi 1.26.71.1** (versi client harus sama
   dengan versi server): **Play → Servers → Add Server**, lalu:
   - Address: `xyz123.a.pinggy.link` (host dari Run summary)
   - Port: `40527` (angka port dari Run summary)
   - Server Name: bebas

## Hal penting yang harus tahu

### 1. Kenapa ada dua tunnel (TCP + UDP)

BDS 1.26.71.1 memakai transport **NetherNet**:

- **TCP 19132** — signaling handshake. Pemain menghubungi alamat ini dulu.
- **UDP 19132** — gameplay. Setelah signaling, BDS memberi tahu client
  alamat UDP publik yang harus dipakai, diambil dari `server-public-ip`
  dan `server-udp-ports` di `server.properties`.

Workflow menyiapkan keduanya: tunnel UDP Pinggy dibuat **sebelum** BDS
dijalankan, IP publik UDP hasil resolve DNS ditulis ke `server-public-ip`,
dan `server-udp-ports=<port publik UDP>:19132` — persis seperti contoh di
file `server.properties` bawaan BDS 1.26.71.1 untuk server di balik NAT/tunnel.
Tanpa ini, pemain biasanya melihat servernya ada tapi gagal join (error
"Door"). Tunnel UDP inilah yang tidak bisa dilakukan Ngrok (TCP-only).

### 2. Alamat publik berubah setiap run

Tunnel gratis Pinggy bersifat ephemeral: host/port publik dialokasikan ulang
di setiap koneksi. Jadi:

- Address & port join **selalu dari Run summary run yang sedang berjalan**,
  jangan pakai catatan run sebelumnya.
- Domain gratis `*.ngrok-free.dev` milik akun Ngrok tidak dipakai di sini —
  domain itu hanya untuk endpoint HTTP/HTTPS Ngrok, bukan alamat TCP server
  Minecraft.
- Kalau punya token Pinggy Pro, tunnel bisa dibuat lebih tetap, tapi tetap
  perlu trigger run baru tiap sesi main (runner GitHub mati setelah run).
- **Batas penting tunnel gratis: 60 menit.** Menurut dokumentasi Pinggy,
  tunnel free-plan putus setelah 60 menit (reconnect akan mendapat alamat
  baru). Jadi dengan tunnel gratis, sesi yang benar-benar bisa dimainkan
  maksimal ±60 menit per run — lebih pendek dari batas job 6 jam. Lewat
  itu, address/port lama tidak berlaku lagi. Untuk sesi lebih panjang
  tanpa putus, perlu token Pinggy Pro (limit waktu hilang) diisi lewat
  `pinggy_token`, atau jalankan run baru tiap sesi.

### 3. Durasi, biaya menit, dan world

- Job GitHub-hosted maksimal **6 jam** (`timeout-minutes: 360` di workflow — itu batas atas runner, tidak bisa dilewati). Waktu main server dimaksimalkan **5.5 jam** supaya sisa waktu job masih cukup untuk download/setup di awal dan graceful stop + upload artifact di akhir. Kalau server dipaksa jalan penuh 6 jam, job akan dibunuh di menit 360 sebelum sempat upload.
- Repo publik: menit Actions gratis tanpa batas wajar. Repo private:
  kuota menit free-plan terbatas (2000 menit/bulan) — 5.5 jam = 330 menit per run.
- Runner dimatikan setelah run selesai, jadi **world tidak otomatis ada di run
  berikutnya**. Di akhir run yang normal, world disimpan sebagai artifact
  `bedrock-world-<run_id>` (tab run → Artifacts, berlaku 7 hari). Download &
  extract `worlds/` dari situ kalau mau lanjut main dari world yang sama
  secara manual.
- Jangan *Cancel workflow* di tengah main kalau bisa dihindari: cancel
  membunuh proses server, world bisa belum kesimpan sempurna. Biarkan durasi
  habis agar server stop graceful (`stop` dikirim otomatis).

### 4. Token Pinggy (opsional)

Tanpa token pun tunnel gratis jalan. Kalau kamu isi `pinggy_token`:
perlakukan sebagai rahasia, jangan commit ke repo. Nilai input
*workflow_dispatch* bisa terlihat oleh orang yang punya akses melihat run
di repo publik, jadi pertimbangkan repo **private** atau risiko ini.

### 5. Platform yang bisa join by-address

Add Server via IP/port hanya bisa dari Android, iOS, Windows, dll.
Xbox/PlayStation/Switch tidak bisa join server custom lewat address.

## Troubleshooting

- **Alamat publik tidak ditemukan**: artifact run berisi `pinggy-udp.out`,
  `pinggy-tcp.out`, dan `pinggy-ps.txt` — lihat di situ output mentah CLI
  Pinggy saat tunnel dibuat.
- **Pemain melihat server tapi gagal join**: biasanya jalur UDP yang belum
  benar. Pastikan run memakai workflow versi ini (yang mengisi
  `server-public-ip` + `server-udp-ports` dari tunnel UDP Pinggy), dan
  pemain masuk lewat address/port TCP dari Run summary run yang sama.
- **Server gagal start**: log BDS ada di artifact (`bedrock/server.log`),
  50 baris terakhirnya juga tercetak di akhir step server.

## Yang di-generate workflow

- Server di-download dari URL resmi Mojang:
  `https://www.minecraft.net/bedrockdedicatedserver/bin-linux/bedrock-server-1.26.71.1.zip`
  (download pakai HTTP/1.1 + IPv4 + User-Agent browser — CDN Mojang me-reset
  HTTP/2 dan jalur IPv6-nya hang di 0 byte dari runner).
- Pinggy CLI standalone v0.7.1 di-download dari GitHub releases Pinggy dan
  diverifikasi checksum SHA256-nya.
- Tunnel UDP Pinggy dibuat dulu; IP publiknya (hasil resolve host tunnel) dan
  port publiknya ditulis ke `bedrock/server.properties` sebagai
  `server-public-ip` / `server-udp-ports=<port>:19132`.
- Tunnel TCP Pinggy meneruskan port lokal `19132` yang sama untuk signaling;
  address/port publik TCP inilah yang dicetak sebagai alamat join pemain.
- Di akhir run: artifact berisi `worlds/`, `server.properties`, `server.log`,
  `allowlist.json`, `permissions.json`, `keys/`, `pinggy-udp.out`,
  `pinggy-tcp.out`, `pinggy-ps.txt`, `pinggy-udp-address.txt`,
  `pinggy-tcp-address.txt`.
