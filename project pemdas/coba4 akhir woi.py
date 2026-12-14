from datetime import datetime # tanggal nyata
import random
import tkinter as tk # GUI
from tkinter import messagebox, ttk
import os
from PIL import Image, ImageTk # memanggil gambar dari file
#
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# menyimpan riwayat pemesanan
FILE_PESANAN = os.path.join(BASE_DIR, "pesanan.txt")
# mengambil gambar qris
FILE_QRIS = os.path.join(BASE_DIR, "gambar menu", "gambar_QRIS.jpeg")

DAFTAR_MENU = [
    {
        "id": 1,
        "nama": "Nasi Goreng Spesial",
        "kategori": "Nasi",
        "harga": 22000,
        "deskripsi": ("Nasi goreng kampung dengan telur, suwiran ayam, acar, dan kerupuk."),
        "gambar":"gambar menu/nasgor.jpeg"
    },
    {
        "id": 2,
        "nama": "Mi Ayam Bakso",
        "kategori": "Mi",
        "harga": 18000,
        "deskripsi": "Mi kenyal dengan topping ayam cincang gurih, sawi, dan bakso sapi.",
        "gambar":"gambar menu/mi ayam pentol.jpeg"
    },
    {
        "id": 3,
        "nama": "Ayam Bakar Madu",
        "kategori": "Lauk",
        "harga": 25000,
        "deskripsi": "Potongan ayam bakar bumbu kecap dan madu disajikan dengan sambal terasi.",
        "gambar":"gambar menu/ayam madu.jpeg"
    },
    {
        "id": 4,
        "nama": "Es Teh Manis",
        "kategori": "Minuman",
        "harga": 6000,
        "deskripsi": "Teh seduh segar dengan gula pasir dan es batu.",
        "gambar":"gambar menu/es teh.jpeg"
    },
    {
        "id": 5,
        "nama": "Es Jeruk Peras",
        "kategori": "Minuman",
        "harga": 8000,
        "deskripsi": "Jeruk peras segar dingin yang menyegarkan.",
        "gambar":"gambar menu/es jeruk.jpeg"
    },
]

# ==============================================================================
# BAGIAN 2: FUNGSI BANTUAN
# ==============================================================================
# fungsi agar nominal rupiah tetap rapi
def format_rupiah(angka: int) -> str:
    return f"Rp {angka:,}".replace(",", ".")
# fungsi memanggil gambar menu (di halaman detail menu)
def muat_gambar(path_relatif: str, lebar: int, tinggi: int):
  if not path_relatif:
    return None
  path_lengkap = os.path.join(BASE_DIR, path_relatif)
  try:
    img = Image.open(path_lengkap)
    img.thumbnail((lebar, tinggi), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)
  except (OSError, ValueError):
    return None
# fungsi menyimpan riwayat pesanan ke file .txt 
def simpan_pesanan_ke_file(data_pesanan: dict):
    menu_teks = ", ".join(
        f"{item['nama']} x{item['jumlah']}" for item in data_pesanan["daftar_item"]
    )
    baris = (
        f"{data_pesanan['waktu_pesan']} | {data_pesanan['kode_pesanan']} | "
        f"Meja: {data_pesanan['nomor_meja']} | Pelanggan: {data_pesanan['nama_pelanggan']} | "
        f"Bayar: {data_pesanan['metode_pembayaran']} | Menu: {menu_teks} | "
        f"Total: {format_rupiah(data_pesanan['total'])}\n"
    )
    with open(FILE_PESANAN, "a", encoding="utf-8") as file:
        file.write(baris)
