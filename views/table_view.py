import tkinter as tk
from tkinter import ttk, messagebox

from controllers.table_controller import TableController


class TableView:
    def __init__(self, parent, role="admin"):
        self.parent = parent
        self.role = role
        self.controller = TableController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        self.selected_table_id = None

        self.table_number_var = tk.StringVar()
        self.capacity_var = tk.StringVar()
        self.status_var = tk.StringVar(value="available")

        self.status_map = {
            "Tersedia": "available",
            "Terisi": "occupied",
            "Reservasi": "reserved"
        }

        self.reverse_status_map = {
            "available": "Tersedia",
            "occupied": "Terisi",
            "reserved": "Reservasi"
        }

        self.status_var.set("Tersedia")

        self.create_widgets()
        self.load_tables()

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
            text="Manajemen Meja",
            font=("Segoe UI", 22, "bold")
        ).pack(anchor="w", pady=(0, 15))

        form_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        form_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(form_frame, text="Nomor Meja").grid(row=0, column=0, sticky="w", pady=5)
        table_number_entry = ttk.Entry(
            form_frame,
            textvariable=self.table_number_var
        )
        table_number_entry.grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Kapasitas").grid(row=1, column=0, sticky="w", pady=5)
        capacity_entry = ttk.Entry(
            form_frame,
            textvariable=self.capacity_var
        )
        capacity_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Status").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Combobox(
            form_frame,
            textvariable=self.status_var,
            values=["Tersedia", "Terisi", "Reservasi"],
            state="readonly"
        ).grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        if self.role == "cashier":
            table_number_entry.configure(state="readonly")
            capacity_entry.configure(state="readonly")

        form_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(self.parent)
        button_frame.pack(fill="x", pady=(0, 10))

        if self.role == "admin":
            tk.Button(button_frame, text="Add", command=self.add_table, width=14, padx=10, pady=5).pack(side="left", padx=5)
            tk.Button(button_frame, text="Update", command=self.update_table, width=14, padx=10, pady=5).pack(side="left", padx=5)
            tk.Button(button_frame, text="Delete", command=self.delete_table, width=14, padx=10, pady=5).pack(side="left", padx=5)
            tk.Button(button_frame, text="Clear", command=self.clear_form, width=14, padx=10, pady=5).pack(side="left", padx=5)

        else:
            tk.Button(button_frame, text="Update Status", command=self.update_table, width=14, padx=10, pady=5).pack(side="left", padx=5)
            tk.Button(button_frame, text="Clear", command=self.clear_form, width=14, padx=10, pady=5).pack(side="left", padx=5)

        columns = ("no", "table_number", "capacity", "status")

        self.table_tree = ttk.Treeview(
            self.parent,
            columns=columns,
            show="headings"
        )

        self.table_tree.heading("no", text="No")
        self.table_tree.heading("table_number", text="Nomor Meja")
        self.table_tree.heading("capacity", text="Kapasitas")
        self.table_tree.heading("status", text="Status")

        self.table_tree.column("no", width=50, anchor="center")
        self.table_tree.column("table_number", width=180)
        self.table_tree.column("capacity", width=100, anchor="center")
        self.table_tree.column("status", width=120, anchor="center")

        self.table_tree.pack(fill="both", expand=True)
        self.table_tree.bind("<<TreeviewSelect>>", self.select_table)

    def load_tables(self):
        tables = self.controller.get_all_tables()
        self.display_tables(tables)

    def display_tables(self, tables):
        for item in self.table_tree.get_children():
            self.table_tree.delete(item)

        for index, table in enumerate(tables, start=1):
            self.table_tree.insert(
                "",
                "end",
                iid=table["id"],
                values=(
                    index,
                    table["table_number"],
                    table["capacity"],
                    self.reverse_status_map.get(
                        table["status"],
                        table["status"]
                    )
                )
            )

    def add_table(self):
        success, message = self.controller.add_table(
            self.table_number_var.get(),
            self.capacity_var.get(),
            self.status_map.get(self.status_var.get())
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_tables()
        else:
            messagebox.showerror("Error", message)

    def update_table(self):
        success, message = self.controller.update_table(
            self.selected_table_id,
            self.table_number_var.get(),
            self.capacity_var.get(),
            self.status_map.get(self.status_var.get())
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_tables()
        else:
            messagebox.showerror("Error", message)

    def delete_table(self):
        if self.selected_table_id is None:
            messagebox.showerror("Error", "Silakan pilih meja terlebih dahulu.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Yakin ingin menghapus meja ini?"
        )

        if not confirm:
            return

        success, message = self.controller.delete_table(self.selected_table_id)

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_tables()
        else:
            messagebox.showerror("Error", message)

    def select_table(self, event):
        selected_item = self.table_tree.focus()

        if selected_item == "":
            return

        values = self.table_tree.item(selected_item, "values")

        self.selected_table_id = selected_item

        self.table_number_var.set(values[1])
        self.capacity_var.set(values[2])
        self.status_var.set(values[3])

        status_internal = self.status_map.get(
            values[3],
            values[3]
        )

        if not self.controller.can_select_for_order(status_internal):
            print("Meja ini tidak dapat dipilih untuk pesanan baru.")

    def clear_form(self):
        self.selected_table_id = None
        self.table_number_var.set("")
        self.capacity_var.set("")
        self.status_var.set("Tersedia")
        self.table_tree.selection_remove(self.table_tree.selection())
