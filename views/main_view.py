import tkinter as tk
from tkinter import ttk
from datetime import datetime


from views.user_view import UserView
from views.category_view import CategoryView
from views.menu_view import MenuView
from views.table_view import TableView
from views.order_view import OrderView
from views.report_view import ReportView
from views.transaction_view import TransactionView
from views.dashboard_view import DashboardView


class MainView:
    def __init__(self, root, user, on_logout):
        self.root = root
        self.user = user
        self.on_logout = on_logout

        self.sidebar = None
        self.content_frame = None

        # Fresh Gen Z color palette for this view only
        self.bg_color = "#F8FAFC"
        self.surface_color = "#FFFFFF"
        self.sidebar_color = "#111827"
        self.sidebar_hover = "#1F2937"
        self.primary_color = "#3B82F6"
        self.accent_color = "#06B6D4"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"
        self.field_color = "#F8FAFC"
        self.warning_bg = "#FFF7ED"
        self.warning_fg = "#EA580C"

        self.create_layout()

    def create_layout(self):
        self.root.title("Dashboard Aplikasi Kasir Cafe")
        self.root.configure(bg=self.bg_color)
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.attributes("-zoomed", True)
        self.root.minsize(1050, 680)
        self.configure_styles()

        self.sidebar = tk.Frame(self.root, bg=self.sidebar_color, width=235)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        main_area=tk.Frame(self.root,bg=self.bg_color)
        main_area.pack(side='right', expand=True, fill='both')

        topbar=tk.Frame(main_area,bg=self.surface_color,height=52,highlightbackground=self.border_color,highlightthickness=1)
        topbar.pack(fill='x',padx=18,pady=(12,0))
        topbar.pack_propagate(False)

        tk.Frame(topbar,bg=self.surface_color).pack(side='left',expand=True,fill='x')
        clock_label=tk.Label(topbar,bg=self.surface_color,fg=self.muted_color,font=('Segoe UI',10,'bold'))
        clock_label.pack(side='right',padx=18)

        def update_top_clock():
            clock_label.configure(text=datetime.now().strftime('%d %B %Y • %H:%M:%S'))
            clock_label.after(1000, update_top_clock)
        update_top_clock()

        self.content_frame = tk.Frame(main_area, bg=self.bg_color, padx=28, pady=24)
        self.content_frame.pack(side="right", expand=True, fill="both")

        self.create_sidebar()
        self.show_dashboard()

    def configure_styles(self):
        style = ttk.Style()
        style.configure("TNotebook", background=self.bg_color, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(16, 9), font=("Segoe UI", 10, "bold"))
        style.configure("TLabelframe", background=self.bg_color, bordercolor=self.border_color)
        style.configure("TLabelframe.Label", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10, "bold"))
        style.configure("TFrame", background=self.bg_color)
        style.configure("TLabel", background=self.bg_color, foreground=self.text_color, font=("Segoe UI", 10))

    def create_sidebar(self):
        header = tk.Frame(self.sidebar, bg=self.sidebar_color)
        header.pack(fill="x", padx=18, pady=(24, 22))

        tk.Label(header, text="Kasir Cafe", bg=self.sidebar_color, fg="white", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Dengan Manajemen Meja", bg=self.sidebar_color, fg="#CBD5E1", font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 0))

        profile = tk.Frame(self.sidebar, bg="#1F2937", highlightbackground="#334155", highlightthickness=1)
        profile.pack(fill="x", padx=16, pady=(0, 20))
        tk.Label(profile, text=self.user['full_name'], bg="#1F2937", fg="white", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 2))
        tk.Label(profile, text=f"Role: {self.user['role']}", bg="#1F2937", fg="#CBD5E1", font=("Segoe UI", 9)).pack(anchor="w", padx=12, pady=(0, 10))

        if self.user["role"] == "admin":
            menus = [
                ("Dashboard", self.show_dashboard),
                ("Pengguna", self.show_users),
                ("Kategori", self.show_categories),
                ("Menu", self.show_menus),
                ("Meja", self.show_tables),
                ("Transaksi", self.show_transactions),
                ("Laporan", self.show_reports),
            ]
        else:
            menus = [
                ("Dashboard", self.show_dashboard),
                ("Meja", self.show_tables),
                ("Pesanan", self.show_orders),
                ("Transaksi", self.show_transactions),
            ]

        for text, command in menus:
            self.sidebar_button(text, command).pack(fill="x", padx=16, pady=4)

        tk.Frame(self.sidebar, bg=self.sidebar_color).pack(expand=True, fill="both")
        logout_btn = self.sidebar_button("Logout", self.on_logout, danger=True)
        logout_btn.pack(fill="x", padx=16, pady=(0, 22))

    def sidebar_button(self, text, command, danger=False):
        bg = "#EF4444" if danger else self.sidebar_color
        hover = "#DC2626" if danger else self.sidebar_hover
        btn = tk.Button(
            self.sidebar,
            text=text,
            command=command,
            bg=bg,
            fg="white",
            activebackground=hover,
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            anchor="w",
            padx=14,
            pady=10,
            font=("Segoe UI", 10, "bold")
        )
        btn.bind("<Enter>", lambda e: btn.configure(bg=hover))
        btn.bind("<Leave>", lambda e: btn.configure(bg=bg))
        return btn

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def page_header(self, title, subtitle=None):
        header = tk.Frame(self.content_frame, bg=self.bg_color)
        header.pack(fill="x", pady=(0, 20))
        left = tk.Frame(header, bg=self.bg_color)
        left.pack(side="left")
        tk.Label(left, text=title, bg=self.bg_color, fg=self.text_color, font=("Segoe UI", 22, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(left, text=subtitle, bg=self.bg_color, fg=self.muted_color, font=("Segoe UI", 10)).pack(anchor="w", pady=(3, 0))
        

    def show_dashboard(self):
        self.clear_content()
        self.page_header("Dashboard")
        colors = {
            "bg": self.bg_color,
            "surface": self.surface_color,
            "border": self.border_color,
            "text": self.text_color,
            "muted": self.muted_color,
            "accent": self.accent_color
        }
        DashboardView(self.content_frame, colors)

    def show_users(self):
        self.clear_content()
        UserView(self.content_frame, self.user)

    def show_categories(self):
        self.clear_content()
        CategoryView(self.content_frame)

    def show_menus(self):
        self.clear_content()
        MenuView(self.content_frame)

    def show_tables(self):
        self.clear_content()
        TableView(self.content_frame, self.user["role"])

    def show_orders(self):
        self.clear_content()
        OrderView(self.content_frame, self.user)

    def show_transactions(self):
        self.clear_content()
        TransactionView(self.content_frame)

    def show_reports(self):
        self.clear_content()
        ReportView(self.content_frame)

    def show_placeholder(self, title_text):
        self.clear_content()
        self.page_header(title_text, f"Halaman {title_text} akan dikembangkan pada tahap berikutnya.")
