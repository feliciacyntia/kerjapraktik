<div align="center">

# 📊 IPM vs Kemiskinan Jawa Barat

**Dashboard interaktif Indeks Pembangunan Manusia (IPM) dan Indeks Keparahan Kemiskinan (P2)**
**27 kabupaten/kota Jawa Barat · 2020–2025**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.52%2B-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.24%2B-3F4F75?logo=plotly&logoColor=white)
![Data](https://img.shields.io/badge/Data-BPS%20Jawa%20Barat-0F766E)

*IPM Tinggi, Kemiskinan Makin Terkendali? Wilayah mana yang masih tertinggal?*

[Fitur](#-fitur) · [Mulai cepat](#-mulai-cepat) · [Deploy & bagikan](#-deploy--bagikan-ke-tim) · [Data](#-data) · [Metodologi](#-metodologi) · [Kustomisasi](#-kustomisasi) · [FAQ](#-pemecahan-masalah)

</div>

---

## 🎯 Tentang

Dashboard ini menjawab tiga pertanyaan:

1. **Bagaimana kondisi dan tren** IPM dan P2 di setiap kabupaten/kota sejak 2020?
2. **Wilayah mana yang tertinggal**, yaitu yang IPM-nya di bawah rata-rata *sekaligus* P2-nya di atas rata-rata?
3. **Apakah IPM tinggi berhubungan dengan P2 rendah?** Jawabannya dilihat lewat korelasi yang dihitung langsung dari data.

> **Cara membaca indikator**
> 📈 **IPM**: makin **tinggi** makin baik (kesehatan, pendidikan, daya beli).
> 📉 **P2**: makin **rendah** makin baik (ketimpangan pengeluaran di antara penduduk miskin).
> Karena arahnya berlawanan, warna penanda perubahan P2 **dibalik**: P2 turun berwarna 🟢, P2 naik berwarna 🔴.

### Temuan utama dari data

| Tahun | Rata-rata IPM* | Rata-rata P2* | Skor keterkaitan IPM–P2 (korelasi, r) | Wilayah prioritas utama |
|:-----:|:--------------:|:-------------:|:-------------------:|:------------------------:|
| 2020 | 72.51 | 0.24 | −0.26 | 9 |
| 2021 | 72.81 | 0.37 | −0.39 | 7 |
| 2022 | 73.48 | 0.34 | −0.41 | 9 |
| 2023 | 74.11 | 0.28 | −0.58 | 9 |
| 2024 | 74.68 | 0.28 | −0.53 | 10 |
| 2025 | 75.50 | 0.24 | −0.65 | 11 |

<sub>*Rata-rata sederhana 27 kab/kota, <b>bukan angka resmi</b> Provinsi Jawa Barat.</sub>

Hubungan IPM–P2 **selalu negatif dan cenderung menguat**: wilayah ber-IPM tinggi umumnya punya kemiskinan yang lebih ringan. Hubungan ini tidak berlaku untuk semua wilayah, dan **korelasi bukan sebab-akibat**.

---

## ✨ Fitur

Dashboard terdiri dari **tiga halaman**. Menu halaman dan filter ada di **sidebar** kiri, dan filternya berlaku di semua halaman.

| Halaman | Isi | Pertanyaan yang dijawab |
|---|---|---|
| 🧭 **Ringkasan** | Pengantar singkat, 3 kartu ringkasan (rata-rata IPM, rata-rata P2 beserta perubahannya dari tahun sebelumnya, dan jumlah wilayah Prioritas Utama), tren sejak 2020, sebaran status Kota vs Kabupaten, dan daftar wilayah Prioritas Utama | *Bagaimana kondisi umum pada tahun yang dipilih?* |
| 🔵 **Analisis Hubungan** | Diagram sebar IPM–P2 dengan kuadran dan garis "arah umum", panel kekuatan hubungan ("skor kaitan" = korelasi Pearson) dengan bagian *Detail statistik*, dan grafik skor kaitan per tahun | *Apakah IPM tinggi beriringan dengan P2 rendah, dan apakah hubungannya berubah?* |
| 🗺️ **Eksplorasi Wilayah** | Daftar wilayah yang P2-nya membaik dan memburuk sejak 2020, peta (warna bisa diganti: Status / IPM / P2), perkembangan satu wilayah dibanding rata-rata, tabel perbandingan 27 wilayah, kesimpulan, serta catatan definisi dan metode | *Wilayah mana yang membaik dan mana yang perlu perhatian?* |

Fitur pendukung:

- 🎛️ **Filter tahun & kab/kota** di sidebar. Tahun default **2025**. Memilih wilayah akan menyorotnya di grafik, peta, dan tabel.
- 📋 **Tabel perbandingan** bisa dicari, diurutkan dengan klik judul kolom, disaring ke *Hanya Prioritas Utama*, dan diunduh sebagai CSV (data tahun yang dipilih).
- ✅ **Cek data otomatis**: peringatan jika jumlah baris ≠ 162 atau wilayah per tahun ≠ 27.

**Interaksi:** klik titik di peta, diagram sebar, atau garis tren untuk menyorot wilayah. Klik sekali lagi untuk membatalkan.

<!-- Tambahkan tangkapan layar setelah aplikasi berjalan:
![Tampilan dashboard](docs/screenshot.png)
-->

---

## 🚀 Mulai cepat

**Prasyarat:** Python 3.10 atau lebih baru.

```bash
# 1. Masuk ke folder proyek
cd streamlit_ipm_p2

# 2. (Disarankan) buat virtual environment
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 3. Pasang dependensi
pip install -r requirements.txt

# 4. Jalankan
streamlit run app.py
```

Aplikasi akan terbuka di **http://localhost:8501**.

---

## ☁️ Deploy & bagikan ke tim

### Opsi A: Streamlit Community Cloud (gratis, disarankan)

1. **Unggah ke GitHub.** Buat repo baru (boleh *private*) lalu push seluruh isi folder ini:
   ```bash
   git init
   git add .
   git commit -m "Dashboard IPM vs P2 kab/kota"
   git branch -M main
   git remote add origin https://github.com/<akun-anda>/<nama-repo>.git
   git push -u origin main
   ```
2. **Deploy.** Buka [share.streamlit.io](https://share.streamlit.io), masuk dengan GitHub, pilih **Create app**, lalu pilih repo, branch `main`, dan file `app.py`. Klik **Deploy**.
3. **Bagikan.** Di **Settings → Sharing**:
   - 🔒 *Only specific people can view this app*: undang email rekan kerja satu per satu, atau
   - 🌐 *Public*: siapa pun yang punya link bisa melihat.

### Opsi B: Server internal kantor

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Setelah itu aplikasi bisa diakses dari jaringan kantor di `http://<ip-server>:8501`.

### Mengedit setelah dibagikan

Edit `app.py` atau ganti file data, lalu `git push`. Aplikasi di Community Cloud akan **memperbarui dirinya sendiri** dalam beberapa detik.

---

## 📁 Struktur proyek

```
streamlit_ipm_p2/
├── app.py                              # Tampilan dashboard Streamlit (hanya tampilan & perhitungan ringan)
├── requirements.txt                    # Dependensi dashboard
├── README.md                           # Dokumen ini
├── .streamlit/config.toml              # Tema (opsional)
├── data/                               # Satu-satunya folder data (dipakai notebook dan dashboard)
│   ├── bps-od_…indeks_pmbngnn_manusia…csv      # data mentah IPM (BPS, dari Open Data Kab. Tasikmalaya)
│   ├── bps-od_…indeks_keparahan_kemiskinan…csv # data mentah P2 (BPS, dari Open Data Jawa Barat)
│   └── master_ipm_p2_jabar.csv         # data master (162 baris × 18 kolom), keluaran notebook
└── notebook/
    ├── pengolahan_data_ipm_p2.ipynb    # EDA, pembersihan, merge, korelasi, perubahan 2020–2025, ekspor grafik
    └── hasil/                          # grafik & tabel hasil (dibuat ulang saat notebook dijalankan)
```

> 📓 Notebook ada di folder `notebook/` dan membaca data dari `../data` (path relatif), jadi bisa langsung dijalankan dari folder itu. Nomor subbab, tabel, dan gambar yang disebut di notebook mengikuti laporan KP.

---

## 🗂️ Data

**Sumber:** BPS Provinsi Jawa Barat, IPM dan Indeks Keparahan Kemiskinan (P2) menurut kabupaten/kota.
**Cakupan:** 27 kabupaten/kota × 6 tahun (2020–2025) = **162 baris**.

<details>
<summary><b>Kamus kolom</b> (klik untuk membuka)</summary>

| Kolom | Keterangan |
|---|---|
| `kode_kabupaten_kota` | Kode wilayah BPS (mis. `3201`) |
| `nama_label` | Nama wilayah (mis. `Kab. Bogor`, `Kota Bandung`) |
| `tipe` | `Kabupaten` / `Kota` |
| `tahun`, `tanggal` | Tahun data dan tanggal (`YYYY-MM-DD`, mis. `2025-01-01`) |
| `ipm` | Indeks Pembangunan Manusia |
| `p2` | Indeks Keparahan Kemiskinan |
| `kategori_ipm` | Rendah / Sedang / Tinggi / Sangat Tinggi |
| `ipm_yoy`, `p2_yoy` | Perubahan dari tahun sebelumnya (**kosong di 2020**, tampil sebagai `n/a`) |
| `rank_ipm` | Peringkat IPM (1 = tertinggi) |
| `rank_p2` | Peringkat P2 (1 = paling parah) |
| `ipm_rata2_kabkota`, `p2_rata2_kabkota` | Rata-rata sederhana 27 kab/kota pada tahun itu |
| `ipm_rata2_kabkota_yoy`, `p2_rata2_kabkota_yoy` | Perubahan rata-rata kab/kota dari tahun sebelumnya (2025: IPM **+0,83**) |
| `status_wilayah` | `Unggul` / `Waspada kemiskinan` / `Kejar IPM` / `Tertinggal ganda` (di dashboard, `Kejar IPM` ditampilkan sebagai **Berkembang** dan `Tertinggal ganda` sebagai **Prioritas Utama**; pada 2025 ada **11** wilayah Prioritas Utama) |
| `koordinat` | `"lat,lon"` dalam satu teks; dipisah otomatis oleh aplikasi |

</details>

### Memperbarui data

Timpa `data/master_ipm_p2_jabar.csv` (18 kolom, hasil `notebook/pengolahan_data_ipm_p2.ipynb`) dengan file baru yang **nama kolomnya sama**. Tahun baru akan muncul otomatis di filter. Jika file tidak ditemukan, aplikasi menampilkan tombol unggah CSV.

> ℹ️ Pemeriksaan otomatis mengharapkan 162 baris dan 27 wilayah per tahun. Jika Anda menambah tahun, ubah angka 162 di fungsi `validate()` di `app.py`.

---

## 🧮 Metodologi

| Ukuran | Cara hitung |
|---|---|
| **Rata-rata kab/kota** | Diambil dari kolom file: rata-rata **sederhana** 27 kab/kota, tidak dibobot jumlah penduduk. **Bukan angka resmi BPS** untuk Provinsi Jawa Barat. |
| **Skor keterkaitan (korelasi Pearson, r)** | Korelasi Pearson antara IPM dan P2 dari 27 wilayah, dihitung **per tahun** |
| **Signifikansi** | Nilai p dua sisi dari uji t dengan derajat bebas n − 2 (taraf 5%) |
| **Garis tren** | Regresi linear P2 terhadap IPM per tahun (`numpy.polyfit`) |
| **Kekuatan korelasi** | \|r\| < 0.2 sangat lemah · < 0.4 lemah · < 0.6 sedang · < 0.8 kuat · ≥ 0.8 sangat kuat |

**Status wilayah** (dibanding rata-rata kab/kota pada tahun yang sama; sudah dihitung di kolom `status_wilayah`):

| Status | Kriteria | Warna |
|---|---|:---:|
| **Unggul** | IPM ≥ rata-rata **dan** P2 ≤ rata-rata | 🟢 |
| **Waspada kemiskinan** | IPM ≥ rata-rata **dan** P2 > rata-rata | 🟠 |
| **Berkembang** *(di data: `Kejar IPM`)* | IPM < rata-rata **dan** P2 ≤ rata-rata | 🔵 |
| **Prioritas Utama** *(di data: `Tertinggal ganda`)* | IPM < rata-rata **dan** P2 > rata-rata | 🔴 |

> ⚠️ **Korelasi bukan sebab-akibat.** IPM dan P2 bisa sama-sama dipengaruhi faktor lain seperti urbanisasi, struktur ekonomi, atau akses layanan. Dengan hanya 27 wilayah, satu-dua wilayah ekstrem dapat menggeser nilai r.

> 📍 Titik pada peta adalah **koordinat pusat perkiraan** tiap wilayah, bukan batas administratif.

---

## 🎨 Kustomisasi

Semua pengaturan utama ada di bagian atas `app.py`:

```python
DEFAULT_YEAR = 2025          # tahun yang dipilih saat aplikasi dibuka
IPM_C = "#2563EB"            # warna IPM (biru)
P2_C  = "#DC2626"            # warna P2 (merah)
STATUS_COLORS = { ... }      # warna tiap status wilayah
```

| Ingin mengubah… | Lokasi |
|---|---|
| Warna tema & latar | `.streamlit/config.toml` |
| Gaya kartu, hero, font | blok `<style>` di awal `app.py` (isi dashboard: *Plus Jakarta Sans*; judul utama: *Fraunces* serif; variabel `FONT`) |
| Teks pengantar & kesimpulan | pengantar di fungsi `page_ringkasan()` dan bagian "Kesimpulan" di `page_eksplorasi()` dalam `app.py` (angka dihitung otomatis dari data) |
| Teks tooltip `?` pada kartu ringkasan | argumen `help_` pada pemanggilan `kpi_card()` |
| Batas status wilayah | `notebook/pengolahan_data_ipm_p2.ipynb` (kolom `status_wilayah`) |
| Batas kekuatan korelasi | fungsi `strength()` |
| Gaya peta dasar | `map=dict(style="carto-positron", ...)`; bisa diganti `"carto-darkmatter"` atau `"open-street-map"` |

---

## 🛠️ Pemecahan masalah

<details>
<summary><b><code>AttributeError: module 'streamlit' has no attribute 'segmented_control'</code></b></summary>

Versi Streamlit terlalu lama. Perbarui dengan `pip install -U "streamlit>=1.52"`.
</details>

<details>
<summary><b><code>AttributeError: ... 'Scattermap'</code></b> atau peta kosong</summary>

Versi Plotly terlalu lama. Perbarui dengan `pip install -U "plotly>=5.24"`. Peta dasar juga butuh koneksi internet.
</details>

<details>
<summary><b><code>AttributeError: 'Styler' object has no attribute 'map'</code></b></summary>

Versi pandas di bawah 2.1. Perbarui dengan `pip install -U "pandas>=2.1"`.
</details>

<details>
<summary><b>Muncul peringatan "Cek data: …"</b></summary>

Jumlah baris atau jumlah wilayah per tahun di CSV tidak sesuai harapan. Periksa apakah ada baris yang hilang atau ganda untuk kombinasi wilayah–tahun yang sama.
</details>

<details>
<summary><b>Klik titik di grafik tidak menyorot wilayah</b></summary>

Fitur ini butuh Streamlit 1.35 atau lebih baru. Jika tetap tidak berfungsi, gunakan menu **Kabupaten/kota** di sidebar.
</details>

---

## 📄 Sumber & catatan

- **Data:** [BPS Provinsi Jawa Barat](https://jabar.bps.go.id), diolah dari `master_ipm_p2_jabar.csv`.
- Rata-rata kab/kota dalam dashboard ini adalah **rata-rata sederhana 27 kab/kota**, bukan angka resmi BPS.
- Dibuat dengan [Streamlit](https://streamlit.io) dan [Plotly](https://plotly.com/python/).
