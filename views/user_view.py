import tkinter as tk
from tkinter import ttk, messagebox

from controllers.user_controller import UserController


class UserView:
    def __init__(self, parent, current_user):
        self.parent = parent
        self.current_user = current_user
        self.controller = UserController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        self.selected_user_id = None

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.full_name_var = tk.StringVar()
        self.role_var = tk.StringVar(value="cashier")
        self.search_var = tk.StringVar()

        self.role_map = {
            "Admin": "admin",
            "Kasir": "cashier"
        }

        self.reverse_role_map = {
            "admin": "Admin",
            "cashier": "Kasir"
        }

        self.role_var.set("Kasir")

        self.empty_label = None

        self.create_widgets()
        self.load_users()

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
            text="Manajemen Pengguna",
            font=("Segoe UI", 22, "bold")
        )
        title.pack(anchor="w", pady=(0, 15))

        form_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        form_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(form_frame, text="Username").grid(row=0, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.username_var).grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Password").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.password_var, show="*").grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Nama Lengkap").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(form_frame, textvariable=self.full_name_var).grid(row=2, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Role").grid(row=3, column=0, sticky="w", pady=5)
        role_combo = ttk.Combobox(
            form_frame,
            textvariable=self.role_var,
            values=("Admin", "Kasir"),
            state="readonly"
        )
        role_combo.grid(row=3, column=1, sticky="ew", padx=10, pady=5)

        form_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(self.parent)
        button_frame.pack(fill="x", pady=(0, 10))

        tk.Button(button_frame, text="Add", command=self.add_user, width=14, padx=10, pady=5).pack(side="left", padx=(0, 5))
        tk.Button(button_frame, text="Update", command=self.update_user, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(button_frame, text="Delete", command=self.delete_user, width=14, padx=10, pady=5).pack(side="left", padx=5)
        tk.Button(button_frame, text="Clear", command=self.clear_form, width=14, padx=10, pady=5).pack(side="left", padx=5)

        search_frame = ttk.Frame(self.parent)
        search_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(search_frame, text="Pencarian").pack(side="left")

        ttk.Entry(
            search_frame,
            textvariable=self.search_var
        ).pack(side="left", fill="x", expand=True, padx=10)

        tk.Button(
            search_frame,
            text="Search",
            width=14,
            padx=10,
            pady=5,
            command=self.search_users
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            search_frame,
            text="Reset",
            width=14,
            padx=10,
            pady=5,
            command=self.reset_search
        ).pack(side="left")

        table_frame = ttk.Frame(self.parent)
        table_frame.pack(fill="both", expand=True)

        columns = ("no", "username", "full_name", "role")

        self.user_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.user_table.heading("no", text="No")
        self.user_table.heading("username", text="Username")
        self.user_table.heading("full_name", text="Nama Lengkap")
        self.user_table.heading("role", text="Role")

        self.user_table.column("no", width=50, anchor="center")
        self.user_table.column("username", width=150)
        self.user_table.column("full_name", width=200)
        self.user_table.column("role", width=100, anchor="center")

        self.user_table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.user_table.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.user_table.configure(yscrollcommand=scrollbar.set)
        self.user_table.bind("<<TreeviewSelect>>", self.select_user)

        self.empty_label = ttk.Label(
            self.parent,
            text="Data pengguna tidak ditemukan."
        )

    def load_users(self):
        users = self.controller.get_all_users()
        self.display_users(users)

    def display_users(self, users):
        for item in self.user_table.get_children():
            self.user_table.delete(item)

        if not users:
            self.empty_label.pack(anchor="w", pady=10)
            return

        self.empty_label.pack_forget()

        for index, user in enumerate(users, start=1):
            self.user_table.insert(
                "",
                "end",
                iid=user["id"],
                values=(
                    index,
                    user["username"],
                    user["full_name"],
                    self.reverse_role_map.get(
                        user["role"],
                        user["role"]
                    )
                )
            )

    def add_user(self):
        success, message = self.controller.add_user(
            self.username_var.get(),
            self.password_var.get(),
            self.full_name_var.get(),
            self.role_map.get(
                self.role_var.get()
            )
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_users()
        else:
            messagebox.showerror("Error", message)

    def update_user(self):
        success, message = self.controller.update_user(
            self.selected_user_id,
            self.username_var.get(),
            self.password_var.get(),
            self.full_name_var.get(),
            self.role_map.get(
                self.role_var.get()
            )
        )

        if success:
            messagebox.showinfo(
                "Success",
                message
            )

            self.clear_form()
            self.load_users()

        else:
            messagebox.showerror(
                "Error",
                message
            )

    def delete_user(self):
        if self.selected_user_id is None:
            messagebox.showerror("Error", "Silakan pilih pengguna terlebih dahulu.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Yakin ingin menghapus pengguna ini?"
        )

        if not confirm:
            return

        success, message = self.controller.delete_user(
            self.selected_user_id,
            self.current_user["id"]
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_users()
        else:
            messagebox.showerror("Error", message)

    def search_users(self):
        users = self.controller.search_users(self.search_var.get())
        self.display_users(users)

    def reset_search(self):
        self.search_var.set("")
        self.load_users()

    def select_user(self, event):
        selected_item = self.user_table.focus()

        if selected_item == "":
            return

        values = self.user_table.item(selected_item, "values")

        self.selected_user_id = selected_item
        self.username_var.set(values[1])
        self.full_name_var.set(values[2])
        self.role_var.set(values[3])
        self.password_var.set("")

    def clear_form(self):
        self.selected_user_id = None
        self.username_var.set("")
        self.password_var.set("")
        self.full_name_var.set("")
        self.role_var.set("Kasir")
        self.user_table.selection_remove(
            self.user_table.selection()
        )
