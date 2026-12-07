# Kocokin — Aplikasi Arisan Kelompok PBO (Flask + PostgreSQL + OOP)

Aplikasi web manajemen arisan keluarga yang dibangun dari kode OOP
Kelompok PBO. Setiap kelas domain tetap berada di file terpisah,
kemudian diintegrasikan dengan **Flask** sebagai controller dan
**PostgreSQL** sebagai penyimpanan data.

> Proyek ini adalah versi web dari folder `kelompok PBO`, dengan pola
> yang sama seperti proyek `kocokin`, tetapi struktur OOP-nya
> dipertahankan: satu kelas utama per file.

---

## 1. Ringkasan Fitur

- Login dan registrasi pengguna (password di-hash).
- Menampilkan ringkasan arisan: putaran, iuran, total pot, saldo kas.
- Menambah anggota (dengan validasi nama, umur, dan duplikasi).
- Mencatat setoran anggota per putaran.
- Menjalankan undian dengan dua strategi:
  - **Acak** (`undian_acak`)
  - **Urutan tetap / ID terkecil** (`undian_urutan_tetap`)
- Menampilkan pemenang dan nominal pencairan.
- Laporan seluruh transaksi setoran dan pencairan.
- Reset data demo (akun login tetap disimpan).
- API JSON dan halaman web responsif.
- Data tersimpan permanen di PostgreSQL.

---

## 2. Arsitektur

Aplikasi memakai pemisahan tanggung jawab (layered architecture) di atas
pola MVC:

```text
Browser
   │
   ▼
Flask Controller  (app.py, api/app.py)
   │
   ▼
Service           (service/arisan_service.py)
   │
   ▼
Domain OOP        (arisan.py, anggota.py, pengurus.py, dst.)
   │
   ▼
Repository        (repository/*.py)
   │
   ▼
PostgreSQL        (database/skema.sql)
```

- **Model / Domain OOP** — aturan bisnis, validasi, inheritance,
  abstraction, polymorphism, dan exception.
- **Repository** — seluruh SQL (`SELECT`, `INSERT`, `UPDATE`).
- **Service** — memuat objek domain dari database, menjalankan use case,
  lalu menyimpan perubahan dalam satu transaksi.
- **Controller** — Flask route untuk halaman HTML dan JSON API.
- **View** — template Jinja2 dan JavaScript/CSS.

### Alur satu request

```mermaid
sequenceDiagram
    participant B as Browser
    participant F as Flask
    participant S as ArisanService
    participant R as Repository
    participant D as PostgreSQL

    B->>F: POST /api/setoran/1
    F->>S: catat_setoran(1)
    S->>R: muat pengurus, arisan, anggota, transaksi
    R->>D: SELECT ...
    D-->>R: rows
    R-->>S: data
    S->>S: arisan.terima_setoran(1)
    S->>R: simpan setoran
    R->>D: INSERT INTO setoran ...
    S-->>F: state terbaru
    F-->>B: JSON { ok, data }
```

---

## 3. Struktur Folder

```text
kelompok PBO/
├── app.py                         # Entry point Flask + route login/register
├── config.py                      # Konfigurasi Flask & PostgreSQL
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── README.md
│
├── Dockerfile                     # Image produksi
├── docker-compose.yml             # Web + PostgreSQL lokal
├── Procfile                       # Platform berbasis Procfile
├── render.yaml                    # Blueprint Render
├── runtime.txt                    # Versi Python untuk platform PaaS
├── start.sh                       # Init DB + Gunicorn
│
├── api/
│   └── app.py                     # Blueprint JSON API (/api/*)
│
├── database/
│   ├── connection.py              # Context manager koneksi PostgreSQL
│   ├── init_db.py                 # Inisialisasi skema + seed
│   ├── seed.py                    # Data awal / reset
│   └── skema.sql                  # DDL idempotent
│
├── repository/
│   ├── anggota_repository.py
│   ├── arisan_repository.py
│   ├── pencairan_repository.py
│   ├── pengguna_repository.py
│   ├── pengurus_repository.py
│   └── setoran_repository.py
│
├── service/
│   └── arisan_service.py          # Orkestrasi domain + database
│
├── templates/
│   ├── index.html                 # Halaman utama (Beranda/Undian/Laporan)
│   ├── login.html
│   └── register.html
│
├── static/
│   ├── app.js                     # Fetch API + render UI
│   └── style.css
│
├── tests/
│   └── test_domain.py             # Unit test aturan bisnis OOP
│
├── orang.py                       # Model OOP (satu kelas utama per file)
├── anggota.py
├── pengurus.py
├── pengelolaan.py
├── transaksi.py
├── setoran.py
├── pencairan.py
├── undian.py
├── arisan.py
├── exception.py
├── main.py                        # Mode CLI lama (tetap dipertahankan)
└── arisan_database.sql            # Dump PostgreSQL yang diberikan
```