# ==============================================================================
# BAGIAN 3: KELAS UTAMA APLIKASI (CONTROLLER & NAVIGASI)
# ==============================================================================
class AplikasiSeleraRia(tk.Tk):
    def __init__(self):
        # tampilan aplikasi
        super().__init__()
        self.title("Selera Ria - QR Food Ordering System")
        self.geometry("460x720")
        self.resizable(False, False)
        self.configure(bg="#FFFDF9")

        # data utama aplikasi
        self.nomor_meja = ""
        self.nama_pelanggan = ""
        self.keranjang = {}  # {id_menu: {"item": dict, "jumlah": int}}
        self.kategori_terpilih = "Semua"
        self.pesanan_tertunda = None
        self.pesanan_terakhir = None

        # kotak di belakang nama apk,keranjang,menu (halaman menu atas)
        self.bilah_navigasi = tk.Frame(self, bg="#8B1E1E", padx=12, pady=10) 
        # nama aplikasi di halaman menu
        tk.Label(
            self.bilah_navigasi,
            text="SELERA RIA",
            bg="#8B1E1E", # warna background
            fg="white", #warna font
            font=("Arial", 14, "bold"),
        ).pack(side="left") # side = tempat dia di kiri halaman
        # tombol keranjang (halaman menu)
        self.tombol_keranjang = tk.Button(
            self.bilah_navigasi,
            text="Keranjang (0)",
            command=lambda: self.tampilkan_halaman("keranjang"), #lamda = agar tombol berfungsi ketika di pencet
            bg="#FFF8E7",
            fg="#8B1E1E",
            font=("Arial", 9, "bold"),
            relief="flat", # flat = kotak kolomnya tidak timbul
            padx=10, # padx = panjang kotak horizontal (kanan kiri)
            pady=4,  # pady = lebar kotak vertikal(atas bawah)
        )
        self.tombol_keranjang.pack(side="right", padx=(6, 0))
        # tombol menu
        tk.Button(
            self.bilah_navigasi,
            text="Menu",
            command=lambda: self.tampilkan_halaman("beranda"),
            bg="#A82828",
            fg="white",
            font=("Arial", 9, "bold"),
            relief="flat",
            padx=10,
            pady=4,
        ).pack(side="right")

        # halaman-halaman di aplikasi
        self.wadah_halaman = tk.Frame(self, bg="#FFFDF9")
        self.wadah_halaman.pack(fill="both", expand=True)

        self.daftar_halaman = {}
        for nama_halaman, kelas_halaman in [
            ("sambutan", HalamanSambutan),
            ("beranda", HalamanBeranda),
            ("detail", HalamanDetail),
            ("keranjang", HalamanKeranjang),
            ("checkout", HalamanCheckout),
            ("QRIS", HalamanQRIS),
            ("sukses", HalamanSukses),
        ]:
            bingkai = kelas_halaman(parent=self.wadah_halaman, pengontrol=self)
            self.daftar_halaman[nama_halaman] = bingkai
            bingkai.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.perbarui_badge_keranjang()
        self.tampilkan_halaman("sambutan")

    # Metode navigasi & pengelolaan data 
    def tampilkan_halaman(self, nama_halaman: str, data_kiriman=None):
        if nama_halaman == "sambutan":
            self.bilah_navigasi.pack_forget()
        else:
            if not self.bilah_navigasi.winfo_ismapped():
                self.bilah_navigasi.pack(fill="x", side="top", before=self.wadah_halaman)

        halaman = self.daftar_halaman[nama_halaman]
        if hasattr(halaman, "saat_ditampilkan"):
            halaman.saat_ditampilkan(data_kiriman)
        halaman.tkraise()
    # menyimpan nama & nomor meja
    def atur_nama_pelanggan(self, nama: str):
        self.nama_pelanggan = nama.strip()
    def atur_nomor_meja(self, no_meja: str):
        self.nomor_meja = no_meja.strip()
    # fungsi tambah pesanan
    def tambah_ke_keranjang(self, item: dict, jumlah: int = 1):
        id_menu = item["id"]
        if id_menu in self.keranjang:
            self.keranjang[id_menu]["jumlah"] += jumlah
        else:
            self.keranjang[id_menu] = {"item": item, "jumlah": jumlah}
        self.perbarui_badge_keranjang()
    # fungsi ubah jumlah pesanan
    def ubah_jumlah_item(self, id_menu: int, selisih: int):
        if id_menu not in self.keranjang:
            return
        jumlah_baru = self.keranjang[id_menu]["jumlah"] + selisih
        if jumlah_baru <= 0:
            del self.keranjang[id_menu]
        else:
            self.keranjang[id_menu]["jumlah"] = jumlah_baru
        self.perbarui_badge_keranjang()
        self.daftar_halaman["keranjang"].saat_ditampilkan()
    # fungsi hitung total harga
    def hitung_total_harga(self) -> int:
        return sum(
            entri["item"]["harga"] * entri["jumlah"]
            for entri in self.keranjang.values()
        )
    # fungsi hitung total item/menu
    def hitung_total_item(self) -> int:
        return sum(entri["jumlah"] for entri in self.keranjang.values())
    # fungsi untuk merubah jumlah yang dimasukkan keranjang (keranjang(0)) menjadi (keranjang(1/2/3))
    def perbarui_badge_keranjang(self):
        self.tombol_keranjang.config(text=f"Keranjang ({self.hitung_total_item()})")
    # fungsi menata ringkasan pesanan
    def buat_pesanan(self, nama_pelanggan: str, metode_pembayaran: str):
        total = self.hitung_total_harga()
        ringkasan_item = [
            {
                "nama": entri["item"]["nama"],
                "harga": entri["item"]["harga"],
                "jumlah": entri["jumlah"],
                "subtotal": entri["item"]["harga"] * entri["jumlah"],
            }
            for entri in self.keranjang.values()
        ]
        kode_pesanan = (
            f"SR-{datetime.now().strftime('%Y%m%d')}-{random.randint(1000, 9999)}"
        )
        self.pesanan_terakhir = {
            "kode_pesanan": kode_pesanan,
            "nomor_meja": self.nomor_meja or "-",
            "waktu_pesan": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "nama_pelanggan": nama_pelanggan.strip(),
            "metode_pembayaran": metode_pembayaran,
            "daftar_item": ringkasan_item,
            "total": total,
        }
        if metode_pembayaran == "QRIS":
            self.pesanan_tertunda = self.pesanan_terakhir
            self.tampilkan_halaman("QRIS")
        else:
            self.selesaikan_pesanan(self.pesanan_terakhir)
    def selesaikan_pesanan(self, data_pesanan: dict = None):
        pesanan = data_pesanan or self.pesanan_tertunda
        if not pesanan:
            return
        self.pesanan_terakhir = pesanan
        self.pesanan_tertunda = None
        simpan_pesanan_ke_file(self.pesanan_terakhir)
        self.keranjang.clear()
        self.perbarui_badge_keranjang()
        self.tampilkan_halaman("sukses")
