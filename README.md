# PyMario Bros (Python)

Game platformer 2D sederhana bergaya Mario Bros, dibuat dengan modul `pygame`
(dipasok oleh paket `pygame-ce` supaya kompatibel dengan Python terbaru).

## 1) Requirement
- Python `3.10+`
- Paket: `pygame-ce`

## 2) Instalasi dan Menjalankan
```bash
pip install -r requirements.txt
python main.py
```

## 3) Kontrol
- Gerak kiri/kanan: `A/D` atau panah kiri/kanan
- Lompat: `W`, panah atas, atau `Space`
- Restart (saat kalah/menang): `R`

## 4) Tujuan Game
- Kumpulkan koin untuk menaikkan skor.
- Hindari musuh, atau injak dari atas untuk mengalahkan musuh.
- Capai bendera di ujung level untuk menang.

---

## 5) Arsitektur Kode (`main.py`)
Struktur kode utama dibagi menjadi:
- **Konstanta global**: ukuran layar, gravitasi, kecepatan, warna.
- **Factory level**: `make_level()` membuat platform, koin, musuh, dan bendera.
- **Entitas**:
  - `Player`: logika gerak, lompat, gravitasi, dan collision.
  - `Enemy`: musuh bergerak bolak-balik dalam batas tertentu.
- **Utilitas render**: `draw_text()` untuk HUD/teks status.
- **Game loop utama**: fungsi `main()`.

## 6) Konsep Koordinat dan Dunia
- Sistem koordinat `pygame`: `(0, 0)` ada di kiri-atas layar.
- Nilai `x` bertambah ke kanan, `y` bertambah ke bawah.
- Dunia game lebih lebar dari layar (`LEVEL_WIDTH = 5200`), sehingga dipakai kamera horizontal (`camera_x`).

## 7) Penjelasan Tiap Bagian Kode

### A. Konstanta Global
Parameter penting:
- `WIDTH`, `HEIGHT`: resolusi window.
- `FPS`: frame rate target.
- `GRAVITY`: percepatan jatuh tiap frame.
- `PLAYER_SPEED`: kecepatan horizontal pemain.
- `JUMP_SPEED`: kecepatan vertikal awal saat lompat (negatif = ke atas).
- `LEVEL_WIDTH`: panjang dunia.

Dampak langsung:
- Menaikkan `GRAVITY` membuat jatuh lebih cepat.
- Menaikkan `PLAYER_SPEED` membuat kontrol lebih cepat.
- Nilai `JUMP_SPEED` lebih negatif membuat lompatan lebih tinggi.

### B. `make_level()`
Fungsi ini membuat seluruh isi level:
- **Platform**: daftar `pygame.Rect` sebagai tanah + blok melayang.
- **Koin**: daftar posisi tetap, lalu dikonversi ke `Rect` ukuran `20x20`.
- **Musuh**: objek `Enemy` dengan posisi awal dan batas patroli (`left_bound`, `right_bound`).
- **Bendera**: `Rect` tujuan level.

Fungsi mengembalikan:
```python
ground, coins, enemies, flag
```

### C. Class `Player`
Properti utama:
- `rect`: posisi dan ukuran pemain (hitbox).
- `vx`, `vy`: kecepatan sumbu `x` dan `y`.
- `on_ground`: status apakah sedang menyentuh lantai/platform.

Method `update(keys, platforms)` melakukan urutan berikut:
1. Baca input kiri/kanan dan isi `vx`.
2. Jika tombol lompat ditekan dan `on_ground=True`, set `vy = JUMP_SPEED`.
3. Geser posisi horizontal (`rect.x += vx`) lalu cek collision horizontal.
4. Terapkan gravitasi (`vy += GRAVITY`) dengan batas maksimum jatuh (`vy <= 20`).
5. Geser posisi vertikal (`rect.y += int(vy)`) lalu cek collision vertikal.
6. Jika mendarat di atas platform: set `on_ground=True` dan `vy=0`.

Method `draw(surface, camera_x)` menggambar pemain pada layar dengan offset kamera.

### D. Class `Enemy`
Properti:
- `rect`: hitbox musuh.
- `vx`: kecepatan horizontal (awal `2`).
- `left_bound`, `right_bound`: batas area gerak.
- `alive`: status hidup/mati.

Method `update()`:
- Musuh bergerak sesuai `vx`.
- Jika mencapai batas kiri/kanan, arah dibalik (`vx *= -1`).

Method `draw(...)`:
- Hanya menggambar jika `alive=True`.

