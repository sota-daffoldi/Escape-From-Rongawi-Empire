# 🏰 Escape From Rongawi Empire

**Escape From Rongawi Empire** adalah game petualangan labirin (*dungeon crawler*) berbasis Python dan Pygame yang memadukan aksi pelarian mendebarkan dengan tantangan logika matematika serta kalkulus.

Berlatar tahun 1842 di penjara bawah tanah Kekaisaran Rongawi, pemain berperan sebagai komandan pemberontak yang membobol sel dan harus menembus **30 tingkat labirin** hingga mengalahkan Panglima Tertinggi Rongawi di ruang terdalam.

---

## ✨ Fitur Utama

- **30 Stage Labirin Prosedural:** Setiap tingkat menghasilkan struktur labirin yang unik dengan tingkat kesulitan yang terus meningkat.
- **Sistem Pertarungan & Peluru Suci (Stage 15+):** Kumpulkan amunisi emas di dalam labirin (maksimal 4 peluru) untuk menembak dan melumpuhkan pasukan pengejar selama 10 detik.
- **Batu Sandi Matematika & Ujian Kalkulus:**
  - Lorong dan pintu keluar disegel teka-teki aritmatika (Stage 1–8).
  - Setiap kelipatan 3 mulai Stage 9 adalah **Stage Ujian Limit & Turunan** dengan batas waktu khusus.
- **Pertarungan Bos Akhir (Stage 30):** Selesaikan soal kalkulus untuk mengambil peluru suci, lalu kalahkan Panglima Rongawi dalam batas waktu 5 menit.
- **3 Tingkat Kesulitan:** *Normal*, *Susah*, dan *Sangat Susah*.
- **Sistem Hint Pengorbanan Nyawa (Stage 16+):** Tukarkan 1 nyawa untuk mendapatkan petunjuk soal atau jalur emas menuju gerbang keluar.
- **Papan Peringkat Lokal (*Leaderboard*):** Menyimpan rekor waktu tercepat dan skor tertinggi pemain secara otomatis dalam format JSON.
- **Kustomisasi Kontrol & Audio:** Mendukung pengaturan volume SFX/BGM, *rebind* tombol keyboard, serta mode layar penuh (`F11`).

---

## 🛠️ Persyaratan Sistem & Instalasi

1. **Pastikan Python 3.8+ sudah terpasang** di komputer Anda.
2. **Clone repositori ini:**
   ```bash
   git clone https://github.com/username-anda/escape-from-rongawi-empire.git
   cd escape-from-rongawi-empire
   ```
3. **Instal dependensi yang dibutuhkan:**
   ```bash
   pip install -r requirements.txt
   ```
4. **Jalankan permainan:**
   ```bash
   python escape_from_rongawi_audio_no_html.py
   ```

---

## 📁 Struktur Aset Eksternal (Opsional)

Game ini sudah dilengkapi **aset visual dan efek suara synth bawaan** (*fallback*), sehingga tetap dapat dimainkan meskipun tanpa file tambahan. Namun, untuk pengalaman visual dan audio penuh, letakkan file aset berikut di folder yang sama dengan skrip utama:

### Gambar Karakter & Objek
| Nama File | Keterangan |
| :--- | :--- |
| `pemain.jpeg` | Avatar karakter pemain |
| `pengejar1.jpeg`, `pengejar2.jpeg`, `pengejar3.jpg` | Variasi avatar pasukan pengejar Rongawi |
| `bos.jpeg` | Avatar Panglima Tertinggi Rongawi (Bos Stage 30) |
| `peluru.png` / `bullet.png` | Sprite peluru suci |

### Musik Latar (BGM) & Efek Suara (SFX)
*(Mendukung format `.mp3`, `.ogg`, atau `.wav`)*
| Nama File | Keterangan |
| :--- | :--- |
| `Interface.mp3` | Musik latar menu utama & lobi |
| `Lvl_1-15.mp3` | Musik latar Stage 1 – 15 |
| `Lvl_16-28.mp3` | Musik latar Stage 16 – 28 |
| `Lvl_29.mp3` | Musik latar khusus Stage 29 |
| `BossBattle.mp3` | Musik pertarungan Bos Akhir (Stage 30) |
| `FinalWin.mp3` | Musik kemenangan setelah mengalahkan Bos Akhir |
| `i_need_more_bullets.wav` | Efek suara saat menembak dalam kondisi peluru habis |

---

## 🎮 Kontrol Default

| Tombol | Fungsi |
| :--- | :--- |
| `W` `A` `S` `D` / `Panah` | Bergerak di dalam labirin |
| `SPASI` | Menembakkan peluru suci (Stage 15+) |
| `H` | Menggunakan Hint (Stage 16+, mengorbankan 1 nyawa) |
| `A` / `B` / `C` / `D` atau `1`–`4` | Memilih jawaban soal matematika/kalkulus |
| `ESC` / `P` | Membuka Menu Pause |
| `F11` atau `ALT + ENTER` | Beralih mode Fullscreen / Jendela |

*(Seluruh tombol aksi dapat diubah melalui menu **Pengaturan** di dalam game.)*

---

## 📄 Lisensi

Proyek ini dirilis di bawah lisensi bebas untuk tujuan edukasi dan pengembangan game. Silakan sesuaikan dan kembangkan lebih lanjut!