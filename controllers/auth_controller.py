import bcrypt
from models.user import User


class AuthController:
    def __init__(self):
        self.user_model = User()
        self.current_user = None

    def login(self, username, password):

        if username == "" or password == "":
            return False, "Username dan password wajib diisi."

        user = self.user_model.find_by_username(username)

        if user is None:
            return False, "Username tidak ditemukan."

        stored_password = user["password"]

        if not bcrypt.checkpw(
            password.encode("utf-8"),
            stored_password.encode("utf-8")
        ):
            return False, "Password salah."

        self.current_user = {
            "id": user["id"],
            "username": user["username"],
            "full_name": user["full_name"],
            "role": user["role"]
        }

        return True, self.current_user

    def logout(self):
        self.current_user = None