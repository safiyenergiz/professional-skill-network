from PyQt6 import QtWidgets, uic
from User import User
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from Post import Post
from PostItem import PostItem
from UserProfile import UserProfile

class HomePage(QtWidgets.QMainWindow):
    def __init__(self, user):
        super().__init__()
        uic.loadUi('HomePage.ui', self)
        
        self.db = DatabaseManager()
        self.current_user = user
        self.selected_post_id = None 


        self.label_fullName.setText(f"{self.current_user.get_name()} {self.current_user.get_surname()}")
        header = self.table_coment.horizontalHeader()
        header.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeMode.Stretch)
        

        self.btn_refresh.clicked.connect(self.loadPosts) 
        self.btn_delete.clicked.connect(self.delete_selected_item)
        self.btn_viewprofile.clicked.connect(lambda: self.openWiewProfilePage(self.current_profile, self.current_user))
        self.btn_job.clicked.connect(lambda: self.openJobPage(self.current_user, self.current_profile))
        self.btn_createpost.clicked.connect(lambda: self.openCreatePostPage(self.current_user, self.db))
        self.btn_share_comment.clicked.connect(self.share_comment)
       
        self.btn_network.clicked.connect(self.openNetworkPage)
        self.btn_logout.clicked.connect(self.logout)
        self.btn_messages.clicked.connect(self.openMessagesPage)


        self.loadUserProfile()
        self.loadPosts()

    def loadUserProfile(self):
        query = "SELECT iduser_profile, city, school, department, skill1, skill2, skill3, photo FROM user_profile WHERE iduser_profile=%s"
        self.db.cursor.execute(query, (self.current_user.get_user_id(),))
        row = self.db.cursor.fetchone()
        if row:
            self.current_profile = UserProfile(row[0], row[1], row[2], row[3], row[4], row[5], row[6], row[7])
            self.displayImage(self.current_profile.get_profile_pic())
            self.label_headline.setText(self.current_profile.get_department())
            self.label_university.setText(self.current_profile.get_school())
        else:
            print("Error: Profile data could not be retrieved.")

    def loadPosts(self):
        layout = self.scrollAreaWidgetContents.layout()
        if layout is None:
            layout = QtWidgets.QVBoxLayout(self.scrollAreaWidgetContents)
            self.scrollAreaWidgetContents.setLayout(layout)

        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()


        query = """
            SELECT p.post_id, p.post_content, p.post_image, p.user_id, u.UserName, p.created_at 
            FROM posts p 
            JOIN users u ON p.user_id = u.idUser 
            ORDER BY p.created_at DESC
        """
        self.db.cursor.execute(query)
        rows = self.db.cursor.fetchall()

        for row in rows:

            current_post = Post(row[0], row[1], row[2], row[3], row[4], row[5])
            item_widget = PostItem(current_post)
            
            item_widget.btn_comments.clicked.connect(lambda checked, p=current_post: self.on_comments_clicked(p))
            item_widget.btn_selectPost.clicked.connect(lambda checked, p=current_post: self.select_post_for_comment(p))
            
            layout.addWidget(item_widget)
        
        layout.addStretch()

    def select_post_for_comment(self, post_obj):
        self.selected_post_id = post_obj.get_post_id()
        
        print(f"Selected Post ID: {self.selected_post_id}")

    def share_comment(self):
        if self.selected_post_id is None:
            QMessageBox.warning(self, "Selection Required", "Please select a post to comment on.")
            return

        comment_text = self.txt_coment.text().strip() 
        if not comment_text:
            QMessageBox.warning(self, "Empty Content", "Comment content cannot be empty.")
            return

        query = "INSERT INTO comments (post_id, user_id, comment_text) VALUES (%s, %s, %s)"
        try:
            user_id = self.current_user.get_user_id()
            self.db.cursor.execute(query, (self.selected_post_id, user_id, comment_text))
            self.db.connection.commit()
            
            self.txt_coment.clear()
            self.refresh_comments()
            QMessageBox.information(self, "Success", "Your comment has been published.")
        except Exception as e:
            print(f"Comment Error: {e}")

    def on_comments_clicked(self, post_obj):
        self.selected_post_id = post_obj.get_post_id()
        self.refresh_comments()

    def refresh_comments(self):
        if self.selected_post_id is None: return
        
        self.table_coment.setRowCount(0)
        query = """
            SELECT c.comment_text, u.UserName 
            FROM comments c 
            JOIN users u ON c.user_id = u.idUser 
            WHERE c.post_id = %s
            ORDER BY c.created_at ASC
        """
        self.db.cursor.execute(query, (self.selected_post_id,))
        comments = self.db.cursor.fetchall()
        
        for row_data in comments:
            row_index = self.table_coment.rowCount()
            self.table_coment.insertRow(row_index)
            self.table_coment.setItem(row_index, 0, QtWidgets.QTableWidgetItem(str(row_data[1])))
            self.table_coment.setItem(row_index, 1, QtWidgets.QTableWidgetItem(str(row_data[0])))

    def delete_selected_item(self):
        if self.radiobtn_post.isChecked():
            if self.selected_post_id is None:
                QMessageBox.warning(self, "Selection Required", "Please select a post to delete.")
                return
            
            confirm = QMessageBox.question(self, "Confirmation", "Are you sure you want to delete this post and all its comments?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if confirm == QMessageBox.StandardButton.Yes:
                try:
                    query = "DELETE FROM posts WHERE post_id = %s AND user_id = %s"
                    self.db.cursor.execute(query, (self.selected_post_id, self.current_user.get_user_id()))
                    self.db.connection.commit()
                    
                    if self.db.cursor.rowcount > 0:
                        QMessageBox.information(self, "Success", "The post has been deleted.")
                        self.selected_post_id = None
                        self.loadPosts()
                    else:
                        QMessageBox.warning(self, "Permission Denied", "You can only delete your own posts.")
                except Exception as e:
                    print(f"Post Deletion Error: {e}")

        elif self.radiobtn_coment.isChecked():
            current_row = self.table_coment.currentRow()
            if current_row < 0:
                QMessageBox.warning(self, "Selection Required", "Please select a comment from the table.")
                return
            
            comment_text = self.table_coment.item(current_row, 1).text()
            confirm = QMessageBox.question(self, "Confirmation", "Do you want to delete this comment?",
                                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
            
            if confirm == QMessageBox.StandardButton.Yes:
                try:
                    query = "DELETE FROM comments WHERE comment_text = %s AND user_id = %s"
                    self.db.cursor.execute(query, (comment_text, self.current_user.get_user_id()))
                    self.db.connection.commit()
                    
                    if self.db.cursor.rowcount > 0:
                        QMessageBox.information(self, "Success", "The comment has been deleted.")
                        self.refresh_comments()
                    else:
                        QMessageBox.warning(self, "Permission Denied", "You can only delete your own comments.")
                except Exception as e:
                    print(f"Comment Deletion Error: {e}")
        else:
            QMessageBox.warning(self, "Action Required", "Please select whether to delete a post or a comment.")

    def displayImage(self, path):
        if not path: return
        pixmap = QPixmap(path)
        if not pixmap.isNull():
            scaled = pixmap.scaled(self.label_logo_2.width(), self.label_logo_2.height(), 
                                   Qt.AspectRatioMode.KeepAspectRatio, 
                                   Qt.TransformationMode.SmoothTransformation)
            self.label_logo_2.setPixmap(scaled)
            self.label_logo_2.setText("")

    def openWiewProfilePage(self, user_profile, user):
        from WiewProfilePage import WiewProfilePage
        self.window = WiewProfilePage(user_profile, user)
        self.window.show()
        self.close()

    def openJobPage(self, user, user_profile):
        from Jobs import Jobs
        self.window = Jobs(user, user_profile)
        self.window.show()
        self.close()

    def openCreatePostPage(self, user, db):
        from CreateHomePost import CreateHomePost
        self.window = CreateHomePost(user, db)
        self.window.show()
    
    def openNetworkPage(self):
        from NetworkPage import NetworkPage
        self.network_window = NetworkPage(self.current_user)
        self.network_window.show()
    
    def logout(self):
        """Terminates the current session and returns to the Entrance Page."""
        confirm = QMessageBox.question(self, "Logout", "Are you sure you want to log out?",
                                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if confirm == QMessageBox.StandardButton.Yes:
            from EnterancePage import EnterancePage
            self.login_window = EnterancePage()
            self.login_window.show()
            self.close()
    
    def openMessagesPage(self):
        """Opens the Messages page while passing the current user context."""
        try:
            from MessagesPage import MessagesPage
            self.messages_window = MessagesPage(self.current_user)
            self.messages_window.show()
        except Exception as e:
            print(f"Error opening Messages Page: {e}")