---

## 4. Peta OOP

| File | Kelas | Konsep OOP |
|------|-------|------------|
| `orang.py` | `orang` | Encapsulation, property getter/setter |
| `anggota.py` | `anggota` | Inheritance dari `orang`, komposisi riwayat setoran |
| `pengelolaan.py` | `pengelolaan` | Abstract class / interface |
| `pengurus.py` | `pengurus` | Multiple inheritance (`orang`, `pengelolaan`), composition |
| `transaksi.py` | `transaksi` | Abstract base class, polymorphism |
| `setoran.py` | `setoran` | Inheritance dari `transaksi` |
| `pencairan.py` | `pencairan` | Inheritance dari `transaksi` |
| `undian.py` | `undian`, `undian_acak`, `undian_urutan_tetap` | Abstract class + Strategy Pattern |
| `arisan.py` | `arisan` | Aggregate root, business rules, composition |
| `exception.py` | `ArisanError` dan turunannya | Exception hierarchy |

```mermaid
classDiagram
    class orang {
        -_nama
        -_umur
        +nama
        +umur
        +info()
    }

    class pengelolaan {
        <<abstract>>
        +kelola(anggota)
        +daftar_anggota()
    }

    class pengurus {
        -_id
        -_jabatan
        -_anggota_dikelola
        +jabatan
        +kelola(anggota)
        +daftar_anggota()
        +cari_anggota(id)
        +info()
    }

    class anggota {
        -_id
        -_sudah_menang
        -_riwayat_setoran
        +id
        +sudah_menang
        +tandai_menang()
        +catat_setoran(setoran)
        +sudah_setor(putaran)
        +total_setoran()
        +info()
    }

    class transaksi {
        <<abstract>>
        -_id
        -_anggota
        -_jumlah
        -_tanggal
        +jenis()
        +info()
    }

    class setoran {
        -_putaran
        +putaran
        +jenis()
        +info()
    }

    class pencairan {
        -_putaran
        +putaran
        +jenis()
        +info()
    }

    class undian {
        <<abstract>>
        +pilih_pemenang(kandidat)
    }

    class undian_acak {
        +pilih_pemenang(kandidat)
    }

    class undian_urutan_tetap {
        +pilih_pemenang(kandidat)
    }

    class arisan {
        -_nama
        -_iuran
        -_putaran_sekarang
        -_pengurus
        -_strategi_undian
        -_daftar_setoran
        -_daftar_pencairan
        +tambah_anggota(nama, umur)
        +terima_setoran(id)
        +undi_pemenang()
        +cek_lunas()
        +selesai()
        +info()
    }

    orang <|-- anggota
    orang <|-- pengurus
    pengelolaan <|.. pengurus
    transaksi <|-- setoran
    transaksi <|-- pencairan
    undian <|-- undian_acak
    undian <|-- undian_urutan_tetap
    arisan o-- pengurus
    arisan o-- setoran
    arisan o-- pencairan
    arisan --> undian
    pengurus o-- anggota
```

---

## 5. Skema Database

```
pengurus (1) ──── (N) arisan
anggota  (1) ──── (N) setoran
anggota  (1) ──── (N) pencairan
pengguna (berdiri sendiri, untuk login)
```

