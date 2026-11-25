from src.feature_extraction.ekstraksi_hsv import ekstraksi_hsv
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageTk

from src.segmentation.segmentasi_v8 import segmentasi_v8
from src.feature_extraction.ekstraksi_rgb import ekstraksi_rgb
from src.histogram.histogram_rgb import hitung_histogram_rgb
from src.histogram.histogram_hsv import hitung_histogram_hsv
from src.histogram.perbandingan_kemiripan import bandingkan_kemiripan

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


class KopiLensApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KopiLens - Coffee Bean Color Analysis")
        self.root.geometry("1250x850")
        self.root.minsize(1050, 700)
        self.root.configure(bg="#F5EFE6")

        self.image_path = None
        self.original_image = None
        self.preview_image = None
        self.tab_images = []

        # Palet warna
        self.brown = "#4B2E24"
        self.dark_brown = "#2F1B14"
        self.cream = "#F5EFE6"
        self.white = "#FFFFFF"
        self.gold = "#C49A6C"
        self.gray = "#786D65"

        self.create_header()
        self.create_main_content()
        self.create_footer()

    # ==================================================
    # HEADER
    # ==================================================
    def create_header(self):
        header = tk.Frame(self.root, bg=self.dark_brown, height=85)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="KopiLens",
            font=("Segoe UI", 25, "bold"),
            fg=self.white,
            bg=self.dark_brown
        ).pack(anchor="w", padx=30, pady=(12, 0))

        tk.Label(
            header,
            text="Coffee Bean Color Analysis System",
            font=("Segoe UI", 10),
            fg="#D8C4B2",
            bg=self.dark_brown
        ).pack(anchor="w", padx=32)

    # ==================================================
    # KONTEN UTAMA
    # ==================================================
    def create_main_content(self):
        main = tk.Frame(self.root, bg=self.cream)
        main.pack(fill="both", expand=True, padx=25, pady=15)

        tk.Label(
            main,
            text="Analisis Warna Biji Kopi",
            font=("Segoe UI", 19, "bold"),
            fg=self.brown,
            bg=self.cream
        ).pack(anchor="w")

        tk.Label(
            main,
            text="Unggah gambar biji kopi, lalu jalankan segmentasi dan ekstraksi warna.",
            font=("Segoe UI", 10),
            fg=self.gray,
            bg=self.cream
        ).pack(anchor="w", pady=(3, 12))

        content = tk.Frame(main, bg=self.cream)
        content.pack(fill="both", expand=True)

        self.create_preview_panel(content)
        self.create_info_panel(content)

    # ==================================================
    # PANEL KIRI: PREVIEW DAN HASIL
    # ==================================================
    def create_preview_panel(self, parent):
        panel = tk.Frame(
            parent,
            bg=self.white,
            highlightbackground="#DED2C5",
            highlightthickness=1
        )
        panel.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(0, 10)
        )

        # Baris atas: judul di kiri, tombol di kanan.
        # Semua tetap berada di dalam kotak panel pratinjau.
        top_bar = tk.Frame(panel, bg=self.white)
        top_bar.pack(fill="x", padx=18, pady=(12, 10))

        tk.Label(
            top_bar,
            text="Pratinjau dan Hasil Segmentasi",
            font=("Segoe UI", 14, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(side="left", anchor="w")

        button_frame = tk.Frame(top_bar, bg=self.white)
        button_frame.pack(side="right", anchor="e")

        self.upload_button = tk.Button(
            button_frame,
            text="+ Pilih Gambar",
            command=self.choose_image,
            font=("Segoe UI", 9, "bold"),
            bg=self.brown,
            fg=self.white,
            activebackground=self.gold,
            activeforeground=self.white,
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=7
        )
        self.upload_button.pack(side="left", padx=(0, 6))

        self.process_button = tk.Button(
            button_frame,
            text="▶ Proses Segmentasi",
            command=self.process_segmentation,
            font=("Segoe UI", 9, "bold"),
            bg=self.gold,
            fg=self.dark_brown,
            activebackground="#D5B58F",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=7,
            state="disabled"
        )
        self.process_button.pack(side="left")

        self.preview_area = tk.Label(
            panel,
            text="Belum ada gambar\n\nSilakan pilih gambar biji kopi",
            font=("Segoe UI", 12),
            fg=self.gray,
            bg="#F8F5F1",
            justify="center"
        )
        self.preview_area.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 14)
        )

    # ==================================================
    # PANEL KANAN: DIBUAT SCROLLABLE
    # ==================================================
    def create_info_panel(self, parent):
        outer_panel = tk.Frame(
            parent,
            bg=self.white,
            width=310,
            highlightbackground="#DED2C5",
            highlightthickness=1
        )
        outer_panel.pack(side="right", fill="y", padx=(10, 0))
        outer_panel.pack_propagate(False)

        # Canvas + scrollbar supaya seluruh informasi bisa digulir
        canvas = tk.Canvas(
            outer_panel,
            bg=self.white,
            highlightthickness=0,
            width=290
        )
        scrollbar = ttk.Scrollbar(
            outer_panel,
            orient="vertical",
            command=canvas.yview
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        panel = tk.Frame(canvas, bg=self.white)
        window_id = canvas.create_window(
            (0, 0),
            window=panel,
            anchor="nw",
            width=285
        )

        def update_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def resize_inner_frame(event):
            canvas.itemconfigure(window_id, width=event.width)

        panel.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", resize_inner_frame)

        # Informasi gambar
        tk.Label(
            panel,
            text="Informasi Gambar",
            font=("Segoe UI", 14, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(12, 12))

        self.name_label = self.create_info_row(panel, "Nama File", "-")
        self.size_label = self.create_info_row(panel, "Resolusi", "-")
        self.format_label = self.create_info_row(panel, "Format", "-")
        self.status_label = self.create_info_row(
            panel, "Status", "Menunggu gambar"
        )

        self.add_separator(panel)

        # Tahapan analisis
        tk.Label(
            panel,
            text="Tahapan Analisis",
            font=("Segoe UI", 12, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(8, 6))

        stages = [
            "1. Upload gambar",
            "2. Preprocessing",
            "3. Segmentasi objek (V8)",
            "4. Ekstraksi RGB dan HSV",
            "5. Histogram warna",
            "6. Perbandingan kemiripan histogram",
            "7. Hasil analisis"
        ]

        for stage in stages:
            tk.Label(
                panel,
                text=stage,
                font=("Segoe UI", 9),
                fg=self.gray,
                bg=self.white
            ).pack(anchor="w", padx=18, pady=2)

        self.add_separator(panel)

        # Hasil RGB
        tk.Label(
            panel,
            text="Hasil Ekstraksi RGB",
            font=("Segoe UI", 12, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(8, 8))

        self.rgb_result_label = tk.Label(
            panel,
            text="Belum ada hasil ekstraksi",
            font=("Segoe UI", 10),
            fg=self.gray,
            bg=self.white,
            justify="left"
        )
        self.rgb_result_label.pack(anchor="w", padx=18, pady=(0, 8))

        self.add_separator(panel)

        tk.Label(
            panel,
            text="Hasil Ekstraksi HSV",
            font=("Segoe UI", 12, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(8, 8))

        self.hsv_result_label = tk.Label(
            panel,
            text="Belum ada hasil ekstraksi",
            font=("Segoe UI", 10),
            fg=self.gray,
            bg=self.white,
            justify="left"
        )
        self.hsv_result_label.pack(anchor="w", padx=18, pady=(0, 8))

        self.add_separator(panel)

        tk.Label(
            panel,
            text="Informasi Jumlah Piksel",
            font=("Segoe UI", 12, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(8, 8))

        self.pixel_count_label = tk.Label(
            panel,
            text="Belum ada data piksel",
            font=("Segoe UI", 10),
            fg=self.gray,
            bg=self.white,
            justify="left"
        )
        self.pixel_count_label.pack(anchor="w", padx=18, pady=(0, 8))


        self.add_separator(panel)

        tk.Label(
            panel,
            text="Hasil Analisis Tingkat Roasting",
            font=("Segoe UI", 12, "bold"),
            fg=self.brown,
            bg=self.white
        ).pack(anchor="w", padx=16, pady=(8, 8))

        self.similarity_result_label = tk.Label(
            panel,
            text="Belum ada hasil perbandingan",
            font=("Segoe UI", 9),
            fg=self.gray,
            bg=self.white,
            justify="left",
            wraplength=250
        )
        self.similarity_result_label.pack(
            anchor="w", padx=18, pady=(0, 8)
        )

        self.add_separator(panel)

        tk.Label(
            panel,
            text=(
                "Catatan: hasil segmentasi bergantung pada posisi dan "
                "kondisi objek pada gambar."
            ),
            font=("Segoe UI", 8),
            fg=self.gray,
            bg=self.white,
            wraplength=250,
            justify="left"
        ).pack(anchor="w", padx=16, pady=(8, 15))

        # Scroll dengan roda mouse saat kursor berada di panel kanan
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda event: canvas.bind_all(
            "<MouseWheel>", on_mousewheel
        ))
        canvas.bind("<Leave>", lambda event: canvas.unbind_all(
            "<MouseWheel>"
        ))

    def add_separator(self, parent):
        tk.Frame(
            parent,
            bg="#E8DED4",
            height=1
        ).pack(fill="x", padx=16, pady=10)

    def create_info_row(self, parent, title, value):
        container = tk.Frame(parent, bg=self.white)
        container.pack(fill="x", padx=16, pady=4)

        tk.Label(
            container,
            text=title,
            font=("Segoe UI", 9),
            fg=self.gray,
            bg=self.white
        ).pack(anchor="w")

        label = tk.Label(
            container,
            text=value,
            font=("Segoe UI", 10, "bold"),
            fg=self.brown,
            bg=self.white,
            wraplength=245,
            justify="left"
        )
        label.pack(anchor="w", pady=(1, 0))
        return label

    # ==================================================
    # FOOTER
    # ==================================================
    def create_footer(self):
        footer = tk.Frame(
            self.root,
            bg=self.dark_brown,
            height=35
        )
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text="KopiLens | Digital Image Processing",
            font=("Segoe UI", 9),
            fg="#D8C4B2",
            bg=self.dark_brown
        ).pack(pady=8)

    # ==================================================
    # PILIH GAMBAR
    # ==================================================
    def choose_image(self):
        path = filedialog.askopenfilename(
            title="Pilih Gambar Biji Kopi",
            filetypes=[
                ("Image Files", "*.png *.jpg *.jpeg *.bmp"),
                ("All Files", "*.*")
            ]
        )

        if not path:
            return

        try:
            image = Image.open(path).convert("RGB")

            self.image_path = Path(path)
            self.original_image = image

            # Jika sebelumnya hasil tab tampil, hapus dan tampilkan preview
            if hasattr(self, "result_notebook"):
                self.result_notebook.destroy()
                del self.result_notebook

            self.preview_area.pack(
                fill="both",
                expand=True,
                padx=18,
                pady=(0, 10)
            )

            self.show_preview(image)

            width, height = image.size
            self.name_label.config(text=self.image_path.name)
            self.size_label.config(text=f"{width} x {height} piksel")
            self.format_label.config(
                text=self.image_path.suffix.upper().replace(".", "")
            )
            self.status_label.config(
                text="Gambar berhasil dimuat",
                fg="#287A46"
            )
            self.rgb_result_label.config(
                text="Menunggu proses segmentasi",
                fg=self.gray
            )
            self.process_button.config(state="normal")

        except Exception as error:
            messagebox.showerror(
                "Kesalahan",
                f"Gagal membuka gambar:\n{error}"
            )

    def show_preview(self, image):
        preview = image.copy()
        preview.thumbnail((700, 460))
        self.preview_image = ImageTk.PhotoImage(preview)
        self.preview_area.config(
            image=self.preview_image,
            text=""
        )

    # ==================================================
    # PROSES SEGMENTASI DAN EKSTRAKSI RGB
    # ==================================================
    def process_segmentation(self):
        if self.image_path is None:
            messagebox.showwarning(
                "Peringatan",
                "Pilih gambar terlebih dahulu."
            )
            return

        try:
            self.status_label.config(
                text="Sedang memproses...",
                fg="#A36B18"
            )
            self.root.update_idletasks()

            # Baca gambar dengan OpenCV (format BGR)
            image_bgr = cv2.imread(str(self.image_path))
            if image_bgr is None:
                raise ValueError(
                    "Gambar tidak dapat dibaca oleh OpenCV."
                )

            # Jalankan Segmentasi V8
            results = segmentasi_v8(image_bgr)

            # Ekstraksi RGB hanya dari piksel objek pada mask final
            rgb_features = ekstraksi_rgb(
                image_bgr,
                results["mask_final"]
            )

            # Ekstraksi HSV
            hsv_features = ekstraksi_hsv(
                image_bgr,
                results["mask_final"]
            )

            # Hitung histogram RGB dan HSV dari objek pada mask final
            histogram_rgb = hitung_histogram_rgb(
                image_bgr,
                results["mask_final"]
            )
            histogram_hsv = hitung_histogram_hsv(
                image_bgr,
                results["mask_final"]
            )


            similarity = bandingkan_kemiripan(
                image_bgr,
                results["mask_final"]
            )

            # Tampilkan hasil RGB di panel kanan
            self.rgb_result_label.config(
                text=(
                    f"Red (R)   : {rgb_features['R']}\n"
                    f"Green (G) : {rgb_features['G']}\n"
                    f"Blue (B)  : {rgb_features['B']}"
                ),
                fg=self.brown
            )

            # Tampilkan hasil ekstraksi HSV
            self.hsv_result_label.config(
                text=(
                    f"Hue (H)        : {hsv_features['H']}\n"
                    f"Saturation (S) : {hsv_features['S']}\n"
                    f"Value (V)      : {hsv_features['V']}"
                ),
                fg=self.brown
            )

            # Hitung piksel objek dan latar belakang dari mask final
            mask_final = results["mask_final"]
            total_pixels = int(mask_final.size)
            object_pixels = int(np.count_nonzero(mask_final))
            background_pixels = total_pixels - object_pixels

            self.pixel_count_label.config(
                text=(
                    f"Total piksel gambar     : {total_pixels:,}\n"
                    f"Piksel biji kopi        : {object_pixels:,}\n"
                    f"Piksel latar belakang  : {background_pixels:,}"
                ).replace(",", "."),
                fg=self.brown
            )

            kategori_terdekat = similarity["kategori_terdekat"]
            teks_similarity = (
                f"Kategori terdekat: {kategori_terdekat}\n"
                f"Skor kemiripan HSV: "
                f"{similarity['skor_tertinggi']:.2f}%\n\n"
                "Rincian skor Histogram Intersection HSV:\n"
            )

            for kategori in ["Green", "Light", "Medium", "Dark"]:
                nilai = similarity["hasil"][kategori]
                teks_similarity += (
                    f"{kategori}: {nilai['HSV']:.2f}%\n"
                )

            teks_similarity += (
                "\nCatatan: skor kemiripan bukan probabilitas "
                "atau jaminan tingkat akurasi."
            )

            self.similarity_result_label.config(
                text=teks_similarity,
                fg=self.brown
            )

            # Siapkan enam tampilan hasil segmentasi
            display_items = [
                (
                    "Gambar Asli",
                    cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
                ),
                ("Jarak LAB A-B", results["jarak_ab"]),
                ("Kandidat Otsu", results["kandidat"]),
                ("Mask GrabCut", results["mask_grabcut"]),
                ("Mask Final", results["mask_final"]),
                (
                    "Hasil Segmentasi",
                    cv2.cvtColor(
                        results["hasil"],
                        cv2.COLOR_BGR2RGB
                    )
                )
            ]

            self.show_result_tabs(
                display_items,
                histogram_rgb,
                histogram_hsv
            )

            self.status_label.config(
                text="Analisis segmentasi, RGB, HSV, histogram, dan kemiripan berhasil",
                fg="#287A46"
            )

        except Exception as error:
            self.status_label.config(
                text="Proses gagal",
                fg="#B3261E"
            )
            messagebox.showerror(
                "Kesalahan Proses",
                "Terjadi kesalahan saat menjalankan segmentasi "
                "atau analisis warna:\n\n"
                f"{error}"
            )

    # ==================================================
    # TAMPILKAN HASIL DALAM TAB
    # ==================================================
    def show_result_tabs(self, display_items, histogram_rgb, histogram_hsv):
        if hasattr(self, "result_notebook"):
            self.result_notebook.destroy()

        self.preview_area.pack_forget()

        self.result_notebook = ttk.Notebook(
            self.preview_area.master
        )
        self.result_notebook.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 10)
        )

        self.tab_images.clear()

        for title, array in display_items:
            tab = tk.Frame(
                self.result_notebook,
                bg="#F8F5F1"
            )
            self.result_notebook.add(tab, text=title)

            # Ubah array OpenCV/NumPy menjadi gambar PIL
            if array.ndim == 2:
                pil_image = Image.fromarray(
                    array.astype(np.uint8)
                ).convert("RGB")
            else:
                pil_image = Image.fromarray(
                    array.astype(np.uint8)
                ).convert("RGB")

            pil_image.thumbnail((750, 480))
            photo = ImageTk.PhotoImage(pil_image)
            self.tab_images.append(photo)

            image_label = tk.Label(
                tab,
                image=photo,
                bg="#F8F5F1"
            )
            image_label.pack(
                expand=True,
                padx=10,
                pady=10
            )

            tk.Label(
                tab,
                text=title,
                font=("Segoe UI", 10, "bold"),
                fg=self.brown,
                bg="#F8F5F1"
            ).pack(pady=(0, 10))

        # ==================================================
        # TAB HISTOGRAM RGB
        # ==================================================
        rgb_tab = tk.Frame(self.result_notebook, bg="#F8F5F1")
        self.result_notebook.add(rgb_tab, text="Histogram RGB")

        rgb_figure = Figure(figsize=(8, 5), dpi=100)
        rgb_axis = rgb_figure.add_subplot(111)

        rgb_axis.plot(histogram_rgb["R"], color="red", label="Red (R)")
        rgb_axis.plot(histogram_rgb["G"], color="green", label="Green (G)")
        rgb_axis.plot(histogram_rgb["B"], color="blue", label="Blue (B)")

        rgb_axis.set_title("Histogram Warna RGB Biji Kopi")
        rgb_axis.set_xlabel("Intensitas Warna (0-255)")
        rgb_axis.set_ylabel("Frekuensi Piksel")
        rgb_axis.set_xlim(0, 255)
        rgb_axis.legend()
        rgb_axis.grid(alpha=0.3)
        rgb_figure.tight_layout()

        rgb_canvas = FigureCanvasTkAgg(rgb_figure, master=rgb_tab)
        rgb_canvas.draw()
        rgb_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )
        self.tab_images.append(rgb_canvas)

        # ==================================================
        # TAB HISTOGRAM HSV
        # ==================================================
        hsv_tab = tk.Frame(self.result_notebook, bg="#F8F5F1")
        self.result_notebook.add(hsv_tab, text="Histogram HSV")

        # Ukuran diperbesar dan jarak antar-subplot diatur agar
        # judul serta label sumbu tidak saling bertumpuk.
        hsv_figure = Figure(figsize=(9, 8), dpi=100)
        hue_axis, saturation_axis, value_axis = hsv_figure.subplots(
            3, 1, sharex=False
        )

        hsv_figure.suptitle(
            "Distribusi Warna Biji Kopi dalam Ruang HSV",
            fontsize=14,
            fontweight="bold",
            y=0.985
        )

        # Histogram Hue
        hue_axis.plot(histogram_hsv["H"], color="darkorange", linewidth=1.8)
        hue_axis.set_title("Hue (H)", fontsize=11, pad=8)
        hue_axis.set_ylabel("Frekuensi Piksel", fontsize=9)
        hue_axis.set_xlim(0, 179)
        hue_axis.grid(alpha=0.25)

        # Histogram Saturation
        saturation_axis.plot(
            histogram_hsv["S"], color="purple", linewidth=1.8
        )
        saturation_axis.set_title("Saturation (S)", fontsize=11, pad=8)
        saturation_axis.set_ylabel("Frekuensi Piksel", fontsize=9)
        saturation_axis.set_xlim(0, 255)
        saturation_axis.grid(alpha=0.25)

        # Histogram Value
        value_axis.plot(histogram_hsv["V"], color="gray", linewidth=1.8)
        value_axis.set_title("Value (V)", fontsize=11, pad=8)
        value_axis.set_xlabel("Intensitas Value (0-255)", fontsize=9)
        value_axis.set_ylabel("Frekuensi Piksel", fontsize=9)
        value_axis.set_xlim(0, 255)
        value_axis.grid(alpha=0.25)

        # Atur ruang untuk judul utama dan jarak antar-grafik
        hsv_figure.subplots_adjust(
            top=0.91,
            bottom=0.09,
            left=0.12,
            right=0.97,
            hspace=0.55
        )

        hsv_canvas = FigureCanvasTkAgg(hsv_figure, master=hsv_tab)
        hsv_canvas.draw()
        hsv_canvas.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )
        self.tab_images.append(hsv_canvas)


if __name__ == "__main__":
    root = tk.Tk()
    app = KopiLensApp(root)
    root.mainloop()
