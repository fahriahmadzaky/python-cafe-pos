import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from tkcalendar import DateEntry
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from controllers.report_controller import ReportController


class ReportView:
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

        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar()
        self.payment_method_var = tk.StringVar(value="Semua")
        self.total_income_var = tk.StringVar(value="Total Pendapatan: Rp0")

        self.current_rows = []
        self.current_report_type = "transaction"

        self.table_frame = None
        self.report_table = None
        self.empty_label = None

        self.create_widgets()
        self.load_report()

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
            text="Laporan Penjualan",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", pady=(0, 15))

        filter_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        filter_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(filter_frame, text="Tanggal Awal").grid(row=0, column=0, sticky="w")

        DateEntry(
            filter_frame,
            textvariable=self.start_date_var,
            date_pattern="yyyy-mm-dd"
        ).grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(filter_frame, text="Tanggal Akhir").grid(row=0, column=2, sticky="w")

        DateEntry(
            filter_frame,
            textvariable=self.end_date_var,
            date_pattern="yyyy-mm-dd"
        ).grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(filter_frame, text="Metode Pembayaran").grid(row=0, column=4, sticky="w")

        ttk.Combobox(
            filter_frame,
            textvariable=self.payment_method_var,
            values=["Semua", "cash", "qris", "transfer"],
            state="readonly",
            width=12
        ).grid(row=0, column=5, padx=5, pady=5)

        tk.Button(
            filter_frame,
            text="Filter",
            width=14,
            padx=10,
            pady=5,
            command=self.apply_filter
        ).grid(row=0, column=6, padx=5, pady=5)

        tk.Button(
            filter_frame,
            text="Reset",
            width=14,
            padx=10,
            pady=5,
            command=self.reset_filter
        ).grid(row=0, column=7, padx=5, pady=5)

        button_frame = ttk.Frame(self.parent)
        button_frame.pack(fill="x", pady=(0, 10))

        tk.Button(
            button_frame,
            text="Harian",
            width=14,
            padx=10,
            pady=5,
            command=self.load_daily_sales
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Bulanan",
            width=14,
            padx=10,
            pady=5,
            command=self.load_monthly_sales
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Menu Terlaris",
            width=14,
            padx=10,
            pady=5,
            command=self.load_best_selling_menu
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Export CSV",
            width=14,
            padx=10,
            pady=5,
            command=self.export_csv
        ).pack(side="right", padx=5)

        tk.Button(
            button_frame,
            text="Export PDF",
            width=14,
            padx=10,
            pady=5,
            command=self.export_pdf
        ).pack(side="right", padx=5)

        self.table_frame = ttk.Frame(self.parent)
        self.table_frame.pack(fill="both", expand=True)

        self.empty_label = ttk.Label(
            self.parent,
            text="Data laporan tidak tersedia."
        )

        ttk.Label(
            self.parent,
            textvariable=self.total_income_var,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="e", pady=10)

    def format_rupiah(self, value):
        return f"Rp{float(value):,.0f}".replace(",", ".")

    def rebuild_table(self, columns):
        for widget in self.table_frame.winfo_children():
            widget.destroy()

        self.empty_label.pack_forget()

        self.report_table = ttk.Treeview(
            self.table_frame,
            columns=columns,
            show="headings"
        )

        headings = {
            "no": "No",
            "transaction_date": "Tanggal",
            "sales_date": "Tanggal",
            "sales_month": "Bulan",
            "table_number": "Meja",
            "payment_method": "Pembayaran",
            "total_price": "Total",
            "total_transactions": "Transaksi",
            "total_sales": "Total Penjualan",
            "name": "Menu",
            "category_name": "Kategori",
            "total_sold": "Terjual"
        }

        for column in columns:
            self.report_table.heading(column, text=headings.get(column, column))
            self.report_table.column(column, width=130)

        self.report_table.column("no", width=50, anchor="center")

        scrollbar = ttk.Scrollbar(
            self.table_frame,
            orient="vertical",
            command=self.report_table.yview
        )

        self.report_table.configure(yscrollcommand=scrollbar.set)

        self.report_table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def show_empty_if_needed(self, rows):
        if not rows:
            self.empty_label.pack(anchor="w", pady=10)
            self.total_income_var.set("Total Pendapatan: Rp0")
            return True

        self.empty_label.pack_forget()
        return False

    def apply_filter(self):
        if self.current_report_type == "transaction":
            self.load_report()
        elif self.current_report_type == "daily":
            self.load_daily_sales()
        elif self.current_report_type == "monthly":
            self.load_monthly_sales()
        elif self.current_report_type == "best_selling":
            self.load_best_selling_menu()

    def load_report(self):
        self.current_report_type = "transaction"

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

        self.current_rows = rows

        columns = (
            "no",
            "transaction_date",
            "table_number",
            "payment_method",
            "total_price"
        )

        self.rebuild_table(columns)

        if self.show_empty_if_needed(rows):
            return

        total_income = 0

        for index, row in enumerate(rows, start=1):
            total_income += float(row["total_price"])

            self.report_table.insert(
                "",
                "end",
                values=(
                    index,
                    row["transaction_date"],
                    row["table_number"],
                    row["payment_method"],
                    self.format_rupiah(row["total_price"])
                )
            )

        self.total_income_var.set(
            f"Total Pendapatan: {self.format_rupiah(total_income)}"
        )

    def load_daily_sales(self):
        self.current_report_type = "daily"

        rows = self.controller.get_daily_sales_report()
        self.current_rows = rows

        columns = (
            "no",
            "sales_date",
            "total_transactions",
            "total_sales"
        )

        self.rebuild_table(columns)

        if self.show_empty_if_needed(rows):
            return

        total_income = 0

        for index, row in enumerate(rows, start=1):
            total_sales = float(row["total_sales"] or 0)
            total_income += total_sales

            self.report_table.insert(
                "",
                "end",
                values=(
                    index,
                    row["sales_date"],
                    row["total_transactions"],
                    self.format_rupiah(total_sales)
                )
            )

        self.total_income_var.set(
            f"Total Pendapatan: {self.format_rupiah(total_income)}"
        )

    def load_monthly_sales(self):
        self.current_report_type = "monthly"

        rows = self.controller.get_monthly_sales_report()
        self.current_rows = rows

        columns = (
            "no",
            "sales_month",
            "total_transactions",
            "total_sales"
        )

        self.rebuild_table(columns)

        if self.show_empty_if_needed(rows):
            return

        total_income = 0

        for index, row in enumerate(rows, start=1):
            total_sales = float(row["total_sales"] or 0)
            total_income += total_sales

            self.report_table.insert(
                "",
                "end",
                values=(
                    index,
                    row["sales_month"],
                    row["total_transactions"],
                    self.format_rupiah(total_sales)
                )
            )

        self.total_income_var.set(
            f"Total Pendapatan: {self.format_rupiah(total_income)}"
        )

    def load_best_selling_menu(self):
        self.current_report_type = "best_selling"

        rows = self.controller.get_best_selling_menu_report()
        self.current_rows = rows

        columns = (
            "no",
            "name",
            "category_name",
            "total_sold",
            "total_sales"
        )

        self.rebuild_table(columns)

        if self.show_empty_if_needed(rows):
            return

        total_income = 0

        for index, row in enumerate(rows, start=1):
            total_sales = float(row["total_sales"] or 0)
            total_income += total_sales

            self.report_table.insert(
                "",
                "end",
                values=(
                    index,
                    row["name"],
                    row["category_name"],
                    row["total_sold"],
                    self.format_rupiah(total_sales)
                )
            )

        self.total_income_var.set(
            f"Total Pendapatan: {self.format_rupiah(total_income)}"
        )

    def reset_filter(self):
        self.start_date_var.set("")
        self.end_date_var.set("")
        self.payment_method_var.set("Semua")
        self.load_report()

    def get_export_rows(self):
        export_rows = []

        if self.current_report_type == "transaction":
            for index, row in enumerate(self.current_rows, start=1):
                export_rows.append({
                    "No": index,
                    "Tanggal": row["transaction_date"],
                    "Meja": row["table_number"],
                    "Pembayaran": row["payment_method"],
                    "Total": self.format_rupiah(row["total_price"])
                })

        elif self.current_report_type == "daily":
            for index, row in enumerate(self.current_rows, start=1):
                export_rows.append({
                    "No": index,
                    "Date": row["sales_date"],
                    "Transaksi": row["total_transactions"],
                    "Total Penjualan": self.format_rupiah(row["total_sales"] or 0)
                })

        elif self.current_report_type == "monthly":
            for index, row in enumerate(self.current_rows, start=1):
                export_rows.append({
                    "No": index,
                    "Bulan": row["sales_month"],
                    "Transaksi": row["total_transactions"],
                    "Total Penjualan": self.format_rupiah(row["total_sales"] or 0)
                })

        elif self.current_report_type == "best_selling":
            for index, row in enumerate(self.current_rows, start=1):
                export_rows.append({
                    "No": index,
                    "Menu": row["name"],
                    "Kategori": row["category_name"],
                    "Terjual": row["total_sold"],
                    "Total Penjualan": self.format_rupiah(row["total_sales"] or 0)
                })

        return export_rows

    def get_total_income(self):
        if self.current_report_type == "transaction":
            return sum(float(row["total_price"] or 0) for row in self.current_rows)

        return sum(float(row["total_sales"] or 0) for row in self.current_rows)

    def export_csv(self):
        if not self.current_rows:
            messagebox.showwarning("Warning", "No data to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if file_path == "":
            return

        export_rows = self.get_export_rows()
        total_income = self.get_total_income()

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                headers = list(export_rows[0].keys())
                file.write(",".join(headers) + "\n")

                for row in export_rows:
                    file.write(",".join(str(row[header]) for header in headers) + "\n")

                file.write("\n")
                file.write(f"Total Pendapatan,{self.format_rupiah(total_income)}\n")

            messagebox.showinfo("Success", "Laporan CSV berhasil diekspor.")

        except Exception as error:
            messagebox.showerror("Error", f"Gagal mengekspor CSV:\n{error}")

    def export_pdf(self):
        if not self.current_rows:
            messagebox.showwarning("Warning", "Tidak ada data untuk diekspor.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF Files", "*.pdf")]
        )

        if file_path == "":
            return

        export_rows = self.get_export_rows()
        total_income = self.get_total_income()

        try:
            pdf = canvas.Canvas(file_path, pagesize=A4)
            width, height = A4

            y = height - 50

            pdf.setFont("Helvetica-Bold", 16)
            pdf.drawString(50, y, "Laporan Penjualan")

            y -= 30
            pdf.setFont("Helvetica", 10)
            pdf.drawString(50, y, f"Jenis Laporan: {self.current_report_type}")
            pdf.drawString(230, y, f"Tanggal Awal: {self.start_date_var.get()}")
            pdf.drawString(380, y, f"Tanggal Akhir: {self.end_date_var.get()}")

            y -= 30

            headers = list(export_rows[0].keys())
            x_positions = [50, 90, 210, 320, 430]

            pdf.setFont("Helvetica-Bold", 9)

            for index, header in enumerate(headers):
                x = x_positions[index] if index < len(x_positions) else 50
                pdf.drawString(x, y, header)

            y -= 12
            pdf.line(50, y, 540, y)
            y -= 18

            pdf.setFont("Helvetica", 9)

            for row in export_rows:
                if y < 80:
                    pdf.showPage()
                    y = height - 50
                    pdf.setFont("Helvetica", 9)

                for index, header in enumerate(headers):
                    x = x_positions[index] if index < len(x_positions) else 50
                    value = str(row[header])
                    pdf.drawString(x, y, value[:25])

                y -= 18

            y -= 10
            pdf.line(50, y, 540, y)
            y -= 25

            pdf.setFont("Helvetica-Bold", 12)
            pdf.drawString(
                330,
                y,
                f"Total Pendapatan: {self.format_rupiah(total_income)}"
            )

            pdf.save()

            messagebox.showinfo("Success", "Laporan PDF berhasil diekspor.")

        except Exception as error:
            messagebox.showerror("Error", f"Gagal mengekspor PDF:\n{error}")