```mermaid
erDiagram
    PENGURUS ||--o{ ARISAN : "memiliki"
    ANGGOTA ||--o{ SETORAN : "melakukan"
    ANGGOTA ||--o{ PENCAIRAN : "menerima"

    PENGURUS {
        int id PK
        text nama
        smallint umur
        varchar jabatan
    }
    ANGGOTA {
        int id_anggota PK
        text nama_anggota
        smallint umur_anggota
        boolean sudah_menang
        timestamptz dibuat_pada
    }
    ARISAN {
        smallint id_arisan PK
        text nama_arisan
        bigint iuran
        int putaran_sekarang
        int pengurus_id FK
    }
    SETORAN {
        int id_setoran PK
        int id_anggota FK
        bigint jumlah
        int putaran
        date tanggal
    }
    PENCAIRAN {
        int id_pencairan PK
        int id_anggota FK
        bigint jumlah
        int putaran
        date tanggal
    }
    PENGGUNA {
        int id_pengguna PK
        text username
        text password
        timestamptz dibuat_pada
    }
```

Catatan penting:

- Tabel `arisan` bersifat **singleton** (`id_arisan = 1`), sesuai dump.
- `pencairan.id_anggota` diberi foreign key pada skema aplikasi
  (`fk_pencairan_anggota`) karena dump awal belum memilikinya.
- Ditambahkan unique index `unq_username_pengguna` agar registrasi tidak
  menghasilkan username ganda.
- Nama anggota unik secara case-insensitive melalui
  `unq_nama_anggota` (sudah ada pada dump).

---

## 6. Cara Menjalankan

### 6.1 Prasyarat

- Python 3.10+ (diuji pada Python 3.15).
- PostgreSQL 14+ (diuji pada PostgreSQL 18.6).
- `pip`.
- Service PostgreSQL harus berjalan. Di Arch/Omarchy biasanya:

  ```bash
  sudo systemctl start postgresql
  ```

  Cek dengan `pg_isready`.

### 6.2 Masuk ke folder proyek

```bash
cd "kelompok PBO"
```

### 6.3 Buat virtual environment dan install dependency

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 6.4 Siapkan database

Ada dua pilihan.

#### Opsi A — biarkan aplikasi membuat database & skema (paling mudah)

Pastikan server PostgreSQL berjalan, lalu:

```bash
python -m database.init_db
```

Perintah ini akan:

1. Membuat database `arisan_pbo` jika belum ada (selama user PostgreSQL
   punya izin `CREATEDB`).
2. Menjalankan `database/skema.sql`.
3. Mengisi pengurus, arisan, akun demo, dan anggota contoh.

#### Opsi B — import dump yang diberikan

```bash
createdb arisan_pbo
psql -d arisan_pbo -f arisan_database.sql
python -m database.init_db
```

`init_db` tetap dijalankan setelah import untuk menambahkan index/FK
tambahan dan mengisi data awal. File dump memakai meta-command
`\restrict`/`\unrestrict` dari PostgreSQL 18; jika memakai psql lama,
hapus dua baris tersebut atau gunakan psql 18.

> Dump menyebut owner `abibul`. Jika user PostgreSQL Anda berbeda,
> ganti baris `OWNER TO abibul` atau import sebagai user tersebut.

### 6.5 Konfigurasi

Salin contoh konfigurasi:

```bash
cp .env.example .env
```

Sesuaikan isi `.env`:

```dotenv
SECRET_KEY=...
FLASK_DEBUG=1

PGHOST=localhost
PGPORT=5432
PGDATABASE=arisan_pbo
PGUSER=...
PGPASSWORD=...
```

Jika lebih nyaman memakai satu URL:

```dotenv
DATABASE_URL=postgresql://abibul:password@localhost:5432/arisan_pbo
```

`DATABASE_URL` akan menimpa konfigurasi `PG*`.

### 6.6 Jalankan aplikasi

```bash
python app.py
```

Buka:

```text
http://127.0.0.1:5001
```

Login demo:

```text
Username : ani
Password : 12345
```

Atau gunakan halaman **Daftar** untuk membuat akun baru.

### 6.7 Alternatif Flask CLI

```bash
flask --app app init-db
flask --app app run --port 5001
```

---

## 7. API

Semua endpoint (kecuali health check) membutuhkan session login.
Format respons:

```json
{ "ok": true, "data": { } }
```

atau

```json
{ "ok": false, "error": "pesan kesalahan" }
```

