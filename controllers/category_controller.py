from models.category import Category


class CategoryController:
    def __init__(self):
        self.category_model = Category()

    def get_all_categories(self):
        return self.category_model.get_all()

    def search_categories(self, keyword):
        if keyword.strip() == "":
            return self.get_all_categories()

        return self.category_model.search(
            keyword.strip()
        )

    def add_category(
        self,
        category_name,
        description
    ):
        category_name = category_name.strip()
        description = description.strip()

        if category_name == "":
            return False, "Nama kategori wajib diisi."

        existing_category = (
            self.category_model.find_by_name(
                category_name
            )
        )

        if existing_category:
            return False, "Nama kategori sudah digunakan."

        success = self.category_model.create(
            category_name,
            description
        )

        if success:
            return True, "Kategori berhasil ditambahkan."

        return False, "Gagal menambahkan kategori."

    def update_category(
        self,
        category_id,
        category_name,
        description
    ):
        category_name = category_name.strip()
        description = description.strip()

        if category_id is None:
            return False, "Silakan pilih kategori terlebih dahulu."

        if category_name == "":
            return False, "Nama kategori wajib diisi."

        existing_category = (
            self.category_model.find_by_name_except_id(
                category_name,
                category_id
            )
        )

        if existing_category:
            return False, "Nama kategori sudah digunakan."

        success = self.category_model.update(
            category_id,
            category_name,
            description
        )

        if success:
            return True, "Kategori berhasil diperbarui."

        return False, "Gagal memperbarui kategori."

    def delete_category(self, category_id):
        if category_id is None:
            return False, "Silakan pilih kategori terlebih dahulu."

        if self.category_model.is_used_by_menu(
            category_id
        ):
            return (
                False,
                "Kategori tidak dapat dihapus karena masih digunakan oleh menu."
            )

        success = self.category_model.delete(
            category_id
        )

        if success:
            return True, "Kategori berhasil dihapus."

        return False, "Gagal menghapus kategori."