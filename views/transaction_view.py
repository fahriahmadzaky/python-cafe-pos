import tkinter as tk

from datetime import datetime
from tkinter import ttk, messagebox, filedialog
from tkcalendar import DateEntry

from controllers.report_controller import ReportController


class TransactionView:
    def __init__(self, parent):
        self.parent = parent
        self.controller = ReportController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        today = datetime.now().strftime("%Y-%m-%d")

        self.start_date_var = tk.StringVar(value=today)
        self.end_date_var = tk.StringVar(value=today)
        self.payment_method_var = tk.StringVar(value="Semua")

        self.selected_transaction_id = None
        self.selected_transaction_detail = None
        self.selected_transaction_items = []

        self.create_widgets()
        self.load_transactions()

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
            text="Riwayat Transaksi",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", pady=(0, 15))

        filter_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        filter_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(filter_frame, text="Tanggal Awal").grid(row=0, column=0, sticky="w")

        DateEntry(
            filter_frame,
            textvariable=self.start_date_var,
            date_pattern="yyyy-mm-dd"
        ).grid(row=0, column=1, padx=5)

        ttk.Label(filter_frame, text="Tanggal Akhir").grid(row=0, column=2, sticky="w")

        DateEntry(
            filter_frame,
            textvariable=self.end_date_var,
            date_pattern="yyyy-mm-dd"
        ).grid(row=0, column=3, padx=5)

        ttk.Label(filter_frame, text="Pembayaran").grid(row=0, column=4, sticky="w")

        ttk.Combobox(
            filter_frame,
            textvariable=self.payment_method_var,
            values=["Semua", "cash", "qris", "transfer"],
            state="readonly",
            width=12
        ).grid(row=0, column=5, padx=5)

        tk.Button(
            filter_frame,
            text="Filter",
            width=14,
            padx=10,
            pady=5,
            command=self.load_transactions
        ).grid(row=0, column=6, padx=5)

        tk.Button(
            filter_frame,
            text="Reset",
            width=14,
            padx=10,
            pady=5,
            command=self.reset_filter
        ).grid(row=0, column=7, padx=5)

        main_frame = ttk.Frame(self.parent)
        main_frame.pack(fill="both", expand=True)

        left_frame = ttk.LabelFrame(
            main_frame,
            text="Daftar Transaksi",
            padding=10
        )
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right_frame = ttk.LabelFrame(
            main_frame,
            text="Preview Struk",
            padding=10
        )
        right_frame.pack(side="right", fill="both", expand=True)

        columns = ("no", "date", "table_number", "payment_method", "total_price")

        self.transaction_table = ttk.Treeview(
            left_frame,
            columns=columns,
            show="headings"
        )

        self.transaction_table.heading("no", text="No")
        self.transaction_table.heading("date", text="Tanggal")
        self.transaction_table.heading("table_number", text="Meja")
        self.transaction_table.heading("payment_method", text="Pembayaran")
        self.transaction_table.heading("total_price", text="Total")

        self.transaction_table.column("no", width=50, anchor="center")
        self.transaction_table.column("date", width=160)
        self.transaction_table.column("table_number", width=90, anchor="center")
        self.transaction_table.column("payment_method", width=100, anchor="center")
        self.transaction_table.column("total_price", width=120, anchor="e")

        self.transaction_table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            left_frame,
            orient="vertical",
            command=self.transaction_table.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.transaction_table.configure(yscrollcommand=scrollbar.set)
        self.transaction_table.bind("<<TreeviewSelect>>", self.show_transaction_detail)

        self.empty_label = ttk.Label(
            self.parent,
            text="Data transaksi tidak ditemukan."
        )

        self.detail_text = tk.Text(
            right_frame,
            height=24,
            width=46,
            state="disabled",
            bg="#FFFFFF",
            fg="#111827",
            relief="flat",
            bd=0,
            padx=14,
            pady=14,
            font=("Consolas", 10),
            wrap="word"
        )
        self.detail_text.pack(fill="both", expand=True)

        tk.Button(
            right_frame,
            text="Cetak Struk",
            command=self.print_receipt
        ).pack(anchor="e", pady=(10, 0))

    def format_rupiah(self, value):
        return f"Rp{float(value):,.0f}".replace(",", ".")

    def load_transactions(self):
        payment_method = self.payment_method_var.get()

        if payment_method == "Semua":
            payment_method = "All"

        rows = self.controller.get_transaction_history(
            self.start_date_var.get(),
            self.end_date_var.get(),
            payment_method,
            "All",
            ""
        )

        for item in self.transaction_table.get_children():
            self.transaction_table.delete(item)

        if not rows:
            self.empty_label.pack(anchor="w", pady=10)
            return

        self.empty_label.pack_forget()

        for index, row in enumerate(rows, start=1):
            self.transaction_table.insert(
                "",
                "end",
                iid=row["id"],
                values=(
                    index,
                    row["transaction_date"],
                    row["table_number"],
                    row["payment_method"],
                    self.format_rupiah(row["total_price"])
                )
            )

    def show_transaction_detail(self, event=None):
        selected_item = self.transaction_table.focus()

        if selected_item == "":
            return

        self.selected_transaction_id = selected_item
        self.selected_transaction_detail = self.controller.get_transaction_detail(
            self.selected_transaction_id
        )
        self.selected_transaction_items = self.controller.get_transaction_items(
            self.selected_transaction_id
        )

        detail = self.selected_transaction_detail

        if detail is None:
            return

        line = "=" * 36

        text = ""

        text += "             KASIR CAFE\n"
        text += "          STRUK TRANSAKSI\n"
        text += f"{line}\n"

        text += f"ID Transaksi : {detail['transaction_id']}\n"
        text += f"Tanggal      : {detail['transaction_date']}\n"
        text += f"Meja         : {detail['table_number']}\n"
        text += f"Kasir        : {detail['cashier_name']}\n"
        text += f"Pembayaran   : {detail['payment_method']}\n"

        text += f"{line}\n"
        text += "DAFTAR ITEM\n"
        text += f"{line}\n"

        for item in self.selected_transaction_items:
            subtotal = self.format_rupiah(
                item["subtotal"]
            )

            text += f"{item['name']}\n"
            qty_text = f"{item['quantity']}x"
            text += (
                f"{qty_text:<6}"
                f"{subtotal:>30}\n"
            )

        text += f"{line}\n"
        total = self.format_rupiah(
            detail["total_price"]
        )

        paid = self.format_rupiah(
            detail["paid_amount"]
        )

        change = self.format_rupiah(
            detail["change_amount"]
        )

        text += f"{'Total':<14}{total:>22}\n"
        text += f"{'Dibayar':<14}{paid:>22}\n"
        text += f"{'Kembalian':<14}{change:>22}\n"

        text += f"{line}\n"
        text += "             Terima kasih\n"
        text += "        Selamat datang kembali\n"

        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", tk.END)
        self.detail_text.insert(tk.END, text)
        self.detail_text.configure(state="disabled")

    def print_receipt(self):
        if self.selected_transaction_detail is None:
            messagebox.showwarning(
                "Warning",
                "Silakan pilih transaksi terlebih dahulu."
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt")],
            title="Simpan Struk"
        )

        if file_path == "":
            return

        receipt_text = self.detail_text.get("1.0", tk.END)

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                file.write(receipt_text)

            messagebox.showinfo("Success", "Struk berhasil disimpan.")

        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Gagal menyimpan struk:\n{error}"
            )
        
    def clear_receipt_preview(self):
        self.selected_transaction_id = None
        self.selected_transaction_detail = None
        self.selected_transaction_items = []

        self.detail_text.configure(state="normal")
        self.detail_text.delete("1.0", tk.END)
        self.detail_text.configure(state="disabled")

        self.transaction_table.selection_remove(
            self.transaction_table.selection()
        )

    def reset_filter(self):
        today = datetime.now().strftime("%Y-%m-%d")

        self.start_date_var.set(today)
        self.end_date_var.set(today)
        self.payment_method_var.set("Semua")

        self.clear_receipt_preview()
        self.load_transactions()
