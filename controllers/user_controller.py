import bcrypt
from models.user import User


class UserController:
    def __init__(self):
        self.user_model = User()

    def get_all_users(self):
        return self.user_model.get_all()

    def search_users(self, keyword):
        if keyword.strip() == "":
            return self.get_all_users()

        return self.user_model.search(
            keyword.strip()
        )

    def add_user(
        self,
        username,
        password,
        full_name,
        role
    ):

        username = username.strip()
        password = password.strip()
        full_name = full_name.strip()
        role = role.strip()

        if (
            username == "" or
            password == "" or
            full_name == "" or
            role == ""
        ):
            return False, "Semua data wajib diisi."

        existing_user = (
            self.user_model.find_by_username(
                username
            )
        )

        if existing_user:
            return False, "Nama pengguna sudah digunakan."

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        success = self.user_model.create(
            username,
            hashed_password,
            full_name,
            role
        )

        if success:
            return True, "Pengguna berhasil ditambahkan."

        return False, "Gagal menambahkan pengguna."

    def update_user(
        self,
        user_id,
        username,
        password,
        full_name,
        role
    ):

        username = username.strip()
        password = password.strip()
        full_name = full_name.strip()
        role = role.strip()

        if user_id is None:
            return False, "Silakan pilih pengguna terlebih dahulu."

        if username == "" or full_name == "":
            return False, "Data wajib tidak boleh kosong."

        existing_user = (
            self.user_model.find_by_username_except_id(
                username,
                user_id
            )
        )

        if existing_user:
            return False, "Nama pengguna sudah digunakan."

        success = self.user_model.update(
            user_id,
            username,
            full_name,
            role
        )

        if not success:
            return False, "Gagal memperbarui pengguna."

        if password != "":

            hashed_password = bcrypt.hashpw(
                password.encode("utf-8"),
                bcrypt.gensalt()
            ).decode("utf-8")

            password_success = (
                self.user_model.update_password(
                    user_id,
                    hashed_password
                )
            )

            if not password_success:
                return (
                    False,
                    "Data pengguna berhasil diperbarui, tetapi kata sandi gagal diperbarui."
                )

        return True, "Pengguna berhasil diperbarui."

    def delete_user(
        self,
        user_id,
        current_user_id
    ):

        if user_id is None:
            return False, "Silakan pilih pengguna terlebih dahulu."

        if str(user_id) == str(current_user_id):
            return (
                False,
                "Anda tidak dapat menghapus akun sendiri."
            )

        success = self.user_model.delete(
            user_id
        )

        if success:
            return True, "Pengguna berhasil dihapus."

        return False, "Gagal menghapus pengguna."