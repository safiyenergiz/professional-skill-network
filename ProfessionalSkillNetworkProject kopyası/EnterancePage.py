from PyQt6 import QtWidgets, uic
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox
from User import User

class EnterancePage(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        uic.loadUi('EnterancePage.ui', self)

        self.db = DatabaseManager()
        self.btn_enter.clicked.connect(self.enterHomePage)
        self.check_pass.stateChanged.connect(self.visible)
        self.btn_register.clicked.connect(self.goToRegister)

    def enterHomePage(self):
        email = self.txt_enter_email.text().strip()
        password = self.txt_enter_pass.text()


        query = "SELECT idUser, UserName, UserSurname, UserEmail, UserPassword FROM users WHERE UserEmail=%s"
        self.db.cursor.execute(query, (email,))
        row = self.db.cursor.fetchone()


        if row is not None:

            self.user = User(
                user_id=row[0],
                name=row[1],
                surname=row[2],
                email=row[3],
                password=row[4]
            )


            hashed_password = self.user.get_password()

            if User.check_password(password, hashed_password):
                print("Logged in successfully.")
                self.openHomePage(self.user)
            else:
                QMessageBox.critical(self, "Error", "Wrong password!")
        else:

            QMessageBox.warning(self, "Login error ", " No account found with this email address!")

    def openHomePage(self, user):
        from HomePage import HomePage
        self.window = HomePage(user)
        self.window.show()
        self.close()

    def visible(self):
        if self.check_pass.isChecked():
            self.txt_enter_pass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Normal)
        else:
            self.txt_enter_pass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)

    def goToRegister(self):
        from RegisterPage import RegisterPage
        self.window = RegisterPage()
        self.window.show()
        self.close()