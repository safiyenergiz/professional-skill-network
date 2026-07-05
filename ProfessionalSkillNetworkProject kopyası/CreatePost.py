from PyQt6 import QtWidgets, uic
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from UserProfile import UserProfile
from User import User
class Createpost(QtWidgets.QMainWindow):
    def __init__(self,user,user_profile):
        super().__init__()
        uic.loadUi("CreatePost.ui",self)
        self.db= DatabaseManager()
        self.current_user = user
        self.current_profile = user_profile
        self.back_btn.clicked.connect(lambda:self.openJobsPage(self.current_user,self.current_profile))
        self.create_job.clicked.connect(self.createPost)
        

        
    def openJobsPage(self,user,user_profile):
        from Jobs import Jobs
        self.window = Jobs(user,user_profile)
        self.window.show()
        self.close()
    
    def createPost(self):
        jobname = self.job_name.text().strip()
        
        description = self.description_job.toPlainText().strip() 
        poster_id = self.current_user.get_user_id()

        if not jobname or not description:
            QMessageBox.warning(self, "EROR", "FİLL THE BLANKS")
            return

        try:

            check_query = "SELECT * FROM job_posting WHERE Job_name = %s AND Description = %s AND Poster_id = %s "
            self.db.cursor.execute(check_query, (jobname, description ,poster_id ))
            result = self.db.cursor.fetchone()

            if result:

                QMessageBox.warning(self, "EROR", "THİS POSTİNG ALREADY SHARİNG")
                return

            else:
                insert_query = "INSERT INTO job_posting (Job_name, Poster_id, Description) VALUES (%s, %s, %s)"
                values = (jobname, poster_id, description)
                
                self.db.cursor.execute(insert_query, values)
                self.db.connection.commit()
                
                QMessageBox.information(self, "success", "job post shared")
                self.openJobsPage(self.current_user, self.current_profile)

        except Exception as e:
            print(f"Database error: {e}")
            self.db.connection.rollback()
    