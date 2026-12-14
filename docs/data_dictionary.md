# Sumber dan Kamus Data

| Atribut | Isi |
|---|---|
| Sumber | https://open-meteo.com/en/docs/air-quality-api |
| Penerbit | Open-Meteo; data model Copernicus Atmosphere Monitoring Service (CAMS) |
| Lisensi | CC BY 4.0, wajib atribusi ke CAMS dan Open-Meteo (cek lagi di halaman sumber) |
| Tanggal akses | (isi) |
| Periode | 2025-01-01 sampai tanggal ingestion |
| Unit observasi | satu kota, satu jam |
| Keterbatasan | keluaran model, bukan sensor; resolusi global sekitar 45 km; 5 kota saja |

| Kolom | Tipe | Aturan |
|---|---|---|
| city | text | wajib, salah satu dari 5 kota |
| observed_at | timestamp (WIB) | wajib |
| pm2_5 | float, ug/m3 | wajib, 0-1000 |
| pm10 | float, ug/m3 | 0-2000 |
| carbon_monoxide | float, ug/m3 | 0-50000 |
| nitrogen_dioxide, sulphur_dioxide | float, ug/m3 | 0-2000 |
| ozone | float, ug/m3 | 0-1000 |