# ==============================================================================
# BAGIAN 4: HALAMAN INPUT NAMA PELANGGAN & NOMOR MEJA
# ==============================================================================
class HalamanSambutan(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#FFFDF9")
        self.pengontrol = pengontrol

    # banner header di bagian atas layar sambutan
        kepala = tk.Frame(self, bg="#8B1E1E", padx=16, pady=24) 
        kepala.pack(fill="x")

    # logo 
        tk.Label(kepala, text="🍲", bg="#8B1E1E", fg="white", font=("Arial", 44)).pack()
        # nama restoran
        tk.Label(
            kepala,
            text="SELERA RIA",
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 22, "bold"),
        ).pack(pady=(4, 2))
        # # tagline singkat restoran
        tk.Label(
            kepala,
            text="Pesan Praktis, Nikmat Tanpa Antre",
            bg="#8B1E1E",
            fg="#FFE8D6",
            font=("Arial", 11),
        ).pack()

    # kartu formulir input identitas pelanggan dan meja
        kartu = tk.Frame(
            self,
            bg="white",
            padx=20,
            pady=20,
            highlightbackground="#F0E6DD",
            highlightthickness=1,
        )
        kartu.pack(fill="both", expand=True, padx=20, pady=20)
    # kata selamat datang
        tk.Label(
            kartu,
            text="Selamat Datang!",
            bg="white",
            fg="#2B2D42",
            font=("Arial", 18, "bold"),
        ).pack(pady=(8, 4))
    # text diatas kolom input meja
        tk.Label(
            kartu,
            text="Masukkan nomor meja Anda untuk mulai melihat menu.",
            bg="white",
            fg="#6C757D",
            font=("Arial", 10),
            wraplength=320,
            justify="center",
        ).pack(pady=(0, 16))
    # kotak input nama pelanggan dan nomor meja
        kotak_nama = tk.Frame(kartu, bg="#FFF3E6", padx=14, pady=14)
        kotak_meja = tk.Frame(kartu, bg="#FFF3E6", padx=14, pady=14)
        kotak_nama.pack(fill="x", pady=(0, 18))
        kotak_meja.pack(fill="x", pady=(0, 18))

    #nama pelanggan
        tk.Label(
            kotak_nama,
            text="Nama Pelanggan",
            bg="#FFF3E6",
            fg="#8B1E1E",
            font=("Arial", 10, "bold"),
            ).pack()
        self.input_nama = tk.Entry(
            kotak_nama, font=("Arial", 12), justify="center", width=18
            )
        self.input_nama.pack(pady=(8, 0), ipady=4)
    # nomor meja
        tk.Label(
            kotak_meja,
            text="Nomor Meja",
            bg="#FFF3E6",
            fg="#8B1E1E",
            font=("Arial", 10, "bold"),
        ).pack()
        self.input_meja = tk.Entry(
            kotak_meja, font=("Arial", 12), justify="center", width=18
        )
        self.input_meja.pack(pady=(8, 0), ipady=4)

    # # tombol aksi utama untuk masuk ke halaman menu
        tk.Button(
            kartu,
            text="Lihat Daftar Menu  ➔",
            command=self._mulai_pesan,
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 11, "bold"),
            relief="flat",
            pady=10,
        ).pack(fill="x", pady=(0, 10))
    # cek jika kolom nama pelanggan & nomor meja sudah/belum diisi
    def _mulai_pesan(self):
        nama = self.input_nama.get().strip()
        meja = self.input_meja.get().strip()
        if not nama:
            messagebox.showwarning(
                "Nama Pelanggan Kosong", "Silakan masukkan Nama Pelanggan terlebih dahulu."
            )
            return
        if not meja:
            messagebox.showwarning(
                "Nomor Meja Kosong", "Silakan masukkan nomor meja terlebih dahulu."
            )
            return
        self.pengontrol.atur_nama_pelanggan(nama)
        self.pengontrol.atur_nomor_meja(meja)
        self.pengontrol.tampilkan_halaman("beranda")
