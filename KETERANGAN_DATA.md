# Keterangan Data

## Sumber dan lisensi
- Asal data: dataset publik "Energy Consumption" (Kaggle), bersifat sintetis.
- Tautan: [ISI TAUTAN HALAMAN KAGGLE YANG ANDA PAKAI]
- Lisensi: [ISI LISENSI YANG TERTULIS DI HALAMAN KAGGLE; periksa sendiri sebelum dikumpulkan]
- Alasan memakai data sintetis: [ISI ALASAN ANDA, misalnya data konsumsi listrik rumah tangga nyata tidak tersedia untuk umum]

## Pengolahan yang dilakukan
1. Format angka desimal pada berkas asli rusak (titik desimal hilang), lalu diperbaiki berdasarkan rentang nilai yang lazim.
2. `HVAC` dan `Lighting` diubah menjadi 0/1. `Hour` dan `IsWeekend` dihitung ulang dari `Timestamp`.
3. `DayOfWeek` dan `Holiday` dibuang karena tidak konsisten dengan `Timestamp`.
4. 39 nilai `RenewableEnergy` yang kosong diisi median (10,37); kolom `RenewableEnergy_Imputed` menandai barisnya.
5. `Label` dibuat dari tersil `EnergyConsumption`: Efisien <= 73,31; Sedang <= 80,51; Boros > 80,51.

## Kolom
Lihat sheet `Keterangan` pada berkas Excel.

## Privasi
Data tidak memuat identitas pribadi.
