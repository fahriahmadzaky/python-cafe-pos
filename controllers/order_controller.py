from models.order import Order
from models.transaction import Transaction


class OrderController:
    def __init__(self):
        self.order_model = Order()
        self.transaction_model = Transaction()

    def get_available_tables(self):
        return self.order_model.get_available_tables()

    def get_menus_grouped(self):
        return self.order_model.get_menus_grouped()

    def get_pending_orders(self):
        return self.order_model.get_pending_orders()

    def get_order_items(self, order_id):
        return self.order_model.get_order_items(order_id)

    def save_order(
        self,
        table_id,
        user_id,
        cart_items
    ):

        if table_id is None:
            return False, "Silakan pilih meja."

        if not cart_items:
            return False, "Keranjang masih kosong."

        total_price = 0

        for item in cart_items:

            if item["quantity"] <= 0:
                return False, "Jumlah pesanan harus lebih dari 0."

            if item["quantity"] > item["stock"]:
                return (
                    False,
                    f"Stok {item['name']} tidak mencukupi."
                )

            total_price += item["subtotal"]

        success = self.order_model.save_order(
            table_id,
            user_id,
            total_price,
            cart_items
        )

        if success:
            return True, "Pesanan berhasil disimpan."

        return False, "Gagal menyimpan pesanan."

    def process_payment(
        self,
        order_id,
        payment_method,
        paid_amount
    ):

        if order_id is None:
            return False, "Silakan pilih pesanan tertunda."

        if payment_method not in [
            "cash",
            "qris",
            "transfer"
        ]:
            return False, "Metode pembayaran tidak valid."

        try:
            paid_amount = float(
                paid_amount
            )

        except ValueError:
            return False, "Jumlah pembayaran harus berupa angka."

        order = self.transaction_model.get_order_for_payment(
            order_id
        )

        if order is None:
            return False, "Pesanan tidak ditemukan."

        if order["order_status"] != "pending":
            return False, "Hanya pesanan tertunda yang dapat dibayar."

        total_price = float(
            order["total_price"]
        )

        if paid_amount < total_price:
            return (
                False,
                "Jumlah pembayaran harus lebih besar atau sama dengan total harga."
            )

        items = self.transaction_model.get_order_items_for_stock(
            order_id
        )

        for item in items:

            if item["quantity"] > item["stock"]:
                return (
                    False,
                    "Stok menu tidak mencukupi. Silakan perbarui stok terlebih dahulu."
                )

        change_amount = (
            paid_amount - total_price
        )

        success = self.transaction_model.save_payment(
            order_id,
            order["table_id"],
            payment_method,
            paid_amount,
            change_amount
        )

        if success:
            return (
                True,
                f"Pembayaran berhasil. Kembalian: Rp{change_amount:,.2f}"
            )

        return False, "Gagal memproses pembayaran."