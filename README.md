# 🌱 TUMBUH — Pelacak Kebiasaan (Python di Browser)

Habit tracker dengan visualisasi tanaman yang tumbuh sesuai streak harian. **Seluruh logikanya ditulis dalam Python murni** dan dijalankan langsung di browser menggunakan [PyScript](https://pyscript.net) — tanpa server backend.

## ✨ Konsep

Setiap kebiasaan yang kamu lacak ditampilkan sebagai **pot tanaman**. Semakin panjang streak (hari beruntun kamu menandai selesai), semakin tinggi & rimbun tanamannya — dari bibit kecil sampai pohon berbunga.

| Streak | Tahap Tanaman |
|---|---|
| 0 hari | Pot kosong |
| 1–2 hari | Bibit baru tumbuh |
| 3–6 hari | Tunas kecil |
| 7–13 hari | Tanaman berdaun |
| 14–29 hari | Sudah berbunga 🌼 |
| 30+ hari | Pohon rimbun 🌳 |

## ✨ Fitur

- 🌿 **Visualisasi tanaman SVG** yang berubah bentuk otomatis sesuai panjang streak — digambar manual oleh Python (bukan gambar statis)
- ➕ **Tambah kebiasaan baru** lewat form dengan pilihan emoji
- ✅ **Tandai selesai hari ini** dengan satu klik (bisa dibatalkan lagi)
- 📅 **Tampilan 7 hari** (Senin–Minggu) per kebiasaan, menunjukkan hari mana yang sudah ditandai
- 🔢 **Streak dihitung otomatis** — terputus jika ada hari yang terlewat
- 🗑️ **Hapus kebiasaan** yang tidak relevan lagi
- 🎨 **Tema taman organik** — warna tanah hangat, kartu lembut, animasi tanaman bergoyang halus

## 🚀 Cara Menjalankan

Karena PyScript memuat interpreter Python (Pyodide) dari CDN, **butuh koneksi internet** saat pertama dibuka.

```bash
python3 -m http.server 8000
# lalu buka http://localhost:8000
```

Tunggu status di kanan atas berubah jadi **"Python aktif — Pyodide siap"**. Tiga kebiasaan contoh sudah disediakan agar tampilan tidak kosong saat pertama dibuka.

## 📂 Struktur File

```
taman-kebiasaan/
├── index.html   # Struktur halaman
├── style.css    # Tema visual taman organik
├── app.py       # SELURUH LOGIKA — dijalankan sebagai Python asli di browser
└── README.md    # Dokumentasi ini
```

## 🛠️ Teknologi

- **PyScript 2024.11.1** (Pyodide / Python-in-WASM)
- **Python standar** — modul `datetime` saja, tanpa dependency eksternal
- SVG digambar dinamis oleh Python berdasarkan kondisi data (bukan aset gambar statis)
- Manipulasi DOM dari Python (`document.createElement`, `create_proxy` untuk event listener)

## 💡 Konsep yang Dipelajari

- Logika perhitungan streak berbasis tanggal (`datetime.date`, `timedelta`) dengan penanganan gap/hari terlewat
- Conditional rendering SVG bertingkat berdasarkan rentang nilai (if/elif berantai)
- State management untuk data dinamis (tambah/hapus/toggle) di Python
- Event handling form (`preventDefault`) dari Python yang berjalan di WASM

## ⚠️ Catatan

Data kebiasaan **hanya tersimpan selama sesi browser terbuka** (di memori, bukan localStorage) — sesuai batasan demo ini. Untuk penggunaan nyata jangka panjang, perlu ditambahkan penyimpanan persisten (misalnya lewat backend atau IndexedDB).

---
Dibuat oleh nizamzou — Python yang benar-benar berjalan di browser.
