import tkinter as tk
from tkinter import ttk, messagebox

import os
from PIL import Image, ImageTk

from controllers.order_controller import OrderController


class OrderView:
    def __init__(self, parent, user):
        self.parent = parent
        self.user = user
        self.controller = OrderController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        self.cart_items = []
        self.menu_data = {}
        self.table_data = {}
        self.pending_order_data = {}
        self.menu_images = []

        self.selected_table_var = tk.StringVar()
        self.selected_menu_var = tk.StringVar()
        self.quantity_var = tk.StringVar()
        self.total_var = tk.StringVar(value="Rp0")

        self.selected_order_var = tk.StringVar()
        self.payment_method_var = tk.StringVar(value="cash")
        self.paid_amount_var = tk.StringVar()
        self.change_var = tk.StringVar(value="Rp0")

        self.create_widgets()
        self.load_order_data()
        self.load_pending_orders()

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
        title = ttk.Label(
            self.parent,
            text="Manajemen Pesanan dan Pembayaran",
            font=("Segoe UI", 22, "bold")
        )
        title.pack(anchor="w", pady=(0, 15))

        notebook = ttk.Notebook(self.parent)
        notebook.pack(fill="both", expand=True)

        self.order_tab = ttk.Frame(notebook, padding=10)
        self.payment_tab = ttk.Frame(notebook, padding=10)

        notebook.add(self.order_tab, text="Buat Pesanan")
        notebook.add(self.payment_tab, text="Pembayaran")

        self.create_order_tab()
        self.create_payment_tab()

    def create_order_tab(self):
        top_frame = ttk.Frame(self.order_tab)
        top_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(top_frame, text="Meja Tersedia").pack(side="left")

        self.table_combo = ttk.Combobox(
            top_frame,
            textvariable=self.selected_table_var,
            state="readonly",
            width=25
        )
        self.table_combo.pack(side="left", padx=10)

        main_frame = ttk.Frame(self.order_tab)
        main_frame.pack(fill="both", expand=True)

        menu_frame = ttk.LabelFrame(main_frame, text="Daftar Menu", padding=10)
        menu_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        cart_frame = ttk.LabelFrame(main_frame, text="Keranjang Pesanan", padding=10)
        cart_frame.pack(side="right", fill="both", expand=True)

        self.menu_notebook = ttk.Notebook(menu_frame)
        self.menu_notebook.pack(fill="both", expand=True)

        columns = ("no", "name", "price", "quantity", "subtotal")
        self.cart_tree = ttk.Treeview(cart_frame, columns=columns, show="headings")

        self.cart_tree.heading("no", text="No")
        self.cart_tree.heading("name", text="Nama Menu")
        self.cart_tree.heading("price", text="Harga")
        self.cart_tree.heading("quantity", text="Qty")
        self.cart_tree.heading("subtotal", text="Subtotal")

        self.cart_tree.column("no", width=50, anchor="center")
        self.cart_tree.column("name", width=160)
        self.cart_tree.column("price", width=100, anchor="e")
        self.cart_tree.column("quantity", width=70, anchor="center")
        self.cart_tree.column("subtotal", width=120, anchor="e")

        self.cart_tree.pack(fill="both", expand=True)

        bottom_frame = ttk.Frame(cart_frame)
        bottom_frame.pack(fill="x", pady=10)

        ttk.Label(
            bottom_frame,
            textvariable=self.total_var,
            font=("Segoe UI", 14, "bold")
        ).pack(side="left")

        tk.Button(
            bottom_frame,
            text="Hapus Item",
            command=self.delete_selected_cart_item
        ).pack(side="right", padx=5)

        tk.Button(
            bottom_frame,
            text="Simpan Pesanan",
            command=self.save_order
        ).pack(side="right", padx=5)

    def create_payment_tab(self):
        main_frame = ttk.Frame(self.payment_tab)
        main_frame.pack(fill="both", expand=True)

        left_frame = ttk.LabelFrame(
            main_frame,
            text="Pesanan Tertunda",
            padding=10
        )
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right_frame = ttk.LabelFrame(
            main_frame,
            text="Detail Pesanan",
            padding=10
        )
        right_frame.pack(side="right", fill="both", expand=True)

        pending_columns = ("no", "order_id", "table_number", "total_price")

        self.pending_order_table = ttk.Treeview(
            left_frame,
            columns=pending_columns,
            show="headings"
        )

        self.pending_order_table.heading("no", text="No")
        self.pending_order_table.heading("order_id", text="Pesanan")
        self.pending_order_table.heading("table_number", text="Nomor Meja")
        self.pending_order_table.heading("total_price", text="Total")

        self.pending_order_table.column("no", width=50, anchor="center")
        self.pending_order_table.column("order_id", width=80, anchor="center")
        self.pending_order_table.column("table_number", width=100, anchor="center")
        self.pending_order_table.column("total_price", width=130, anchor="e")

        self.pending_order_table.pack(fill="both", expand=True)
        self.pending_order_table.bind("<<TreeviewSelect>>", self.show_order_detail)

        detail_columns = ("no", "name", "quantity", "subtotal")

        self.detail_tree = ttk.Treeview(
            right_frame,
            columns=detail_columns,
            show="headings"
        )

        self.detail_tree.heading("no", text="No")
        self.detail_tree.heading("name", text="Nama Menu")
        self.detail_tree.heading("quantity", text="Qty")
        self.detail_tree.heading("subtotal", text="Subtotal")

        self.detail_tree.column("no", width=50, anchor="center")
        self.detail_tree.column("name", width=180)
        self.detail_tree.column("quantity", width=80, anchor="center")
        self.detail_tree.column("subtotal", width=130, anchor="e")

        self.detail_tree.pack(fill="both", expand=True)

        payment_frame = ttk.LabelFrame(
            self.payment_tab,
            text="Form Pembayaran",
            padding=10
        )
        payment_frame.pack(fill="x", pady=(10, 0))

        ttk.Label(payment_frame, text="Metode Pembayaran").grid(row=0, column=0, sticky="w")

        ttk.Combobox(
            payment_frame,
            textvariable=self.payment_method_var,
            values=["cash", "qris", "transfer"],
            state="readonly"
        ).grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(payment_frame, text="Jumlah Bayar").grid(row=1, column=0, sticky="w")

        paid_amount_entry = ttk.Entry(
            payment_frame,
            textvariable=self.paid_amount_var
        )
        paid_amount_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        paid_amount_entry.bind("<Return>", lambda event: self.calculate_change())

        ttk.Label(payment_frame, text="Kembalian").grid(row=2, column=0, sticky="w")

        ttk.Label(
            payment_frame,
            textvariable=self.change_var,
            font=("Segoe UI", 12, "bold")
        ).grid(row=2, column=1, sticky="w", padx=10, pady=5)

        button_frame = ttk.Frame(payment_frame)
        button_frame.grid(row=3, column=1, sticky="w", padx=10, pady=5)

        tk.Button(
            button_frame,
            text="Hitung Kembalian",
            command=self.calculate_change
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            button_frame,
            text="Bayar Sekarang",
            command=self.process_payment
        ).pack(side="left")

        payment_frame.columnconfigure(1, weight=1)

    def delete_selected_cart_item(self):
        selected_item = self.cart_tree.focus()

        if selected_item == "":
            messagebox.showwarning(
                "Warning",
                "Silakan pilih satu item keranjang terlebih dahulu."
            )
            return

        item_index = int(selected_item)

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Hapus item yang dipilih dari keranjang?"
        )

        if not confirm:
            return

        self.cart_items.pop(item_index)
        self.refresh_cart()
    
    def format_rupiah(self, value):
        return f"Rp{float(value):,.0f}".replace(",", ".")

    def load_order_data(self):
        tables = self.controller.get_available_tables()
        menus = self.controller.get_menus_grouped()

        self.table_data = {
            f"Meja {table['table_number']}": table["id"]
            for table in tables
        }

        self.table_combo["values"] = list(self.table_data.keys())

        self.menu_data = {}

        for widget in self.menu_notebook.winfo_children():
            widget.destroy()

        grouped_menus = {}

        for menu in menus:
            category_name = menu["category_name"]

            if category_name not in grouped_menus:
                grouped_menus[category_name] = []

            grouped_menus[category_name].append(menu)

        if not grouped_menus:
            empty_frame = ttk.Frame(self.menu_notebook)
            self.menu_notebook.add(empty_frame, text="Tidak Ada Menu")

            ttk.Label(
                empty_frame,
                text="Belum ada menu tersedia."
            ).pack(pady=20)

            return

        self.menu_images = []

        for category_name, category_menus in grouped_menus.items():
            category_frame = ttk.Frame(self.menu_notebook)
            self.menu_notebook.add(category_frame, text=category_name)

            canvas = tk.Canvas(category_frame, bg=self.bg_color, highlightthickness=0)
            scrollbar = ttk.Scrollbar(
                category_frame,
                orient="vertical",
                command=canvas.yview
            )

            scrollable_frame = ttk.Frame(canvas)

            scrollable_frame.bind(
                "<Configure>",
                lambda event, canvas=canvas: canvas.configure(
                    scrollregion=canvas.bbox("all")
                )
            )

            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)

            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            row = 0
            column = 0

            for menu in category_menus:
                self.create_menu_card(
                    scrollable_frame,
                    menu,
                    row,
                    column
                )

                column += 1

                if column == 3:
                    column = 0
                    row += 1

    def create_menu_card(self, parent, menu, row, column):
        card = tk.Frame(
            parent,
            bg=self.surface_color,
            highlightbackground=self.border_color,
            highlightthickness=1,
            padx=12,
            pady=12
        )
        card.grid(row=row, column=column, padx=8, pady=8, sticky="n")

        image_label = tk.Label(card, bg=self.surface_color, fg=self.muted_color)
        image_label.pack()

        image_path = menu.get("image_path")

        if image_path:
            filename = os.path.basename(image_path)
            full_image_path = os.path.join(
                "assets",
                "images",
                "menu",
                filename
            )
        else:
            full_image_path = ""

        try:
            image = Image.open(full_image_path)
            image = image.resize((100, 100))
            photo = ImageTk.PhotoImage(image)

            image_label.configure(image=photo)
            image_label.image = photo
            self.menu_images.append(photo)

        except Exception as error:
            image_label.configure(text="Tidak Ada Gambar")
            print(f"Image load error: {error}")

        tk.Label(
            card,
            text=menu["name"],
            bg=self.surface_color,
            fg=self.text_color,
            font=("Segoe UI", 10, "bold"),
            wraplength=130
        ).pack(pady=(8, 2))

        tk.Label(
            card,
            text=self.format_rupiah(menu["price"]),
            bg=self.surface_color,
            fg=self.primary_color,
            font=("Segoe UI", 10, "bold")
        ).pack()

        tk.Label(
            card,
            text=f"Stok: {menu['stock']}",
            bg=self.surface_color,
            fg=self.muted_color,
            font=("Segoe UI", 9)
        ).pack(pady=(0, 5))

        quantity_var = tk.StringVar(value="1")

        ttk.Entry(
            card,
            textvariable=quantity_var,
            width=6,
            justify="center"
        ).pack(pady=(0, 5))

        tk.Button(
            card,
            text="Add",
            command=lambda: self.add_menu_card_to_cart(menu, quantity_var)
        ).pack(fill="x")

    def add_menu_card_to_cart(self, menu, quantity_var):
        try:
            quantity = int(quantity_var.get())
        except ValueError:
            messagebox.showwarning("Warning", "Jumlah harus berupa angka.")
            return

        if quantity <= 0:
            messagebox.showwarning("Warning", "Jumlah harus lebih dari 0.")
            return

        stock = int(menu["stock"])

        for item in self.cart_items:
            if item["menu_id"] == menu["id"]:
                new_quantity = item["quantity"] + quantity

                if new_quantity > stock:
                    messagebox.showwarning(
                        "Stock Not Enough",
                        f"Stock {menu['name']} hanya {stock}.\n"
                        f"Qty di cart saat ini: {item['quantity']}.\n"
                        f"Qty yang ingin ditambah: {quantity}."
                    )
                    return

                item["quantity"] = new_quantity
                item["subtotal"] = item["price"] * new_quantity

                self.refresh_cart()
                return

        if quantity > stock:
            messagebox.showwarning(
                "Stok Tidak Cukup",
                f"Stok {menu['name']} hanya {stock}."
            )
            return

        price = float(menu["price"])

        item = {
            "menu_id": menu["id"],
            "name": menu["name"],
            "price": price,
            "stock": stock,
            "quantity": quantity,
            "subtotal": price * quantity
        }

        self.cart_items.append(item)
        self.refresh_cart()

    def refresh_cart(self):
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)

        total = 0

        for index, item in enumerate(self.cart_items):
            total += item["subtotal"]

            self.cart_tree.insert(
                "",
                "end",
                iid=str(index),
                values=(
                    index + 1,
                    item["name"],
                    self.format_rupiah(item["price"]),
                    item["quantity"],
                    self.format_rupiah(item["subtotal"])
                )
            )

        self.total_var.set(f"Total: {self.format_rupiah(total)}")

    def save_order(self):
        selected_table = self.selected_table_var.get()

        table_id = self.table_data.get(selected_table)

        success, message = self.controller.save_order(
            table_id,
            self.user["id"],
            self.cart_items
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_cart()
            self.load_order_data()
            self.load_pending_orders()
        else:
            messagebox.showwarning("Warning", message)

    def clear_cart(self):
        self.cart_items = []
        self.selected_table_var.set("")
        self.selected_menu_var.set("")
        self.quantity_var.set("")
        self.refresh_cart()

    def load_pending_orders(self):
        orders = self.controller.get_pending_orders()

        self.pending_order_data = {}

        for item in self.pending_order_table.get_children():
            self.pending_order_table.delete(item)

        for index, order in enumerate(orders, start=1):
            order_id = order["id"]

            self.pending_order_data[str(order_id)] = {
                "id": order_id,
                "total_price": float(order["total_price"])
            }

            self.pending_order_table.insert(
                "",
                "end",
                iid=str(order_id),
                values=(
                    index,
                    f"#{order_id}",
                    order["table_number"],
                    self.format_rupiah(order["total_price"])
                )
            )

    def show_order_detail(self, event=None):
        selected_item = self.pending_order_table.focus()

        if selected_item == "":
            return

        self.selected_order_var.set(selected_item)

        order_id = self.pending_order_data[selected_item]["id"]
        items = self.controller.get_order_items(order_id)

        for item in self.detail_tree.get_children():
            self.detail_tree.delete(item)

        for index, item in enumerate(items, start=1):
            self.detail_tree.insert(
                "",
                "end",
                values=(
                    index,
                    item["name"],
                    item["quantity"],
                    self.format_rupiah(item["subtotal"])
                )
            )

        self.calculate_change()

    def calculate_change(self):
        selected_order = self.selected_order_var.get()

        if selected_order == "":
            self.change_var.set("Rp0")
            return

        try:
            paid_amount = float(self.paid_amount_var.get())
        except ValueError:
            self.change_var.set("Rp0")
            return

        total_price = self.pending_order_data[selected_order]["total_price"]
        change = paid_amount - total_price

        if change < 0:
            self.change_var.set("Jumlah bayar belum cukup")
        else:
            self.change_var.set(self.format_rupiah(change))

    def process_payment(self):
        selected_order = self.selected_order_var.get()

        if selected_order == "":
            messagebox.showwarning("Warning", "Silakan pilih pesanan tertunda terlebih dahulu.")
            return

        order_id = self.pending_order_data[selected_order]["id"]

        success, message = self.controller.process_payment(
            order_id,
            self.payment_method_var.get(),
            self.paid_amount_var.get()
        )

        if success:
            messagebox.showinfo("Success", message)

            self.selected_order_var.set("")
            self.paid_amount_var.set("")
            self.change_var.set("Rp0")

            for item in self.detail_tree.get_children():
                self.detail_tree.delete(item)

            self.load_order_data()
            self.load_pending_orders()
        else:
            messagebox.showwarning("Warning", message)
