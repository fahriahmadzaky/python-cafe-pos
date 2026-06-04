import os

from models.menu import Menu
from models.category import Category


class MenuController:
    def __init__(self):
        self.menu_model = Menu()
        self.category_model = Category()

    def get_all_menus(self):
        return self.menu_model.get_all()

    def get_categories(self):
        return self.category_model.get_all()

    def search_menus(self, keyword):
        if keyword.strip() == "":
            return self.get_all_menus()

        return self.menu_model.search_by_name(
            keyword.strip()
        )

    def filter_menus_by_category(self, category_id):
        if category_id is None:
            return self.get_all_menus()

        return self.menu_model.filter_by_category(
            category_id
        )

    def validate_image(self, image_path):
        allowed_extensions = [
            ".jpg",
            ".jpeg",
            ".png"
        ]

        if image_path == "":
            return True

        extension = os.path.splitext(
            image_path
        )[1].lower()

        return extension in allowed_extensions

    def get_low_stock_menus(self):
        return self.menu_model.get_low_stock_menus()

    def validate_menu_data(
        self,
        name,
        category_id,
        price,
        stock,
        image_path
    ):

        if name.strip() == "":
            return False, "Nama menu wajib diisi."

        if category_id is None:
            return False, "Silakan pilih kategori."

        try:
            price = float(price)

            if price <= 0:
                return False, "Harga harus lebih dari 0."

        except ValueError:
            return False, "Harga harus berupa angka."

        try:
            stock = int(stock)

            if stock < 0:
                return False, "Stok tidak boleh kurang dari 0."

        except ValueError:
            return False, "Stok harus berupa angka."

        if not self.validate_image(image_path):
            return (
                False,
                "Format gambar harus JPG, JPEG, atau PNG."
            )

        return True, "Valid"

    def add_menu(
        self,
        category_id,
        name,
        price,
        stock,
        image_path,
        is_available
    ):

        valid, message = self.validate_menu_data(
            name,
            category_id,
            price,
            stock,
            image_path
        )

        if not valid:
            return False, message

        if self.menu_model.find_by_name(
            name.strip()
        ):
            return False, "Nama menu sudah digunakan."

        success = self.menu_model.create(
            category_id,
            name.strip(),
            float(price),
            int(stock),
            image_path,
            is_available
        )

        if success:
            return True, "Menu berhasil ditambahkan."

        return False, "Gagal menambahkan menu."

    def update_menu(
        self,
        menu_id,
        category_id,
        name,
        price,
        stock,
        image_path,
        is_available
    ):

        if menu_id is None:
            return False, "Silakan pilih menu terlebih dahulu."

        valid, message = self.validate_menu_data(
            name,
            category_id,
            price,
            stock,
            image_path
        )

        if not valid:
            return False, message

        existing_menu = (
            self.menu_model.find_by_name_except_id(
                name.strip(),
                menu_id
            )
        )

        if existing_menu:
            return False, "Nama menu sudah digunakan."

        success = self.menu_model.update(
            menu_id,
            category_id,
            name.strip(),
            float(price),
            int(stock),
            image_path,
            is_available
        )

        if success:
            return True, "Menu berhasil diperbarui."

        return False, "Gagal memperbarui menu."

    def delete_menu(self, menu_id):

        if menu_id is None:
            return False, "Silakan pilih menu terlebih dahulu."

        success = self.menu_model.delete(menu_id)

        if success:
            return True, "Menu berhasil dihapus."

        return False, "Gagal menghapus menu."