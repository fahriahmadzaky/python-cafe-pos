import tkinter as tk

from views.login_view import LoginView
from views.main_view import MainView


class CafePOSApp:
    def __init__(self):
        self.root = tk.Tk()
        self.show_login()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login(self):
        self.clear_window()
        self.root.withdraw()

        try:
            self.root.state("normal")
        except tk.TclError:
            pass

        self.root.minsize(0, 0)
        self.root.resizable(False, False)

        LoginView(self.root, self.show_main_view)
        self.root.after(50, self._apply_login_geometry)

    def _apply_login_geometry(self):
        width, height = 460, 600
        self.root.update_idletasks()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        x = (sw - width) // 2
        y = (sh - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.deiconify()

    def show_main_view(self, user):
        self.clear_window()
        self.root.resizable(True, True)
        self.root.state("zoomed")
        MainView(self.root, user, self.show_login)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = CafePOSApp()
    app.run()