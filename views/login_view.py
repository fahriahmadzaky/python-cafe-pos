import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk
from controllers.auth_controller import AuthController


class LoginView:
    def __init__(self, root, on_login_success):
        self.root = root
        self.on_login_success = on_login_success
        self.auth_controller = AuthController()

        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        self.bg_color = "#F8FAFC"
        self.card_color = "#FFFFFF"
        self.primary_color = "#3B82F6"
        self.primary_hover = "#2563EB"
        self.text_color = "#111827"
        self.muted_color = "#64748B"
        self.border_color = "#E2E8F0"

        self.logo_image = None

        self.create_widgets()

    def create_widgets(self):
        self.root.title("Login - Aplikasi Kasir Cafe")
        self.root.configure(bg=self.bg_color)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Login.TEntry",
                        fieldbackground="white",
                        background="white",
                        bordercolor=self.border_color,
                        lightcolor=self.border_color,
                        darkcolor=self.border_color,
                        borderwidth=1,
                        relief="flat",
                        padding=4)
        style.map("Login.TEntry",
                  bordercolor=[("focus", self.primary_color)],
                  lightcolor=[("focus", self.primary_color)],
                  darkcolor=[("focus", self.primary_color)])

        shell = tk.Frame(self.root, bg=self.bg_color)
        shell.pack(expand=True, fill="both")

        card = tk.Frame(
            shell,
            bg=self.card_color,
            highlightbackground=self.border_color,
            highlightthickness=1,
            bd=0
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=360, height=520)

        try:
            image = Image.open("assets/icons/logo.png")
            self.logo_image = ImageTk.PhotoImage(image.resize((70, 70)))
            tk.Label(card, image=self.logo_image, bg=self.card_color).pack(pady=(28, 8))
        except:
            pass

        tk.Label(card, text="Kasir Cafe", bg=self.card_color, fg=self.text_color,
                 font=("Segoe UI", 24, "bold")).pack(pady=(0, 6))

        tk.Label(card, text="Silakan masuk untuk melanjutkan", bg=self.card_color,
                 fg=self.muted_color, font=("Segoe UI", 10)).pack(pady=(0, 26))

        tk.Label(card, text="Username", bg=self.card_color, fg=self.text_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=34)

        username_entry = ttk.Entry(card, textvariable=self.username_var, style="Login.TEntry")
        username_entry.pack(fill="x", padx=34, pady=(7, 16), ipady=3)

        tk.Label(card, text="Password", bg=self.card_color, fg=self.text_color,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=34)

        password_entry = ttk.Entry(card, textvariable=self.password_var, show="*", style="Login.TEntry")
        password_entry.pack(fill="x", padx=34, pady=(7, 24), ipady=3)

        tk.Button(card, text="Login", command=self.handle_login,
                  bg=self.primary_color, fg="white",
                  activebackground=self.primary_hover, activeforeground="white",
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 11, "bold"), pady=10).pack(fill="x", padx=34)

        tk.Label(card, text="Login menggunakan akun yang telah terdaftar",
                 bg=self.card_color, fg=self.muted_color,
                 font=("Segoe UI", 9)).pack(side="bottom", pady=18)

        username_entry.focus()
        username_entry.bind("<Return>", lambda e: self.handle_login())
        password_entry.bind("<Return>", lambda e: self.handle_login())

    def handle_login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()

        success, result = self.auth_controller.login(username, password)

        if success:
            messagebox.showinfo("Login Berhasil", f"Selamat datang, {result['full_name']}!")
            self.on_login_success(result)
        else:
            messagebox.showerror("Login Gagal", result)