| Method | Endpoint | Body | Keterangan |
|--------|----------|------|------------|
| `GET` | `/health` | — | Health check singkat untuk platform deploy (tanpa login) |
| `GET` | `/api/health` | — | Cek koneksi database (tanpa login) |
| `GET` | `/api/state` | — | State lengkap arisan untuk UI |
| `POST` | `/api/anggota` | `{"nama": "Rina", "umur": 25}` | Tambah anggota |
| `POST` | `/api/setoran/<id_anggota>` | `{"tanggal": "2026-12-07"}` (opsional) | Catat setoran |
| `POST` | `/api/undian` | `{"metode": "acak"}` atau `{"metode": "urutan_tetap"}` | Jalankan undian |
| `POST` | `/api/reset` | — | Reset data demo |

Contoh dengan `curl`:

```bash
# login dan simpan cookie
curl -c cookies.txt -d "username=ani&password=12345" \
  http://127.0.0.1:5001/login

# lihat state
curl -b cookies.txt http://127.0.0.1:5001/api/state

# tambah anggota
curl -b cookies.txt -H "Content-Type: application/json" \
  -d '{"nama":"Rina","umur":25}' \
  http://127.0.0.1:5001/api/anggota

# catat setoran anggota ID 1
curl -b cookies.txt -X POST \
  http://127.0.0.1:5001/api/setoran/1

# jalankan undian
curl -b cookies.txt -H "Content-Type: application/json" \
  -d '{"metode":"urutan_tetap"}' \
  http://127.0.0.1:5001/api/undian
```

Field penting pada `/api/state`:

```json
{
  "nama_arisan": "Arisan Keluarga",
  "pengurus_nama": "Ani",
  "jabatan": "Ketua",
  "putaran_sekarang": 1,
  "total_putaran": 5,
  "iuran": 100000,
  "total_pot": 500000,
  "belum_setor": ["Budi", "Sari"],
  "kandidat": ["Budi", "Sari", "Dewi"],
  "pemenang_terakhir": null,
  "pencairan_terakhir": null,
  "selesai": false,
  "lunas": false,
  "anggota": [
    {
      "id": 1,
      "nama": "Budi",
      "umur": 20,
      "sudah_menang": false,
      "setor_putaran_ini": false,
      "total_setoran": 0
    }
  ],
  "transaksi": [],
  "rekap": {
    "total_setoran": 0,
    "total_pencairan": 0,
    "saldo": 0,
    "jumlah_pemenang": 0,
    "jumlah_anggota": 5
  }
}
```

---

## 8. Aturan Bisnis

1. Nama orang/anggota tidak boleh kosong dan umur harus bilangan bulat > 0.
2. Nama anggota unik tanpa memperhatikan huruf besar/kecil.
3. Anggota hanya bisa ditambah **sebelum** ada transaksi setoran/pencairan.
4. Satu anggota hanya boleh setor **sekali per putaran**.
5. Undian hanya boleh dijalankan jika **semua anggota sudah setor**
   pada putaran tersebut.
6. Anggota yang sudah menang tidak bisa menjadi kandidat lagi.
7. Nominal pencairan = `iuran × jumlah anggota`.
8. Putaran bertambah hanya jika masih ada anggota yang belum menang.
9. Jika semua anggota sudah menang, arisan dinyatakan **selesai**.
10. Reset data demo tidak menghapus akun pengguna.

---

## 9. Testing

Unit test domain tidak membutuhkan database:

```bash
python -m unittest discover -s tests -t . -v
```

Yang diuji antara lain:

- validasi nama/umur,
- ID anggota otomatis dan restore ID dari database,
- riwayat setoran dan total setoran,
- duplikasi anggota,
- setoran ganda,
- undian sebelum lunas,
- alur undian sampai selesai,
- strategi urutan tetap.

Untuk pengujian end-to-end dengan database, jalankan aplikasi lalu
gunakan halaman web atau contoh `curl` pada bagian API.

---

## 10. Mode CLI Lama

`main.py` tetap dipertahankan agar demonstrasi OOP di terminal masih
bisa dijalankan:

```bash
python main.py
```

Mode CLI memakai objek in-memory (belum terhubung ke PostgreSQL),
sedangkan aplikasi web memakai database. Ini sengaja dipisahkan agar
kode CLI asli tidak rusak.

