from PyQt6 import QtWidgets, uic
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from UserProfile import UserProfile
from User import User

class WiewProfilePage(QtWidgets.QMainWindow):
    def __init__(self, user_profile, user):
        super().__init__()
        uic.loadUi("WiewProfilePage.ui", self)
        self.db = DatabaseManager()
        self.current_user = user
        self.current_profile = user_profile
        

        self.btn_save.clicked.connect(self.setUserProfile)
        self.btn_pic.clicked.connect(self.chooseProfilePic)


        self.txt_name.setText(self.current_user.get_name())
        self.txt_surname.setText(self.current_user.get_surname())
        self.txt_education.setText(self.current_profile.get_school())
        self.txt_department.setText(self.current_profile.get_department())
        self.txt_city.setText(self.current_profile.get_city())
        self.txt_skill1.setText(self.current_profile.get_skill1())
        self.txt_skill2.setText(self.current_profile.get_skill2())
        self.txt_skill3.setText(self.current_profile.get_skill3())
        

        if self.current_profile.get_profile_pic():
            self.displayImage(self.current_profile.get_profile_pic())

    def chooseProfilePic(self):
        """Dosya seçer ve sadece ekranda gösterir."""
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Image", "", "Image Files (*.png *.jpg *.jpeg)")
        if file_path:
            self.current_profile.set_profile_pic(file_path)
            self.displayImage(file_path)

    def displayImage(self, path):
        """Label içinde resmi düzgünce boyutlandırır."""
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            scaled_pixmap = pixmap.scaled(self.lbl_profile_pic.width(), self.lbl_profile_pic.height(), 
                                         Qt.AspectRatioMode.KeepAspectRatio, 
                                         Qt.TransformationMode.SmoothTransformation)
            self.lbl_profile_pic.setPixmap(scaled_pixmap)
            self.lbl_profile_pic.setText("")

    def setUserProfile(self):

        name = self.txt_name.text().strip()
        surname = self.txt_surname.text().strip()
        education = self.txt_education.text().strip()
        department = self.txt_department.text().strip()
        city = self.txt_city.text().strip()
        skill1 = self.txt_skill1.text().strip()
        skill2 = self.txt_skill2.text().strip()
        skill3 = self.txt_skill3.text().strip()
        photo_path = self.current_profile.get_profile_pic()

        all_fields = [name, surname, education, department, city, skill1, skill2, skill3]
        if "" in all_fields:
            QMessageBox.warning(self, "Error", "Please fill all blanks")
            return

        user_id = self.current_user.get_user_id()

        try:

            sql_user = "UPDATE users SET UserName=%s, UserSurname=%s WHERE idUser=%s"
            self.db.cursor.execute(sql_user, (name, surname, user_id))


            sql_profile = """
                UPDATE user_profile 
                SET city=%s, school=%s, department=%s, skill1=%s, skill2=%s, skill3=%s, photo=%s 
                WHERE iduser_profile=%s
            """
            self.db.cursor.execute(sql_profile, (city, education, department, skill1, skill2, skill3, photo_path, user_id))

            self.db.connection.commit()
            

            self.current_user.set_name(name)
            self.current_user.set_surname(surname)
            
            QMessageBox.information(self, "Success", "Profile updated!")
            
            from HomePage import HomePage 
            self.window = HomePage(self.current_user)
            self.window.show()
            self.close()

        except Exception as e:
            print(f"Update Error: {e}")
            self.db.connection.rollback()
            QMessageBox.critical(self, "Error", f"Update failed: {e}")