import tkinter as tk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from controllers.report_controller import ReportController


class DashboardView:
    def __init__(self, parent, colors):
        self.parent = parent
        self.report_controller = ReportController()
        self.bg_color = colors["bg"]
        self.surface_color = colors["surface"]
        self.border_color = colors["border"]
        self.text_color = colors["text"]
        self.muted_color = colors["muted"]
        self.accent_color = colors["accent"]
        self.render()

    def render(self):
        summary = self.report_controller.get_dashboard_summary()

        card_frame = tk.Frame(self.parent, bg=self.bg_color)
        card_frame.pack(fill="x", pady=(0, 20))

        cards = [
            ("Penjualan Hari Ini", f"Rp {float(summary['total_sales_today']):,.2f}"),
            ("Transaksi Hari Ini", summary["total_transactions_today"]),
            ("Meja Terisi", summary["occupied_tables"]),
            ("Menu Terlaris", summary["best_selling_menu"]),
        ]

        for index, (label, value) in enumerate(cards):
            card = tk.Frame(card_frame, bg=self.surface_color, highlightbackground=self.border_color, highlightthickness=1)
            card.grid(row=0, column=index, padx=7, sticky="nsew")
            tk.Label(card, text=label, bg=self.surface_color, fg=self.muted_color, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(16, 6))
            tk.Label(card, text=str(value), bg=self.surface_color, fg=self.text_color, font=("Segoe UI", 18, "bold"), wraplength=190, justify="left").pack(anchor="w", padx=18, pady=(0, 18))
            card_frame.columnconfigure(index, weight=1, uniform="cards")

        chart_container = tk.Frame(self.parent, bg=self.bg_color)
        chart_container.pack(fill="both", expand=True)

        low_stock_items = self.report_controller.get_low_stock_alert()

        if low_stock_items:
            alert_frame = tk.Frame(chart_container,bg=self.surface_color,padx=14,pady=14)
            alert_frame.pack(side="left",anchor="n",padx=(0,14))

            tk.Label(alert_frame,text=f"Stok Menipis ({len(low_stock_items)})",bg=self.surface_color,fg=self.text_color,font=("Segoe UI",12,"bold")).pack(anchor="w", pady=(0,10))

            for item in low_stock_items:
                tk.Label(alert_frame,text=f"• {item['name']} — Sisa {item['stock']}",bg=self.surface_color,fg=self.text_color,font=("Segoe UI",10)).pack(anchor="w", pady=3)

        sales_chart_frame = tk.Frame(chart_container,bg=self.surface_color,padx=12,pady=12)
        sales_chart_frame.pack(side="top", fill="x", expand=False)

        tk.Label(sales_chart_frame,text="Grafik Penjualan per Tanggal",bg=self.surface_color,fg=self.text_color,font=("Segoe UI",12,"bold")).pack(anchor="w", pady=(0,8))

        chart_data = self.report_controller.get_sales_chart_data()

        if not chart_data:
            tk.Label(sales_chart_frame,text="Belum ada data penjualan.",bg=self.surface_color,fg=self.muted_color).pack(anchor="w")
            return

        dates = [str(item["sales_date"]) for item in chart_data]
        sales = [float(item["total_sales"]) for item in chart_data]

        sales_figure = Figure(figsize=(9.5, 3.8), dpi=100, facecolor=self.surface_color)
        sales_chart = sales_figure.add_subplot(111)
        sales_chart.bar(dates, sales, color=self.accent_color)
        sales_chart.set_title("Penjualan per Tanggal")
        sales_chart.set_xlabel("Tanggal")
        sales_chart.set_ylabel("Total Penjualan")
        sales_chart.tick_params(axis="x", rotation=30)
        sales_figure.tight_layout()

        sales_canvas = FigureCanvasTkAgg(sales_figure, master=sales_chart_frame)
        sales_canvas.draw()
        sales_canvas.get_tk_widget().pack(fill="both", expand=True)
