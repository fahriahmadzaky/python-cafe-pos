import tkinter as tk
from tkinter import ttk, messagebox

from controllers.category_controller import CategoryController


class CategoryView:
    def __init__(self, parent):
        self.parent = parent
        self.controller = CategoryController()

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.configure_styles()

        self.selected_category_id = None
        self.category_name_var = tk.StringVar()
        self.description_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.empty_label = None

        self.create_widgets()
        self.load_categories()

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
            text="Manajemen Kategori",
            font=("Segoe UI", 22, "bold")
        )
        title.pack(anchor="w", pady=(0, 15))

        form_frame = ttk.LabelFrame(self.parent, text="", padding=10)
        form_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(form_frame, text="Nama Kategori").grid(
            row=0,
            column=0,
            sticky="w",
            pady=5
        )

        ttk.Entry(
            form_frame,
            textvariable=self.category_name_var
        ).grid(row=0, column=1, sticky="ew", padx=10, pady=5)

        ttk.Label(form_frame, text="Deskripsi").grid(
            row=1,
            column=0,
            sticky="w",
            pady=5
        )

        ttk.Entry(
            form_frame,
            textvariable=self.description_var
        ).grid(row=1, column=1, sticky="ew", padx=10, pady=5)

        form_frame.columnconfigure(1, weight=1)

        button_frame = ttk.Frame(self.parent)
        button_frame.pack(fill="x", pady=(0, 10))

        tk.Button(
            button_frame,
            text="Add",
            width=14,
            padx=10,
            pady=5,
            command=self.add_category
        ).pack(side="left", padx=(0, 5))

        tk.Button(
            button_frame,
            text="Update",
            width=14,
            padx=10,
            pady=5,
            command=self.update_category
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Delete",
            width=14,
            padx=10,
            pady=5,
            command=self.delete_category
        ).pack(side="left", padx=5)

        tk.Button(
            button_frame,
            text="Clear",
            width=14,
            padx=10,
            pady=5,
            command=self.clear_form
        ).pack(side="left", padx=5)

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
            command=self.search_categories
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

        columns = ("no", "category_name", "description", "total_menus")

        self.category_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        self.category_table.heading("no", text="No")
        self.category_table.heading("category_name", text="Nama Kategori")
        self.category_table.heading("description", text="Deskripsi")
        self.category_table.heading("total_menus", text="Total Menu")

        self.category_table.column("no", width=50, anchor="center")
        self.category_table.column("category_name", width=180)
        self.category_table.column("description", width=300)
        self.category_table.column("total_menus", width=100, anchor="center")

        self.category_table.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.category_table.yview
        )
        scrollbar.pack(side="right", fill="y")

        self.category_table.configure(yscrollcommand=scrollbar.set)
        self.category_table.bind("<<TreeviewSelect>>", self.select_category)

        self.empty_label = ttk.Label(
            self.parent,
            text="Data kategori tidak ditemukan."
        )

    def load_categories(self):
        categories = self.controller.get_all_categories()
        self.display_categories(categories)

    def display_categories(self, categories):
        for item in self.category_table.get_children():
            self.category_table.delete(item)

        if not categories:
            self.empty_label.pack(anchor="w", pady=10)
            return

        self.empty_label.pack_forget()

        for index, category in enumerate(categories, start=1):
            self.category_table.insert(
                "",
                "end",
                iid=category["id"],
                values=(
                    index,
                    category["category_name"],
                    category["description"],
                    category["total_menus"]
                )
            )

    def add_category(self):
        success, message = self.controller.add_category(
            self.category_name_var.get(),
            self.description_var.get()
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_categories()
        else:
            messagebox.showerror("Error", message)

    def update_category(self):
        success, message = self.controller.update_category(
            self.selected_category_id,
            self.category_name_var.get(),
            self.description_var.get()
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_categories()
        else:
            messagebox.showerror("Error", message)

    def delete_category(self):
        if self.selected_category_id is None:
            messagebox.showerror("Error", "Silakan pilih kategori terlebih dahulu.")
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Yakin ingin menghapus kategori ini?"
        )

        if not confirm:
            return

        success, message = self.controller.delete_category(
            self.selected_category_id
        )

        if success:
            messagebox.showinfo("Success", message)
            self.clear_form()
            self.load_categories()
        else:
            messagebox.showerror("Error", message)

    def search_categories(self):
        categories = self.controller.search_categories(
            self.search_var.get()
        )
        self.display_categories(categories)

    def reset_search(self):
        self.search_var.set("")
        self.load_categories()

    def select_category(self, event):
        selected_item = self.category_table.focus()

        if selected_item == "":
            return

        values = self.category_table.item(selected_item, "values")

        self.selected_category_id = selected_item
        self.category_name_var.set(values[1])
        self.description_var.set(values[2])

    def clear_form(self):
        self.selected_category_id = None
        self.category_name_var.set("")
        self.description_var.set("")
        self.category_table.selection_remove(
            self.category_table.selection()
        )
