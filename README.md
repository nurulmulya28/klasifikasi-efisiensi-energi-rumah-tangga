# Klasifikasi Efisiensi Energi Rumah Tangga (UAS Kecerdasan Buatan)

Mata kuliah Kecerdasan Buatan (EEA63032), Proyek Final (UAS).
Nama: Nurul Mulya Azahra | NIM: E1E125095

Judul proyek: Sistem Cerdas Klasifikasi Efisiensi Energi Rumah Tangga Menggunakan HistGradientBoosting dan Explainable Boosting Machine serta Certainty Factor.

## 1. Masalah
Penghuni rumah jarang tahu apakah pemakaian listrik rumahnya tergolong hemat atau boros, dan jarang tahu tindakan apa yang bisa menurunkannya. Proyek ini membangun sistem yang menerima kondisi rumah (suhu, penggunaan AC dan lampu, jumlah penghuni, dan lainnya), mengklasifikasikannya ke kelas Efisien, Sedang, atau Boros, lalu memberi rekomendasi tindakan beserta tingkat keyakinannya. Pengguna sasarannya adalah penghuni rumah tangga. Data yang dibutuhkan adalah data pemakaian energi per jam beserta kondisi rumah, dan penelitian ini memakai dataset sintetis publik sebagai prototipe.

## 2. Sistem
| No | Komponen | Isi | Lokasi |
|----|----------|-----|--------|
| 1 | Analisis masalah | Bagian 1 README ini dan paper | `Paper_UAS_KB_Efisiensi_Energi.docx` |
| 2 | Model machine learning | HistGradientBoosting dan Explainable Boosting Machine, dibandingkan dengan validasi silang lima lipat | `Projek_UAS_Efisiensi_Energi.ipynb` |
| 3 | Komponen AI klasik | 16 aturan IF-THEN (6 aturan fakta antara dan 10 aturan rekomendasi), forward chaining, Certainty Factor | `ProjekUAS_Efisiensi_Energi.ipynb`, `rules.json`, `app.py` |
| 4 | Etika dan keberlanjutan | Privasi, keadilan antarkelompok, transparansi, SDGs 7 dan 13 | paper bagian 3.6 |
| 5 | Aplikasi sederhana | Gradio, tautan: https://nurulmulya28-efisiensi-energi.static.hf.space | `app.py` |

Alur sistem: data, pra-pemrosesan dan pelabelan, pembagian data dan validasi silang, pemodelan, mesin aturan, rekomendasi, antarmuka. Diagram lengkap ada di paper (Gambar 1).

## 3. Data
- Berkas: `DATASET_Efisiensi_Energi_Rumah_Tangga.xlsx` (1.000 baris, sheet `Data`).
- Sumber dan lisensi: lihat `KETERANGAN_DATA.md`.
- Label efisiensi (Efisien, Sedang, Boros) dibuat dari tersil `EnergyConsumption` (334, 333, 333 data). Kolom itu tidak dipakai sebagai fitur.

## 4. Cara menjalankan
Notebook (Google Colab atau lokal):
```bash
pip install -r requirements.txt
# buka ProjekUAS_Efisiensi_Energi.ipynb, jalankan sel dari atas ke bawah,
# lalu unggah berkas data saat diminta
```
Aplikasi Gradio (lokal):
```bash
pip install -r requirements.txt
python app.py
```

## 5. Hasil utama
Pembagian data 80:20 berstrata (`random_state=42`): 800 data latih, 200 data uji. Validasi silang lima lipat pada data latih.

| Model | CV F1 makro | Akurasi uji | Presisi makro | Recall makro | F1 makro uji |
|-------|-------------|-------------|---------------|--------------|--------------|
| HistGradientBoosting | 0,641 ± 0,018 | 58,5% | 0,587 | 0,585 | 0,586 |
| Explainable Boosting Machine | 0,643 ± 0,040 | 58,0% | 0,576 | 0,580 | 0,578 |

- Kedua model setara dan jauh di atas tebakan acak (33,3%).
- Fitur paling berpengaruh: Temperature, HVAC, Occupancy.
- Mesin aturan memberi sedikitnya satu rekomendasi pada 200 dari 200 data uji.
- Gambar hasil adalah berkas `Gambar_*.png`.

## 6. Keterbatasan
- Data sintetis dengan 1.000 baris dan satu periode pengamatan, sehingga hasil adalah demonstrasi metode, bukan kesimpulan tentang rumah tangga nyata.
- Label dibentuk dari tersil konsumsi, jadi "efisien" bersifat relatif terhadap dataset ini.
- 3,9% nilai `RenewableEnergy` diisi median.
- Nilai CF pakar adalah asumsi penulis. Dua aturan (R2 dan R5) tidak didukung oleh CF yang dihitung dari data.
- Akurasi lebih rendah pada rumah besar (50,5%) dibanding rumah kecil (64,5%).

## 7. Pernyataan penggunaan AI
Lihat `PERNYATAAN_PENGGUNAAN_AI.md`.

## 8. Paper
`Paper_UAS_KB_Efisiensi_Energi.docx` (format template Jurnal Pustaka AI).