---

## 11. Troubleshooting

| Masalah | Solusi |
|---------|--------|
| `ModuleNotFoundError: flask` / `psycopg2` | Aktifkan virtualenv lalu `pip install -r requirements.txt`. |
| `Tidak dapat terhubung ke PostgreSQL` | Pastikan service PostgreSQL berjalan, cek `PGHOST`, `PGPORT`, `PGUSER`, `PGPASSWORD`. |
| `database "arisan_pbo" does not exist` | Jalankan `createdb arisan_pbo` atau biarkan `python -m database.init_db` membuatnya. |
| `password authentication failed` | Sesuaikan `PGUSER`/`PGPASSWORD` atau aturan `pg_hba.conf`. |
| `relation "anggota" does not exist` | Jalankan `python -m database.init_db`. |
| Login demo gagal | Pastikan tabel `pengguna` sudah di-seed, atau daftar akun baru. |
| Port 5001 sudah dipakai | Hentikan proses lain atau ubah port pada `app.py`. |
| `psql: \restrict: invalid command` | Gunakan psql 18 atau hapus baris `\restrict`/`\unrestrict`. |
| Data ingin dikembalikan ke demo | Klik **Reset Data Demo** atau `python -m database.init_db --reset`. |

---

## 12. Catatan Keamanan & Pengembangan

- Password disimpan sebagai hash Werkzeug (scrypt), bukan plaintext.
- Untuk data lama berupa plaintext, login masih mendukung fallback
  pembandingan konstan; sebaiknya migrasikan ke hash.
- `SECRET_KEY` wajib diganti di lingkungan nyata.
- Belum ada CSRF token, rate limiting, dan audit log. Untuk produksi,
  tambahkan proteksi tersebut.
- Endpoint `/api/reset` bersifat destruktif; lindungi atau nonaktifkan
  di produksi.
- Gunakan WSGI server (misalnya Gunicorn) dan HTTPS saat deploy.
- Koneksi database dibuat per request melalui context manager; untuk
  trafik besar, pertimbangkan connection pool.

---

## 13. Penyesuaian pada Model OOP

Logika asli tetap dipertahankan. Perubahan berikut hanya untuk mendukung
penyimpanan database dan tampilan web:

| File | Penyesuaian |
|------|-------------|
| `anggota.py` | Parameter opsional `id_anggota` dan `sudah_menang` agar data dari database dapat dipulihkan tanpa mengubah ID. |
| `pengurus.py` | Parameter opsional `id_pengurus` dan property `id`. |
| `transaksi.py` | Parameter opsional `id_transaksi`, property `id`, dan method `tetapkan_id()` setelah insert. |
| `setoran.py` / `pencairan.py` | Meneruskan ID database ke base class. |
| `arisan.py` | Parameter opsional `putaran_sekarang` untuk restore dari database, property `pemenang_terakhir`, method `pulihkan_setoran()`/`pulihkan_pencairan()`, dan putaran tidak bertambah lagi setelah semua anggota menang. |
| `undian.py` | Tambahan strategi `undian_urutan_tetap` (tetap satu file bersama keluarga `undian`). |
| `exception.py` | Tambahan `ArisanBelumDisiapkanError` untuk kondisi database belum di-seed. |

---

## 14. Perubahan terhadap Dump Asli

| Perubahan | Alasan |
|-----------|--------|
| `fk_pencairan_anggota` | Menjaga integritas relasi pencairan ke anggota. |
| `unq_username_pengguna` | Mencegah username ganda saat registrasi. |
| Index `idx_setoran_anggota`, `idx_pencairan_anggota` | Mempercepat laporan per anggota. |
| `database/skema.sql` idempotent | Aman dijalankan berulang dan kompatibel dengan dump. |

---

## 15. Deploy Online

Konfigurasi produksi sudah disiapkan:

- `Dockerfile` — image Python + Gunicorn.
- `docker-compose.yml` — web + PostgreSQL untuk VPS/lokal.
- `Procfile` — untuk platform yang membaca Procfile.
- `render.yaml` — blueprint Render (web service + PostgreSQL).
- `start.sh` — menjalankan `python -m database.init_db` lalu Gunicorn.
- `runtime.txt` — versi Python untuk platform PaaS.

