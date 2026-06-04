from models.table import CafeTable


class TableController:
    def __init__(self):
        self.table_model = CafeTable()

    def get_all_tables(self):
        return self.table_model.get_all()

    def get_available_tables(self):
        return self.table_model.get_available_tables()

    def validate_table_data(
        self,
        table_number,
        capacity,
        status
    ):

        if table_number.strip() == "":
            return False, "Nomor meja wajib diisi."

        try:
            capacity = int(capacity)

            if capacity <= 0:
                return (
                    False,
                    "Kapasitas harus lebih dari 0."
                )

        except ValueError:
            return (
                False,
                "Kapasitas harus berupa angka."
            )

        if status not in [
            "available",
            "occupied",
            "reserved"
        ]:
            return False, "Status meja tidak valid."

        return True, "Valid"

    def add_table(
        self,
        table_number,
        capacity,
        status
    ):

        table_number = table_number.strip()

        valid, message = self.validate_table_data(
            table_number,
            capacity,
            status
        )

        if not valid:
            return False, message

        if self.table_model.find_by_number(
            table_number
        ):
            return False, "Nomor meja sudah digunakan."

        success = self.table_model.create(
            table_number,
            int(capacity),
            status
        )

        if success:
            return True, "Meja berhasil ditambahkan."

        return False, "Gagal menambahkan meja."

    def update_table(
        self,
        table_id,
        table_number,
        capacity,
        status
    ):

        if table_id is None:
            return False, "Silakan pilih meja terlebih dahulu."

        table_number = table_number.strip()

        valid, message = self.validate_table_data(
            table_number,
            capacity,
            status
        )

        if not valid:
            return False, message

        if self.table_model.find_by_number_except_id(
            table_number,
            table_id
        ):
            return False, "Nomor meja sudah digunakan."

        success = self.table_model.update(
            table_id,
            table_number,
            int(capacity),
            status
        )

        if success:
            return True, "Meja berhasil diperbarui."

        return False, "Gagal memperbarui meja."

    def delete_table(self, table_id):

        if table_id is None:
            return False, "Silakan pilih meja terlebih dahulu."

        success = self.table_model.delete(
            table_id
        )

        if success:
            return True, "Meja berhasil dihapus."

        return False, "Gagal menghapus meja."

    def can_select_for_order(self, status):
        return status == "available"