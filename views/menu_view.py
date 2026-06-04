import tkinter as tk
import os
import shutil
from tkinter import ttk, messagebox, filedialog

from PIL import Image, ImageTk

from controllers.menu_controller import MenuController


class MenuView:
    def __init__(self, parent):
        self.parent = parent
        self.controller = MenuController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        self.selected_menu_id = None
        self.selected_category_id = None
        self.image_path = ""
        self.category_map = {}

        self.name_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.stock_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.available_var = tk.BooleanVar(value=True)
        self.search_var = tk.StringVar()
        self.filter_category_var = tk.StringVar()

        self.image_preview = None

        self.create_widgets()
        self.load_categories()
        self.load_menus()

    def configure_styles(self):
        try:
            self.parent.configure(bg=self.bg_color)
        except tk.TclError:
            pass

        style = ttk.Style()
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))
        style.configure("TCheckbutton", background=self.bg_color, foreground=self.text_color)
        style.configure("TLabelframe", background=self.bg_color, bordercolor=self.border_color)
        style.configure("TLabelframe.Label", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10, "bold"))

    def create_widgets(self):
        ttk.Label(
            self.parent,
            text="Manajemen Menu",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", pady=(0, 15))

        form_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        form_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(form_frame, text="Kategori").grid(row=0, column=0, sticky="w", pady=5)
        self.category_combo = ttk.Combobox(
            form_frame,
            textvariable=self.category_var,
            state="readonly"
        )
        self.category_combo.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Nama Menu").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.name_var).grid(
            row=1, column=1, sticky="ew", padx=10, pady=5
        )

        ttk.Label(form_frame, text="Harga").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.price_var).grid(
            row=2, column=1, sticky="ew", padx=10, pady=5
        )

        ttk.Label(form_frame, text="Stok").grid(row=3, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.stock_var).grid(
            row=3, column=1, sticky="ew", padx=10, pady=5
        )

        ttk.Checkbutton(
            form_frame,
            text="Tersedia",
            variable=self.available_var
        ).grid(row=4, column=1, sticky="w", padx=10, pady=5)

        tk.Button(
            form_frame,
            text="Upload Gambar",
            command=self.upload_image
        ).grid(row=5, column=1, sticky="w", padx=10, pady=5)

        self.preview_label = ttk.Label(form_frame, text="Belum ada gambar dipilih")
        self.preview_label.grid(row=0, column=2, rowspan=6, padx=20)

        form_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(self.parent)
        button_frame.pack(fill="x", pady=(0, 10))

        tk.Button(button_frame, text="Add", command=self.add_menu, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(button_frame, text="Update", command=self.update_menu, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(button_frame, text="Delete", command=self.delete_menu, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clear", command=self.clear_form, width=14, padx=10, pady=5).pack(side="left", padx=5)

        search_frame = ttk.Frame(self.parent)
        search_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(search_frame, text="Pencarian").pack(side="left")
        ttk.Entry(search_frame, textvariable=self.search_var).pack(
            side="left", fill="x", expand=True, padx=10
        )
        tk.Button(search_frame, text="Search", command=self.search_menus, width=14, padx=10, pady=5).pack(side="left", padx=5)

        ttk.Label(search_frame, text="Filter Kategori").pack(side="left", padx=(10, 5))
        self.filter_combo = ttk.Combobox(
            search_frame,
            textvariable=self.filter_category_var,
            state="readonly",
            width=18
        )
        self.filter_combo.pack(side="left", padx=5)

        tk.Button(search_frame, text="Filter", command=self.filter_by_category, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(search_frame, text="Reset", command=self.reset_filter, width=14, padx=10, pady=5).pack(side="left", padx=5)

        columns = (
            "no",
            "name",
            "category",
            "price",
            "stock",
            "available"
        )

        self.menu_table = ttk.Treeview(
            self.parent,
            columns=columns,
            show="headings"
        )

        headings = {
            "no": "No",
            "name": "Nama",
            "category": "Kategori",
            "price": "Harga",
            "stock": "Stok",
            "available": "Tersedia"
        }

        for col, text in headings.items():
            self.menu_table.heading(col, text=text)

        self.menu_table.column("no", width=50, anchor="center")
        self.menu_table.column("name", width=180)
        self.menu_table.column("category", width=150)
        self.menu_table.column("price", width=130, anchor="e")
        self.menu_table.column("stock", width=100, anchor="center")
        self.menu_table.column("available", width=100, anchor="center")

        self.menu_table.pack(fill="both", expand=True)
        self.menu_table.bind("<<TreeviewSelect>>", self.select_menu)

    def load_categories(self):
        categories = self.controller.get_categories()

        self.category_map = {
            category["category_name"]: category["id"]
            for category in categories
        }

        category_names = list(self.category_map.keys())

        self.category_combo["values"] = category_names
        self.filter_combo["values"] = ["Semua"] + category_names
        self.filter_category_var.set("Semua")
    
    def format_rupiah(self, value):
        return f"Rp{float(value):,.0f}".replace(",", ".")

    def load_menus(self):
        menus = self.controller.get_all_menus()
        self.display_menus(menus)

    def display_menus(self, menus):
        for item in self.menu_table.get_children():
            self.menu_table.delete(item)

        for index, menu in enumerate(menus, start=1):

            stock = int(menu["stock"])

            if stock <= 0:
                available_text = "Tidak"
            else:
                available_text = "Ya" if menu["is_available"] else "Tidak"

            self.menu_table.insert(
                "",
                "end",
                iid=menu["id"],
                values=(
                    index,
                    menu["name"],
                    menu["category_name"],
                    self.format_rupiah(menu["price"]),
                    stock,
                    available_text
                )
            )

    def generate_image_name(self, menu_name, original_file):
        extension = os.path.splitext(original_file)[1].lower()

        snake_case_name = (
            menu_name.strip()
            .lower()
            .replace(" ", "_")
        )

        return f"{snake_case_name}{extension}"

    def upload_image(self):
        menu_name = self.name_var.get().strip()

        if menu_name == "":
            messagebox.showerror(
                "Error",
                "Silakan isi nama menu sebelum mengunggah gambar."
            )
            return

        file_path = filedialog.askopenfilename(
            title="Pilih Gambar Menu",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png"),
                ("All Files", "*.*")
            ]
        )

        if file_path == "":
            return

        generated_name = self.generate_image_name(
            menu_name,
            file_path
        )

        destination_folder = "assets/images/menu"

        os.makedirs(destination_folder, exist_ok=True)

        destination_path = os.path.join(
            destination_folder,
            generated_name
        )

        try:
            shutil.copy(file_path, destination_path)

        except Exception as error:
            messagebox.showerror(
                "Image Error",
                f"Gagal menyimpan gambar:\n{error}"
            )
            return

        self.image_path = generated_name

        self.show_image_preview(destination_path)

    def show_image_preview(self, file_path):
        try:
            image = Image.open(file_path)
            image = image.resize((120, 120))

            self.image_preview = ImageTk.PhotoImage(image)

            self.preview_label.configure(
                image=self.image_preview,
                text=""
            )

        except Exception:
            self.preview_label.configure(
                text="Preview gambar gagal",
                image=""
            )

    def get_selected_category_id(self):
        category_name = self.category_var.get()

        if category_name == "":
            return None

        return self.category_map.get(category_name)

    def add_menu(self):
        success, message = self.controller.add_menu(
            self.get_selected_category_id(),
            self.name_var.get(),
            self.price_var.get(),
            self.stock_var.get(),
            self.image_path,
            self.available_var.get()
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_menus()
        else:
            messagebox.showerror("Error", message)

    def update_menu(self):
        success, message = self.controller.update_menu(
            self.selected_menu_id,
            self.get_selected_category_id(),
            self.name_var.get(),
            self.price_var.get(),
            self.stock_var.get(),
            self.image_path,
            self.available_var.get()
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_menus()
        else:
            messagebox.showerror("Error", message)

    def delete_menu(self):
        if self.selected_menu_id is None:
            messagebox.showerror("Error", "Silakan pilih menu terlebih dahulu.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Yakin ingin menghapus menu ini?"
        )

        if not confirm:
            return

        success, message = self.controller.delete_menu(self.selected_menu_id)

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_menus()
        else:
            messagebox.showerror("Error", message)

    def search_menus(self):
        menus = self.controller.search_menus(self.search_var.get())
        self.display_menus(menus)

    def filter_by_category(self):
        selected = self.filter_category_var.get()

        if selected == "Semua":
            selected = "All"

        if selected == "All":
            self.load_menus()
            return

        category_id = self.category_map.get(selected)

        menus = self.controller.filter_menus_by_category(
            category_id
        )

        self.display_menus(menus)

    def reset_filter(self):
        self.search_var.set("")
        self.filter_category_var.set("Semua")
        self.load_menus()

    def select_menu(self, event):
        selected_item = self.menu_table.focus()

        if selected_item == "":
            return

        self.selected_menu_id = selected_item

        menu_data = None

        for menu in self.controller.get_all_menus():
            if str(menu["id"]) == str(selected_item):
                menu_data = menu
                break

        if menu_data is None:
            return

        self.selected_category_id = menu_data["category_id"]

        self.category_var.set(menu_data["category_name"])
        self.name_var.set(menu_data["name"])
        self.price_var.set(menu_data["price"])
        self.stock_var.set(menu_data["stock"])

        self.image_path = menu_data["image_path"]

        self.available_var.set(menu_data["is_available"])

        if self.image_path:
            full_path = f"assets/images/menu/{self.image_path}"
            self.show_image_preview(full_path)

    def clear_form(self):
        self.selected_menu_id = None
        self.selected_category_id = None
        self.image_path = ""

        self.category_var.set("")
        self.name_var.set("")
        self.price_var.set("")
        self.stock_var.set("")
        self.available_var.set(True)

        self.preview_label.configure(text="Belum ada gambar dipilih", image="")
        self.menu_table.selection_remove(self.menu_table.selection())