# ==============================================================================
# BAGIAN 5: HALAMAN MENU
# ==============================================================================
class HalamanBeranda(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#F9F6F0")
        self.pengontrol = pengontrol

    # tampilan bagian atas (halaman menu)
        spanduk = tk.Frame(self, bg="#8B1E1E", padx=14, pady=12) # kotak di belakang nomor meja
        spanduk.pack(fill="x", padx=12, pady=(12, 6))
    # menampilkan nomor meja
        self.label_meja = tk.Label(
            spanduk,
            bg="#8B1E1E",
            fg="#FFF5EE",
            font=("Arial", 9, "bold"),
            anchor="w",
        )
        self.label_meja.pack(fill="x")
    # text di bawah nomor meja 
        tk.Label(
            spanduk,
            text="Pilih Menu Selera Ria",
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 13, "bold"),
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

    # Tombol filter kategori 
        bingkai_kategori = tk.Frame(self, bg="#F9F6F0", padx=12, pady=4)
        bingkai_kategori.pack(fill="x")

        baris_tombol = tk.Frame(bingkai_kategori, bg="#F9F6F0")
        baris_tombol.pack(fill="x")
        self.tombol_kategori = {}
        for kategori in ["Semua", "Nasi", "Mi", "Lauk", "Minuman"]:
            tombol = tk.Button(
                baris_tombol,
                text=kategori,
                command=lambda k=kategori: self.pilih_kategori(k),
                font=("Arial", 9, "bold"),
                padx=10,
                pady=4,
            )
            tombol.pack(side="left", padx=(0, 6))
            self.tombol_kategori[kategori] = tombol

    # Area daftar menu yang bisa di scroll 
        wadah_daftar = tk.Frame(self, bg="#F9F6F0")
        wadah_daftar.pack(fill="both", expand=True, padx=12, pady=8)

        self.kanvas = tk.Canvas(wadah_daftar, bg="#F9F6F0", highlightthickness=0)
        bilah_gulir = ttk.Scrollbar(
            wadah_daftar, orient="vertical", command=self.kanvas.yview
        )
        self.bingkai_daftar_menu = tk.Frame(self.kanvas, bg="#F9F6F0")

    # perbarui area scrollregion setiap kali ukuran daftar menu berubah
        self.bingkai_daftar_menu.bind(
            "<Configure>",
            lambda _event: self.kanvas.configure(
                scrollregion=self.kanvas.bbox("all")
            ),
        )
        self.kanvas.create_window(
            (0, 0), window=self.bingkai_daftar_menu, anchor="nw", width=415
        )
        self.kanvas.configure(yscrollcommand=bilah_gulir.set)

        self.kanvas.pack(side="left", fill="both", expand=True)
        bilah_gulir.pack(side="right", fill="y")

        self.tampilkan_menu()

    # Metode render & interaksi menu
    def pilih_kategori(self, kategori: str):
        self.pengontrol.kategori_terpilih = kategori
        self.tampilkan_menu()

    # merender ulang nomor meja, highlight tombol kategori, dan kartu-kartu item menu
    def tampilkan_menu(self):
        self.label_meja.config(
            text=f"Nomor Meja: {self.pengontrol.nomor_meja or '-'}"
        )
        kategori_aktif = self.pengontrol.kategori_terpilih
        for kategori, tombol in self.tombol_kategori.items():
            if kategori == kategori_aktif:
                tombol.config(bg="#8B1E1E", fg="white")
            else:
                tombol.config(bg="#EAE2D7", 
                fg="#222222")
        
    # bersihkan kartu lama sebelum membangun daftar baru
        for widget in self.bingkai_daftar_menu.winfo_children():
            widget.destroy()

        menu_tersaring = [
            item
            for item in DAFTAR_MENU
            if kategori_aktif == "Semua" or item["kategori"] == kategori_aktif
        ]

        for item in menu_tersaring:
            kartu = tk.Frame(
                self.bingkai_daftar_menu,
                bg="white",
                highlightbackground="#FFFFFF",
                highlightthickness=1,
                padx=12,
                pady=10,
            )
            kartu.pack(fill="x", pady=5)

    # informasi nama, kategori, dan harga di sisi kiri kartu
            sisi_kiri = tk.Frame(kartu, bg="white")
            sisi_kiri.pack(side="left", fill="both", expand=True)

            tk.Label(
                sisi_kiri,
                text=f"{item['nama']}",
                bg="white",
                fg="#222222",
                font=("Arial", 11, "bold"),
                anchor="w",
            ).pack(fill="x")

            tk.Label(
                sisi_kiri,
                text=format_rupiah(item["harga"]),
                bg="white",
                fg="#8B1E1E",
                font=("Arial", 10, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(2, 0))

    # tombol aksi Detail dan + Keranjang di sisi kanan kartu
            sisi_kanan = tk.Frame(kartu, bg="white")
            sisi_kanan.pack(side="right")

            tk.Button(
                sisi_kanan,
                text="Detail",
                command=lambda it=item: self.pengontrol.tampilkan_halaman("detail", it),
                font=("Arial", 9),
                padx=8,
                pady=3,
            ).pack(side="left", padx=(0, 4))

            tk.Button(
                sisi_kanan,
                text="+ Keranjang",
                command=lambda it=item: self._tambah_cepat(it),
                bg="#8B1E1E",
                fg="white",
                font=("Arial", 9, "bold"),
                padx=8,
                pady=3,
                relief="flat",
            ).pack(side="left")

    # menambahkan 1 porsi langsung dari kartu menu dan memberi notifikasi
    def _tambah_cepat(self, item: dict):
        self.pengontrol.tambah_ke_keranjang(item, 1)
        messagebox.showinfo("Keranjang", f"{item['nama']} ditambahkan ke keranjang.")

    def saat_ditampilkan(self, _data_kiriman=None):
        self.tampilkan_menu()
# ==============================================================================
# BAGIAN 6: HALAMAN DETAIL MENU
# ==============================================================================
class HalamanDetail(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#F9F6F0")
        self.pengontrol = pengontrol
        self.var_jumlah = tk.IntVar(value=1)

        kotak = tk.Frame(
            self,
            bg="white",#
            padx=16,
            pady=16,
            highlightbackground="#E2D9CC",
            highlightthickness=1,
        )
        kotak.pack(fill="both", expand=True, padx=12, pady=12)
    # ruang untuk menaruh gambar menu
        self.label_gambar = tk.Label(
            kotak,
            text=" Gambar Menu ",
            bg="#EFE7DC",
            fg="#555555",
            font=("Arial", 10, "italic"),
            height=6,
        )
        self.label_gambar.pack(fill="x", pady=(0, 12))
    # text nama menu
        self.label_judul = tk.Label(
            kotak, text="", bg="white", font=("Arial", 15, "bold"), anchor="w"
        )
        self.label_judul.pack(fill="x")
    # text harga menu
        self.label_harga = tk.Label(
            kotak,
            text="",
            bg="white",
            fg="#8B1E1E",
            font=("Arial", 13, "bold"),
            anchor="w",
        )
        self.label_harga.pack(fill="x", pady=(0, 10))
    # text deskripsi menu
        self.label_deskripsi = tk.Label(
            kotak,
            text="",
            bg="white",
            fg="#333333",
            font=("Arial", 10),
            wraplength=380,
            justify="left",
            anchor="w",
        )
        self.label_deskripsi.pack(fill="x", pady=(4, 16))

    # pengaturan jumlah pesanan 
        baris_jumlah = tk.Frame(kotak, bg="white")
        baris_jumlah.pack(fill="x", pady=(0, 16))
        tk.Label(
            baris_jumlah, text="Jumlah Pesanan:", bg="white", font=("Arial", 10, "bold")
        ).pack(side="left")

        tk.Button(
            baris_jumlah, text="-", width=3, command=lambda: self._ubah_jumlah(-1)
        ).pack(side="left", padx=(10, 4))
        tk.Label(
            baris_jumlah,
            textvariable=self.var_jumlah,
            bg="white",
            font=("Arial", 11, "bold"),
            width=4,
        ).pack(side="left")
        tk.Button(
            baris_jumlah, text="+", width=3, command=lambda: self._ubah_jumlah(1)
        ).pack(side="left", padx=(4, 0))
    # tombol untuk memasukkan ke keranjang 
        tk.Button(
            kotak,
            text="Tambah ke Keranjang",
            command=self._tambah_pesanan,
            bg="#2E7D32",
            fg="white",
            font=("Arial", 11, "bold"),
            pady=8,
            relief="flat",
        ).pack(fill="x", pady=(0, 8))
    # tombol untuk kembali ke menu awal 
        tk.Button(
            kotak,
            text="Kembali ke Menu",
            command=lambda: self.pengontrol.tampilkan_halaman("beranda"),
            font=("Arial", 10),
            pady=6,
        ).pack(fill="x")

    # --- Metode pengatur jumlah & penyimpanan ---
    def _ubah_jumlah(self, selisih: int):
        nilai = max(1, self.var_jumlah.get() + selisih)
        self.var_jumlah.set(nilai)
    # fungsi yang membuat setelah tombol 'tambah keranjang' di pencet langsung kembali ke mennu awal
    def _tambah_pesanan(self):
        if self.item_saat_ini:
            self.pengontrol.tambah_ke_keranjang(
                self.item_saat_ini, self.var_jumlah.get()
            )
            messagebox.showinfo(
                "Berhasil", "Pesanan telah ditambahkan ke keranjang."
            )
            self.pengontrol.tampilkan_halaman("beranda")
    # tanpilan di halaman detail menu
    def saat_ditampilkan(self, data_kiriman=None):
        if not data_kiriman:
            return
        self.item_saat_ini = data_kiriman
        self.var_jumlah.set(1)

        foto = muat_gambar(data_kiriman.get("gambar", ""), 360, 150)
        if foto:
            self.gambar_detail = foto
            self.label_gambar.config(
                image=self.gambar_detail, text="", height=foto.height()
            )
        else:
            self.gambar_detail = None
            self.label_gambar.config(
                image="",
                text=f"[ Gambar belum tersedia: {data_kiriman['nama']} ]",
                height=7,
            )

        self.label_judul.config(text=data_kiriman["nama"])
        self.label_harga.config(text=format_rupiah(data_kiriman["harga"]))
        self.label_deskripsi.config(text=data_kiriman["deskripsi"])
# ==============================================================================
# BAGIAN 7: HALAMAN KERANJANG BELANJA
# ==============================================================================
class HalamanKeranjang(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#F9F6F0")
        self.pengontrol = pengontrol
        # judul halaman 
        tk.Label(
            self,
            text="Keranjang Belanja",
            bg="#F9F6F0",
            font=("Arial", 14, "bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 6))
    # bingkai permenu (kotak belakang pesanan)
        self.bingkai_item = tk.Frame(self, bg="#F9F6F0")
        self.bingkai_item.pack(fill="both", expand=True, padx=12)

    # fitur yang di bawah (total harga & tombol checkout)
    # bingkai 
        kaki = tk.Frame(
            self,
            bg="white",
            padx=14,
            pady=12,
            highlightbackground="#E2D9CC",
            highlightthickness=1,
        )
        kaki.pack(fill="x", padx=12, pady=12)
    # text total harga
        self.label_total = tk.Label(
            kaki,
            text="Total Harga: Rp 0",
            bg="white",
            fg="#8B1E1E",
            font=("Arial", 12, "bold"),
            anchor="w",
        )
        self.label_total.pack(fill="x", pady=(0, 8))
    # tombol 'lanjut cekout'
        self.tombol_checkout = tk.Button(
            kaki,
            text="Lanjut ke Checkout",
            command=self._ke_checkout,
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 11, "bold"),
            pady=8,
            relief="flat",
        )
        self.tombol_checkout.pack(fill="x")

    # fungsi agar lanjut ke halaman selanjutnya
    def _ke_checkout(self):
        if not self.pengontrol.keranjang:
            messagebox.showwarning(     # muncul peringatan bahwa kerangjang kosong
                "Keranjang Kosong", "Pilih menu terlebih dahulu sebelum checkout."
            )
            return
        self.pengontrol.tampilkan_halaman("checkout")
    # tampilan di halaman keranjang
    def saat_ditampilkan(self, _data_kiriman=None):
        for widget in self.bingkai_item.winfo_children():
            widget.destroy()

        if not self.pengontrol.keranjang:
            tk.Label(
                self.bingkai_item,
                text="Keranjang masih kosong.",
                bg="#F9F6F0",
                fg="#666666",
                font=("Arial", 11),
            ).pack(pady=40)
            self.tombol_checkout.config(state="disabled")
        else:
            self.tombol_checkout.config(state="normal")
            for id_menu, entri in self.pengontrol.keranjang.items():
                item = entri["item"]
                jumlah = entri["jumlah"]
                subtotal = item["harga"] * jumlah
    # memanggil bingkai menu untuk ditampilkan
                baris = tk.Frame(
                    self.bingkai_item,
                    bg="white",
                    padx=10,
                    pady=8,
                )
                baris.pack(fill="x", pady=4)
    # text di dalam bingkai 
                tk.Label(
                    baris,
                    text=f"{item['nama']} ({format_rupiah(item['harga'])})",
                    bg="white",
                    font=("Arial", 10, "bold"),
                    anchor="w",
                ).pack(fill="x")
    # untuk text dan tombol di dalam bingkai 
                bagian_bawah = tk.Frame(baris, bg="white")
                bagian_bawah.pack(fill="x", pady=(4, 0))
    # text total nominal per item
                tk.Label(
                    bagian_bawah,
                    text=f"Subtotal: {format_rupiah(subtotal)}",
                    bg="white",
                    fg="#333333",
                    font=("Arial", 10),
                ).pack(side="left")
    # tombol + utuk menambah jummlah menu
                tk.Button(
                    bagian_bawah,
                    text="+",
                    width=2,
                    command=lambda mid=id_menu: self.pengontrol.ubah_jumlah_item(
                        mid, 1
                    ),
                ).pack(side="right")
    # angka ditengah +- bisa berubah ketika ditambah/ dikurang
                tk.Label(
                    bagian_bawah,
                    text=str(jumlah),
                    bg="white",
                    width=3,
                    font=("Arial", 10, "bold"),
                ).pack(side="right")
    # tombol - utuk menguurangi jummlah menu
                tk.Button(
                    bagian_bawah,
                    text="-",
                    width=2,
                    command=lambda mid=id_menu: self.pengontrol.ubah_jumlah_item(
                        mid, -1
                    ),
                ).pack(side="right")

        self.label_total.config(
            text=f"Total Harga: {format_rupiah(self.pengontrol.hitung_total_harga())}"
        )
# ==============================================================================
# BAGIAN 8: HALAMAN CHECKOUT & PEMBAYARAN
# ==============================================================================
class HalamanCheckout(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#F9F6F0")
        self.pengontrol = pengontrol
        # judul halaman
        tk.Label(
            self,
            text="Checkout Pesanan",
            bg="#F9F6F0",
            font=("Arial", 14, "bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(12, 6))
        # bingkai untuk ringkasan pesanan
        kartu = tk.Frame(
            self,
            bg="white",
            padx=14,
            pady=14,
            highlightbackground="#E2D9CC",
            highlightthickness=1, # tebal garis pada kotak
        )
        kartu.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # bagian ringkasan identitas pelanggan, meja, dan daftar item
        tk.Label(
            kartu,
            text="Ringkasan Pesanan:",
            bg="white",
            font=("Arial", 10, "bold"),
            anchor="w",
        ).pack(fill="x")
        self.label_ringkasan = tk.Label(
            kartu,
            text="",
            bg="#FAF7F2",
            fg="#222222",
            font=("Arial", 9),
            justify="left",
            anchor="nw",
            padx=8,
            pady=8,
        )
        self.label_ringkasan.pack(fill="x", pady=(4, 12))

    # pilihan metode pembayaran
        tk.Label(
            kartu,
            text="Metode Pembayaran:",
            bg="white",
            font=("Arial", 10, "bold"),
            anchor="w",
        ).pack(fill="x")
        self.var_pembayaran = tk.StringVar(value="Tunai")
        for metode in ["QRIS"]:
            tk.Radiobutton( # tombol ceklist lingkaran
                kartu,
                text=metode,
                variable=self.var_pembayaran,
                value=metode,
                bg="white",
                font=("Arial", 10),
                anchor="w",
            ).pack(fill="x")

    # total akhir yang harus dibayar
        self.label_total_checkout = tk.Label(
            kartu,
            text="",
            bg="white",
            fg="#8B1E1E",
            font=("Arial", 12, "bold"),
            anchor="w",
        )
        self.label_total_checkout.pack(fill="x", pady=(12, 10))

        tk.Button(
            kartu,
            text="Konfirmasi & Buat Pesanan",
            command=self._kirim_pesanan,
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 11, "bold"),
            pady=8,
            relief="flat",
        ).pack(fill="x", pady=(0, 6))

    # tombol konfirmasi pembuatan pesanan
        tk.Button(
            kartu,
            text="Kembali ke Keranjang",
            command=lambda: self.pengontrol.tampilkan_halaman("keranjang"),
            font=("Arial", 10),
            pady=6,
        ).pack(fill="x")

    # metode validasi & pengajuan pesanan
    def _kirim_pesanan(self):
        nama = (self.pengontrol.nama_pelanggan or "").strip() # memanggil (nama) yang udah di simpan di class utama apk
        if not nama:
            messagebox.showwarning(
                "Data Belum Lengkap", "Silakan isi nama pelanggan terlebih dahulu."
            )
            return
        if not self.pengontrol.keranjang:
            messagebox.showwarning(
                "Keranjang Kosong", "Tidak ada item untuk diproses."
            )
            return
        self.pengontrol.buat_pesanan(nama, self.var_pembayaran.get())

    def saat_ditampilkan(self, _data_kiriman=None):
        nama_tampil = self.pengontrol.nama_pelanggan or "-"
        meja_tampil = self.pengontrol.nomor_meja or "-"
        baris_ringkasan = [f"Pelanggan: {nama_tampil} | Meja: {meja_tampil}"]
        for entri in self.pengontrol.keranjang.values():
            item = entri["item"]
            jumlah = entri["jumlah"]
            baris_ringkasan.append(
                f"- {item['nama']} x{jumlah} = {format_rupiah(item['harga'] * jumlah)}"
            )
        self.label_ringkasan.config(
            text="\n".join(baris_ringkasan)
            if baris_ringkasan
            else "- Tidak ada pesanan"
        )
        self.label_total_checkout.config(
            text=f"Total Pembayaran: {format_rupiah(self.pengontrol.hitung_total_harga())}"
        )
# ==============================================================================
# BAGIAN 9: HALAMAN KODE QRIS
# ==============================================================================
class HalamanQRIS(tk.Frame):

  def __init__(self, parent, pengontrol: AplikasiSeleraRia):
    super().__init__(parent, bg="#F9F6F0")
    self.pengontrol = pengontrol
    self.gambar_qris = "gambar menu/gambar_QRIS.jpeg"  # Simpan referensi foto QRIS
    # judul halaman
    tk.Label(
        self,
        text="Pembayaran QRIS",
        bg="#F9F6F0",
        font=("Arial", 14, "bold"),
        anchor="w",
    ).pack(fill="x", padx=12, pady=(12, 6))
    # bingkai untuk menampilkan QRIS dan informasi pesanan
    kartu = tk.Frame(
        self,
        bg="white",
        padx=16,
        pady=16,
        highlightbackground="#E2D9CC",
        highlightthickness=1,
    )
    kartu.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    tk.Label(
        kartu,
        text="Scan Kode QR Selera Ria",
        bg="white",
        fg="#8B1E1E",
        font=("Arial", 13, "bold"),
    ).pack()
    # informasi kode pesanan, meja, dan nama pelanggan
    self.label_info_qr = tk.Label(
        kartu,
        text="",
        bg="white",
        fg="#555555",
        font=("Arial", 9),
        justify="center",
    )
    self.label_info_qr.pack(pady=(4, 10))

    # Label khusus untuk menampilkan foto QRIS
    self.label_gambar_qr = tk.Label(
        kartu,
        text="[ Foto QRIS ]",
        bg="#FAF7F2",
        fg="#555555",
        font=("Arial", 10, "italic"),
    )
    self.label_gambar_qr.pack(pady=(0, 10))
    # nominal pembayaran yang harus ditransfer
    self.label_nominal_qr = tk.Label(
        kartu,
        text="Total: Rp 0",
        bg="white",
        fg="#8B1E1E",
        font=("Arial", 12, "bold"),
    )
    self.label_nominal_qr.pack(pady=(0, 14))
    # konfirmasi bahwa pelanggan sudah melakukan pembayaran QRIS
    tk.Button(
        kartu,
        text="Saya Sudah Bayar",
        command=lambda: self.pengontrol.selesaikan_pesanan(),
        bg="#2E7D32",
        fg="white",
        font=("Arial", 11, "bold"),
        pady=8,
        relief="flat",
    ).pack(fill="x", pady=(0, 6))
    # kembali ke halaman checkout bila ingin mengubah metode/meninjau ulang
    tk.Button(
        kartu,
        text="Kembali ke Checkout",
        command=lambda: self.pengontrol.tampilkan_halaman("checkout"),
        font=("Arial", 10),
        pady=6,
    ).pack(fill="x")
    # memuat info pesanan tertunda serta menampilkan gambar QRIS saat halaman dibuka
  def saat_ditampilkan(self, _data_kiriman=None):
    pesanan = self.pengontrol.pesanan_tertunda
    if not pesanan:
      return

    self.label_info_qr.config(
        text=(
            f"Kode: {pesanan['kode_pesanan']}\nMeja: {pesanan['nomor_meja']} |"
            f" {pesanan['nama_pelanggan']}"
        )
    )
    self.label_nominal_qr.config(
        text=f"Total Bayar: {format_rupiah(pesanan['total'])}"
    )

    foto = muat_gambar(FILE_QRIS, 200, 200)
    if foto:
      self.gambar_qris = foto
      self.label_gambar_qr.config(image=self.gambar_qris, text="")
    else:
      self.gambar_qris = None
      self.label_gambar_qr.config(
          image="", text=f"[ File QRIS tidak ditemukan: {FILE_QRIS} ]"
      )
# ==============================================================================
# BAGIAN 10: HALAMAN KONFIRMASI PESANAN BERHASIL
# ==============================================================================
class HalamanSukses(tk.Frame):
    def __init__(self, parent, pengontrol: AplikasiSeleraRia):
        super().__init__(parent, bg="#F9F6F0")
        self.pengontrol = pengontrol

        kartu = tk.Frame(
            self,
            bg="white",
            padx=18,
            pady=20,
            highlightbackground="#E2D9CC",
            highlightthickness=1,
        )
        kartu.pack(fill="both", expand=True, padx=12, pady=12)

        tk.Label(
            kartu,
            text="Pesanan Berhasil!",
            bg="white",
            fg="#2E7D32",
            font=("Arial", 16, "bold"),
        ).pack(pady=(10, 6))
    # menampilkan nomor/kode pesanan unik
        self.label_kode_pesanan = tk.Label(
            kartu,
            text="",
            bg="white",
            fg="#222222",
            font=("Arial", 11, "bold"),
        )
        self.label_kode_pesanan.pack(pady=(0, 12))
    # menampilkan detail meja, pelanggan, metode pembayaran, dan daftar menu
        self.label_rincian = tk.Label(
            kartu,
            text="",
            bg="#FAF7F2",
            fg="#333333",
            font=("Arial", 10),
            justify="left",
            anchor="nw",
            padx=10,
            pady=10,
        )
        self.label_rincian.pack(fill="x", pady=(0, 12))
    # menampilkan total akhir yang dibayarkan
        self.label_total_bayar = tk.Label(
            kartu,
            text="",
            bg="white",
            fg="#8B1E1E",
            font=("Arial", 13, "bold"),
        )
        self.label_total_bayar.pack(pady=(0, 18))
    # tombol untuk melakukan pemesanan baru dengan meja/pelanggan yang sama
        tk.Button(
            kartu,
            text="Pesan Lagi",
            command=lambda: self.pengontrol.tampilkan_halaman("beranda"),
            bg="#8B1E1E",
            fg="white",
            font=("Arial", 11, "bold"),
            pady=8,
            relief="flat",
        ).pack(fill="x")
   # tombol kembali ke layar sambutan awal     
        tk.Button(
            kartu,
            text="Selesai",
            command=lambda:self.pengontrol.tampilkan_halaman("sambutan"),
            bg="#C0C0C0",
            fg="white",
            font=("Arial", 11, "bold"),
            pady=8,
            relief="flat",
        ).pack(fill="x")
    # mengisi struk ringkasan dari data pesanan_terakhir
    def saat_ditampilkan(self, _data_kiriman=None):
        pesanan = self.pengontrol.pesanan_terakhir
        if not pesanan:
            return
        self.label_kode_pesanan.config(
            text=f"Nomor Pesanan: {pesanan['kode_pesanan']}"
        )
        teks_item = "\n".join(
            f"• {item['nama']} ({item['jumlah']}x) - {format_rupiah(item['subtotal'])}"
            for item in pesanan["daftar_item"]
        )
        self.label_rincian.config(
            text=(
                f"Nomor Meja     : {pesanan['nomor_meja']}\n"
                f"Nama Pelanggan : {pesanan['nama_pelanggan']}\n"
                f"Metode Bayar   : {pesanan['metode_pembayaran']}\n\n"
                f"Rincian Menu:\n{teks_item}"
            )
        )
        self.label_total_bayar.config(
            text=f"Total Pembayaran: {format_rupiah(pesanan['total'])}"
        )
# ==============================================================================
# BAGIAN 11: EKSEKUSI PROGRAM
# ==============================================================================
if __name__ == "__main__":
    aplikasi = AplikasiSeleraRia()
    aplikasi.mainloop()