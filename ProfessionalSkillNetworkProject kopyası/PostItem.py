from PyQt6 import QtWidgets, uic, QtGui
from PyQt6.QtCore import Qt

class PostItem(QtWidgets.QWidget):
    def __init__(self, post_obj):
        super().__init__()
        

        uic.loadUi("PostItem.ui", self)
        

        self._post = post_obj


        self.lbl_user.setText(self._post.get_user_name())
        self.lbl_content.setText(self._post.get_content())
        

        self.update_image()

    def update_image(self):
        image_path = self._post.get_image_path()
        
        if image_path:
            pixmap = QtGui.QPixmap(image_path)
            
            if not pixmap.isNull():

                self.lbl_image.setPixmap(pixmap.scaled(
                    self.lbl_image.width() if self.lbl_image.width() > 0 else 500, 
                    400, 
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                ))
                self.lbl_image.show()
            else:

                self.lbl_image.hide()
        else:

            self.lbl_image.hide()

    def get_post_id(self):
        return self._post.get_post_id()