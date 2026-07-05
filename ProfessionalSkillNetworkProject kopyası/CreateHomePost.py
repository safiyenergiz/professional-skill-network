from PyQt6 import QtWidgets, uic, QtGui
from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtCore import Qt

class CreateHomePost(QtWidgets.QMainWindow):
    def __init__(self, user, db_manager):
        super().__init__()

        uic.loadUi("CreateHomePost.ui", self)
        
        self._current_user = user
        self._db = db_manager
        self._selected_image_path = ""


        self.pushButton_2.clicked.connect(self.choose_picture)
        self.pushButton.clicked.connect(self.share_post)

    def choose_picture(self):

        file_path, _ = QFileDialog.getOpenFileName(
            self, "Choose image", "", "Image Files (*.png *.jpg *.jpeg)"
        )
        
        if file_path:
            self._selected_image_path = file_path
            
            pixmap = QtGui.QPixmap(file_path)
            

            self.label.setPixmap(pixmap.scaled(
                self.label.width(), 
                self.label.height(), 
                aspectRatioMode=Qt.AspectRatioMode.KeepAspectRatio
            ))
            print(f"Image selected successfully: {file_path}")

    def share_post(self):

        content = self.lineEdit.text().strip()
        user_id = self._current_user.get_user_id()

        if not content:
            QMessageBox.warning(self, "Error", "You cannot post empty content!")
            return

        
        query = "INSERT INTO posts (user_id, post_content, post_image) VALUES (%s, %s, %s)"
        
        try:

            self._db.cursor.execute(query, (user_id, content, self._selected_image_path))
            self._db.connection.commit()
            
            QMessageBox.information(self, "Successful", "Post shared successfully!")
            self.close()
        except Exception as e:
            print(f"An error occurred while sharing the post: {e}")
            QMessageBox.critical(self, "Error", f"Database error: {e}")