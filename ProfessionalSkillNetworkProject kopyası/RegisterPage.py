from PyQt6 import QtWidgets, uic
from User import User
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox

class RegisterPage(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()

        uic.loadUi('RegisterPage.ui', self) 
        
        self.db = DatabaseManager()
        

        self.btn_register.clicked.connect(self.handle_register)
        self.btn_back.clicked.connect(self.openEnterancePage)
        
        self.check_pass.stateChanged.connect(self.toggle_password_visibility)

    def toggle_password_visibility(self):
        if self.check_pass.isChecked():
            self.txt_user_pass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Normal)
        else:
            self.txt_user_pass.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)

    def handle_register(self):

        name = self.txt_user_name.text().strip()
        surname = self.txt_user_surname.text().strip()
        email = self.txt_user_email.text().strip()
        password = self.txt_user_pass.text()


        if not name or not surname or not email or not password:
            QMessageBox.warning(self, "Hata", "Lütfen tüm alanları doldurun!")
            return


        if not User.check_email(email):
            QMessageBox.warning(self, "Hata", "Geçersiz email formatı!")
            return
            
        if not User.Is_password_Good(password):
            QMessageBox.warning(self, "Hata", "Lütfen daha güçlü bir şifre seçin!")
            return


        try:
            hashed_password = User.hash_password(password)
            new_user = User(name=name, surname=surname, email=email, password=hashed_password)


            query = "INSERT INTO users (UserName, UserSurname, UserEmail, UserPassword) VALUES (%s, %s, %s, %s)"
            values = (new_user.get_name(), new_user.get_surname(), new_user.get_email(), new_user.get_password())
            
            self.db.cursor.execute(query, values)
            

            user_id = self.db.cursor.lastrowid 
            

            if not user_id:
                self.db.cursor.execute("SELECT idUser FROM users WHERE UserEmail=%s", (email,))
                user_id = self.db.cursor.fetchone()[0]


            query_profile = "INSERT INTO user_profile (iduser_profile) VALUES (%s)"
            self.db.cursor.execute(query_profile, (user_id,))


            self.db.connection.commit()

            QMessageBox.information(self, "Success", f"Registration successful! Welcome aboard {name}.")
            

            self.txt_user_name.clear()
            self.txt_user_surname.clear()
            self.txt_user_email.clear()
            self.txt_user_pass.clear()

        except Exception as e:

            self.db.connection.rollback()
            QMessageBox.critical(self, "Error", f"Database Error: {str(e)}")

    def openEnterancePage(self):
        from EnterancePage import EnterancePage
        self.window = EnterancePage()
        self.window.show()
        self.close()