> **Penting:** deploy ke internet tetap membutuhkan akun platform
> (Render/Railway/VPS) atau akses push ke GitHub. Agen ini tidak bisa
> membuat akun atau menyimpan kredensial Anda. Setelah Anda login ke
> platform/GitHub, langkah deploy dapat dilanjutkan.

### 15.1 Render (paling mudah)

1. Commit dan push perubahan:

   ```bash
   cd "kelompok PBO"
   git add .
   git commit -m "Rename branding ke Kocokin dan siapkan deploy"
   git push origin main
   ```

   Jika `git push` meminta login, jalankan `gh auth login` atau gunakan
   personal access token GitHub.

2. Buka salah satu:

   - Dashboard Render → **New +** → **Blueprint** → pilih repo
     `Abilghinaya/Arisan-s-project`.
   - Atau tombol deploy:
     `https://render.com/deploy?repo=https://github.com/Abilghinaya/Arisan-s-project`

3. Render membaca `render.yaml` dan membuat:

   - Web service `kocokin`
   - PostgreSQL `kocokin-db`
   - `DATABASE_URL` otomatis dihubungkan ke web service
   - `SECRET_KEY` dibuat otomatis

4. Tunggu build selesai, lalu buka URL `https://kocokin.onrender.com`
   (nama akhir dapat berbeda jika sudah dipakai).

Catatan Render free tier: service bisa tidur saat tidak ada trafik dan
kuota database gratis dapat berubah. Untuk produksi stabil, gunakan
plan berbayar.

### 15.2 Railway

1. Login Railway → **New Project** → **Deploy from GitHub repo**.
2. Tambahkan **PostgreSQL** dari menu **New**.
3. Set environment variable:

   ```text
   SECRET_KEY=<kunci-rahasia-panjang>
   FLASK_DEBUG=0
   DATABASE_URL=<reference ke PostgreSQL Railway>
   ```

4. Set start command: `./start.sh`.
5. Deploy. Railway akan menjalankan inisialisasi database otomatis.

### 15.3 VPS / Docker

Cara tercepat di VPS yang sudah memiliki Docker:

```bash
cd "kelompok PBO"
docker compose up -d --build
```

Aplikasi tersedia di `http://IP-VPS:8000`. Database internal berada di
container `db` (port host `5433`).

Untuk produksi:

- Gunakan reverse proxy (Nginx/Caddy) + HTTPS.
- Ganti `SECRET_KEY` dan password database pada `docker-compose.yml`.
- Jangan ekspos port PostgreSQL ke publik.
- Backup volume `kocokin_pgdata`.

Alternatif build manual:

```bash
docker build -t kocokin .
docker run -d --name kocokin \
  -p 8000:8000 \
  --env-file .env \
  kocokin
```

### 15.4 Environment Variable Produksi

| Variable | Wajib | Keterangan |
|----------|-------|------------|
| `SECRET_KEY` | Ya | Kunci session Flask. Gunakan nilai acak panjang. |
| `DATABASE_URL` | Disarankan | URL PostgreSQL lengkap; menimpa konfigurasi `PG*`. |
| `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, `PGPASSWORD` | Alternatif | Dipakai jika `DATABASE_URL` tidak diisi. |
| `FLASK_DEBUG` | Tidak | Set `0` di produksi. |
| `PORT` | Platform | Port dari platform; `start.sh` memakai `8000` jika kosong. |
| `WEB_CONCURRENCY` | Tidak | Jumlah worker Gunicorn (default `2`). |
| `WEB_THREADS` | Tidak | Jumlah thread per worker (default `4`). |

### 15.5 Verifikasi Setelah Deploy

```bash
curl https://domain-anda/health
```

Respons sehat:

```json
{ "ok": true, "status": "ok" }
```

Lalu buka halaman login dan masuk dengan `ani` / `12345`, atau daftar
akun baru.

---

## 16. Lisensi / Penggunaan

Proyek ini dibuat untuk keperluan pembelajaran Pemrograman Berorientasi
Objek dan implementasi web. Silakan dikembangkan sesuai kebutuhan.