### E. `draw_text(...)`
Fungsi utilitas untuk:
- Membuat font (`pygame.font.SysFont`),
- Render teks ke surface,
- Menampilkan HUD skor, instruksi, dan status menang/kalah.

### F. Fungsi `main()` (Jantung Game)
Alur besar:
1. Inisialisasi `pygame`, window, clock.
2. Inisialisasi state awal (`player`, `platforms`, `coins`, `enemies`, `flag`, `score`).
3. Jalankan loop tak hingga (`while True`) per frame.

Di dalam tiap frame:
- **Event handling**:
  - Tutup window (`QUIT`) => keluar program.
  - Tombol `R` saat menang/kalah => reset state.
- **Update logika** (hanya jika game masih berjalan):
  - Update pemain.
  - Update semua musuh.
  - Cek tabrakan pemain vs musuh:
    - Jika pemain mengenai dari atas sambil jatuh => musuh mati + skor.
    - Selain itu => game over.
  - Cek pemain ambil koin => hapus koin + tambah skor.
  - Cek pemain menyentuh bendera => menang.
  - Cek pemain jatuh keluar layar => game over.
- **Kamera**:
  - Kamera mengikuti tengah pemain secara horizontal.
  - Kamera dibatasi agar tidak keluar dari area dunia.
- **Render**:
  - Gambar background, platform, koin, musuh, bendera, pemain.
  - Gambar HUD skor + petunjuk.
  - Gambar status `GAME OVER` / `YOU WIN`.
  - `pygame.display.flip()` untuk menampilkan frame.

---

## 8) Logika Collision yang Dipakai
Collision dilakukan dengan `pygame.Rect.colliderect()`.

### Collision horizontal (pemain vs platform)
- Posisi `x` di-update dulu.
- Jika menabrak:
  - bergerak ke kanan => `player.right = platform.left`
  - bergerak ke kiri => `player.left = platform.right`

Tujuan: mencegah pemain menembus dinding samping.

### Collision vertikal (pemain vs platform)
- Posisi `y` di-update setelah gravitasi.
- Jika menabrak saat turun => dianggap mendarat.
- Jika menabrak saat naik => kepala terbentur bawah platform.

Tujuan: membuat efek berdiri di platform dan batas atas saat lompat.

### Collision pemain vs musuh
- Jika tabrakan dan kondisi "stomp" valid (`vy > 0` dan dekat sisi atas musuh):
  - musuh mati,
  - pemain memantul ke atas.
- Selain itu game over.

---

## 9) Sistem Skor
- Ambil 1 koin: `+25`.
- Injak 1 musuh: `+120`.
- Skor ditampilkan di kiri atas layar.

## 10) State Permainan
Variabel state penting:
- `game_over` (`True/False`)
- `win` (`True/False`)
- `score` (integer)

State transisi:
- **Playing** -> **Game Over**: kena musuh (bukan stomp) atau jatuh.
- **Playing** -> **Win**: menyentuh bendera.
- **Game Over/Win** -> **Playing**: tekan `R` untuk reset.

---

## 11) Cara Modifikasi Game

### Ubah tingkat kesulitan
- Percepat musuh: ubah `self.vx` default di class `Enemy`.
- Perbesar gravitasi: naikkan `GRAVITY`.
- Kurangi tinggi lompat: ubah `JUMP_SPEED` mendekati `0` (mis. `-12`).

### Ubah desain level
- Edit daftar `ground` di `make_level()`.
- Tambah/ubah posisi koin di `coin_positions`.
- Tambah musuh baru di list `enemies`.
- Geser posisi bendera lewat variabel `flag`.

### Ubah tampilan
- Edit konstanta warna (`SKY`, `GROUND`, dst).
- Ganti ukuran layar (`WIDTH`, `HEIGHT`) jika perlu.

---

## 12) Troubleshooting
- **`No module named pygame`**  
  Jalankan lagi: `pip install -r requirements.txt`.

- **Game tidak muncul / langsung close**  
  Pastikan jalankan dari terminal dengan environment yang benar:
  - Aktivasi env
  - `python main.py`

- **Kontrol panah terlihat karakter aneh di teks HUD**  
  Itu hanya isu encoding string tampilan; gameplay tetap normal.

---

## 13) Ringkasan Alur Eksekusi
1. Program start -> `main()`.
2. Inisialisasi objek game.
3. Loop frame: input -> update physics/collision -> render.
4. Berhenti saat window ditutup.
