# RHF Termux Manager

RHF Termux Manager adalah dashboard Flask untuk mengatur metadata aplikasi, memantau perangkat, membangun APK dari template proyek sendiri, dan memverifikasi pembayaran SOL. Dashboard dapat dibuka dari perangkat Termux atau komputer lain di jaringan lokal.

Proyek ini tidak memasang kode ke aplikasi lain, tidak mengunci perangkat, dan tidak menghapus data pengguna. Builder hanya menjalankan Gradle pada folder `android_app/` milik repository ini.

## Struktur folder

```text
rhf-termux-manager/
├── app/                 # Factory Flask, config, route API
├── services/            # Storage, device status, Solana verifier, APK builder
├── templates/           # HTML dashboard
├── static/              # CSS dan JavaScript
├── android_app/         # Template Android milik proyek ini
├── data/                # Settings, log, dan hasil build lokal
├── tests/               # Smoke test
├── .env.example
├── requirements.txt
├── run.py
└── start.sh
```

## Instalasi di Termux

Pasang paket dasar:

```bash
pkg update
pkg install python git gradle openjdk-17
```

Android SDK diperlukan jika ingin menekan tombol **Build APK**. Pasang Android SDK command-line tools sesuai perangkat Termux Anda, lalu pastikan `ANDROID_HOME` dan `sdkmanager` tersedia.

Clone repository dan jalankan:

```bash
git clone https://github.com/RHF101/rhf-termux-manager.git
cd rhf-termux-manager
cp .env.example .env
nano .env
chmod +x start.sh
./start.sh
```

Dashboard berjalan pada `http://127.0.0.1:5000`. Untuk akses dari perangkat lain di Wi-Fi yang sama, buka alamat IP Termux, misalnya `http://192.168.1.20:5000`.

## Konfigurasi pembayaran

Nilai default sudah disetel ke `0.1335 SOL` dan wallet penerima yang diberikan. RPC dapat diganti melalui `.env`:

```env
SOLANA_RPC_URL=https://api.mainnet-beta.solana.com
SOLANA_RECIPIENT=CBbJwerUmoQUdf1NVLQpPLHH5ELwQp61oiCE4ni1xRDW
SOL_PRICE_SOL=0.1335
```

Dashboard menerima signature transaksi. Verifier memanggil `getTransaction` dengan commitment `confirmed`, menolak transaksi yang memiliki error, memastikan wallet penerima ada di account keys, lalu menghitung kenaikan saldo wallet dalam lamports. Status yang dikembalikan adalah `Pending`, `Confirmed`, atau `Failed`.

Untuk produksi, gunakan RPC berbayar atau self-hosted, simpan log di database, tambahkan autentikasi admin, dan gunakan HTTPS atau reverse proxy. Jangan menaruh private key wallet di repository atau di `.env` server ini karena server hanya memverifikasi transaksi.

## Kustomisasi aplikasi dan ikon

Ubah nama aplikasi dan ukuran file dari dashboard. Upload PNG/JPG berukuran 48–2048 px. File akan dikonversi ke PNG dan disalin ke `android_app/app/src/main/res/drawable/app_icon.png`; hanya template APK proyek ini yang berubah.

Template APK adalah aplikasi Android sederhana. Build debug membutuhkan Gradle dan Android SDK:

```bash
cd android_app
gradle assembleDebug
```

Hasil build berada di `android_app/app/build/outputs/apk/debug/app-debug.apk`. Dashboard menyalinnya ke `data/builds/` dengan nama aplikasi yang sudah dibersihkan dari karakter berbahaya.

## Menjalankan tes

```bash
python -m pip install -r requirements.txt
pytest -q
```

## Upload ke GitHub RHF101

Buat repository kosong bernama `rhf-termux-manager`, lalu jalankan dari folder proyek:

```bash
git init
git branch -M main
git add .
git commit -m "Initial RHF Termux Manager"
git remote add origin https://github.com/RHF101/rhf-termux-manager.git
git push -u origin main
```

Jika GitHub CLI sudah tertaut di Termux, repository dapat dibuat dengan:

```bash
gh repo create RHF101/rhf-termux-manager --public --source=. --remote=origin --push
```

Sebelum push, periksa bahwa `.env`, `data/*.json`, dan hasil APK tidak ikut ter-commit. File-file tersebut sudah masuk `.gitignore`.

## API ringkas

- `GET /api/status` — status perangkat, setting, dan aktivitas.
- `POST /api/settings` — simpan `app_name`, `file_size`, `file_size_unit`.
- `POST /api/icon` — upload field multipart `icon`.
- `POST /api/build-apk` — build template APK dengan body JSON `{"app_name":"Nama"}`.
- `POST /api/payment/verify` — verifikasi body JSON `{"signature":"..."}`.
