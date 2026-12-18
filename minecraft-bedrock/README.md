# Minecraft Bedrock Server di GitHub Actions + Ngrok

Server **Minecraft Bedrock Dedicated Server (BDS) 1.26.71.1** yang jalan di
GitHub-hosted runner (`ubuntu-latest`), lalu diekspos ke publik lewat
**Ngrok TCP** di port `19132`.

File utamanya: `.github/workflows/minecraft-bedrock.yml` di root repo.
Folder ini hanya berisi panduan — workflow-nya tidak akan terbaca GitHub
kalau tidak berada di `.github/workflows/`.

## Cara pakai

1. Push repo ini ke GitHub (workflow harus ada di `.github/workflows/minecraft-bedrock.yml`).
2. Buka tab **Actions** → **Minecraft Bedrock Server** → **Run workflow**.
3. Isi form-nya:
   - `ngrok_authtoken` — **wajib**, paste authtoken Ngrok kamu di sini.
     Token **tidak** ditulis di file workflow/repo.
   - `bedrock_version` — default `1.26.71.1`, biarkan saja kecuali mau ganti versi.
   - `server_name`, `gamemode`, `difficulty`, `max_players` — sesuai selera.
   - `online_mode` — biarkan `true` (auth Xbox Live).
   - `allow_cheats` — `true` kalau mau commands/cheats aktif.
   - `allow_list` — default `false`. Kalau `true`, hanya pemain yang ada di
     `allowlist.json` yang bisa join (file-nya ada di artifact run).
   - `level_name` / `level_seed` — world baru dibuat di setiap run.
   - `ngrok_region` — default `ap` (Singapore, paling dekat dari Indonesia).
   - `duration_hours` — durasi main server dalam jam, boleh desimal (mis. `5.5`), maksimal 5.5 jam. Server stop otomatis & graceful di akhir durasi.
4. Tunggu sampai step **"Jalankan server + Ngrok sampai durasi habis"** jalan.
   Address publik akan muncul di log step itu dan di **Run summary**, formatnya:

   ```
   SERVER ADDRESS : 0.tcp.ap.ngrok.io
   SERVER PORT    : 12345
   ```

5. Join dari Minecraft Bedrock **versi 1.26.71.1** (versi client harus sama dengan versi server):
   **Play → Servers → Add Server**, lalu:
   - Address: `0.tcp.ap.ngrok.io` (bagian sebelum `:`)
   - Port: `12345` (angka setelah `:`)
   - Server Name: bebas

## Hal penting yang harus tahu

### 1. Keterbatasan Ngrok: hanya TCP, Bedrock 1.26.71.1 juga butuh UDP

BDS 1.26.71.1 memakai transport **NetherNet** (default Mojang sejak 26.50):

- **TCP 19132** — signaling handshake (HTTP). Ini yang diteruskan Ngrok.
- **UDP 19132** — gameplay. Ngrok **tidak bisa meneruskan UDP sama sekali**
  (endpoint Ngrok hanya HTTP/HTTPS/TCP/TLS).

Artinya: Ngrok TCP di workflow ini membuka jalur signaling-nya, tapi traffic
gameplay UDP tidak lewat Ngrok. Pemain bisa melihat server-nya ada, lalu
kemungkinan gagal join di tahap berikutnya (sering muncul error **"Door"**).
Ini keterbatasan Ngrok, bukan bug di workflow.

Kalau tujuannya benar-benar bisa dimainkan teman dari luar:

- Pakai tunnel yang mendukung UDP+TCP untuk Bedrock, misalnya **playit.gg**
  (preset *Minecraft Bedrock*, gratis), atau
- VPS/server biasa dengan port **TCP+UDP 19132** terbuka.

Workflow ini tetap disiapkan persis seperti yang diminta (Ngrok + authtoken
via input workflow), jadi silakan dicoba — tapi jangan kaget kalau join-nya
mentok di UDP.

### 2. Authtoken: jangan commit, dan anggap yang lama sudah bocor

- Authtoken hanya diminta lewat input *Run workflow* (`ngrok_authtoken`),
  tidak ada di kode mana pun, dan di-mask di log (`::add-mask::`).
- Nilai input *workflow_dispatch* bisa terlihat oleh orang yang punya akses
  melihat run di repo publik. Pertimbangkan repo **private**, atau pindahkan
  token ke **Settings → Secrets and variables → Actions** sebagai secret.
- Token yang pernah ditempel di chat/komentar publik sebaiknya
  **di-generate ulang** di https://dashboard.ngrok.com/get-started/your-authtoken
  lalu pakai token baru itu saat Run workflow.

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

### 4. Syarat Ngrok free-plan

TCP endpoint di free-plan Ngrok sekarang mensyaratkan akun terverifikasi
kartu (tidak ditarik biaya) — tanpa itu tunnel TCP akan ditolak Ngrok
dengan error **`ERR_NGROK_8013`**. Tambahkan kartu di
https://dashboard.ngrok.com/settings#id-verification (tidak ditarik biaya).
Address/port dari free-plan juga acak setiap run, dan ada batas bandwidth.

### 5. Platform yang bisa join by-address

Add Server via IP/port hanya bisa dari Android, iOS, Windows, dll.
Xbox/PlayStation/Switch tidak bisa join server custom lewat address.

## Yang di-generate workflow

- Server di-download dari URL resmi Mojang:
  `https://www.minecraft.net/bedrockdedicatedserver/bin-linux/bedrock-server-1.26.71.1.zip`
  (download pakai HTTP/1.1 + IPv4 + User-Agent browser — CDN Mojang me-reset
  HTTP/2 dan jalur IPv6-nya hang di 0 byte dari runner).
- `bedrock/server.properties` dibuat dari input workflow
  (`transport=nethernet`, `server-port=19132`, `server-udp-ports=19132`).
- Ngrok agent v3 di-download dari `bin.ngrok.com`, dijalankan sebagai
  `ngrok tcp --region <region> 19132`.
- Di akhir run: artifact berisi `worlds/`, `server.properties`, `server.log`,
  `allowlist.json`, `permissions.json`, `keys/`, `ngrok.log`, `ngrok-address.txt`.
