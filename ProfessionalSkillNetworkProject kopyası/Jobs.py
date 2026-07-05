from PyQt6 import QtWidgets, uic
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from UserProfile import UserProfile
from User import User
 
class Jobs(QtWidgets.QMainWindow):
    def __init__(self,user,user_profile):
        super().__init__()
        uic.loadUi("Jobs.ui",self)
        self.db =DatabaseManager()
        self.current_user = user
        self.current_profile = user_profile
        self.btn_postJob.clicked.connect(lambda:self.openCreatePost(self.current_user,self.current_profile))
        self.btn_applyJob.clicked.connect(lambda: self.applyForJob(self.current_profile))
        self.btn_detail.clicked.connect(self.showDetail)
        self.btn_applications.clicked.connect(self.openMyApplications)
        self.btn_managejobs.clicked.connect(lambda:self.openManageJobs(self.current_user,self.current_profile ))
        self.loadRecommendedJobs()
        self.fillProfileSummary()
        self.btn_reset.clicked.connect(self.reset)
        self.btn_home.clicked.connect(lambda:self.goHome(self.current_user))
        self.btn_search.clicked.connect(self.searchJobs)
    


    def openCreatePost(self,user,user_profile):
        from CreatePost import Createpost
        self.window= Createpost(user,user_profile)
        self.window.show()
        self.close()
    def loadRecommendedJobs(self):
        user_id = self.current_user.get_user_id()
        

        query = """
            SELECT jp.Job_name, CONCAT(u.UserName, ' ', u.UserSurname), jp.Description 
            FROM job_posting jp
            JOIN users u ON jp.Poster_id = u.idUser
            WHERE jp.Poster_id <> %s
        """
        
        try:
            self.db.cursor.execute(query, (user_id,))
            jobs = self.db.cursor.fetchall()
            self.tableWidget.setColumnWidth(0, 150)
            self.tableWidget.setColumnWidth(1, 150)
            self.tableWidget.setColumnWidth(2, 150)
                    


            self.tableWidget.setRowCount(len(jobs))
            self.tableWidget.setColumnCount(3)
            self.tableWidget.setHorizontalHeaderLabels(["Job Title", "Posted By", "Description"])

            for row_index, row_data in enumerate(jobs):
                for column_index, data in enumerate(row_data):

                    item = QtWidgets.QTableWidgetItem(str(data))
                    self.tableWidget.setItem(row_index, column_index, item)
                    
        except Exception as e:
            print(f"Hata: {e}")
    
    def applyForJob(self,user):
        selected_row = self.tableWidget.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "eror", "pleas select row")
            return
        
       
        job_name = self.tableWidget.item(selected_row,0 ).text()
        job_description = self.tableWidget.item(selected_row, 2).text()
        try:
            query1 = "SELECT Posting_ID  FROM job_posting WHERE Job_name = %s AND Description = %s"
            values =(job_name,job_description )
            self.db.cursor.execute(query1, values)
            row = self.db.cursor.fetchone()
            
            query ="INSERT INTO Job_app (idjob_app, member_id, app_situation) VALUES (%s,%s,%s)"
            value = (row[0],user.get_user_id(),"applied")
            self.db.cursor.execute(query, value)
            self.db.connection.commit()
            
            QMessageBox.information(self, "succes", f"{job_name} applied!")
            
        except Exception as err:
            if err.errno == 1062:
                QMessageBox.warning(self, "Already applied", f" {job_name} already applie")
            else:
             QMessageBox.critical(self, "Database error ", f"eror: {err}")
            self.db.connection.rollback()
               
    def showDetail(self):
        
        selected_row = self.tableWidget.currentRow()
        if selected_row == -1 :
            QMessageBox.information(self,"eror","please select row")
        job_name = self.tableWidget.item(selected_row,0 ).text()
        job_description = self.tableWidget.item(selected_row, 2).text()

        QMessageBox.information(self,job_name,job_description)
    def fillProfileSummary(self):
        
        full_name = f"{self.current_user.get_name()} {self.current_user.get_surname()}"
        self.label_fullName.setText(full_name)

        full_headline = f"{self.current_profile.get_skill1()},{self.current_profile.get_skill2()},{self.current_profile.get_skill2()}"

        self.label_headline.setText(full_headline)


        self.label_location.setText(self.current_profile.get_city())


        self.label_university.setText(self.current_profile.get_school())
    
   
    def openMyApplications(self):
        from MyApplications import MyApplications        

        self.app_window = MyApplications(self.current_user, self.db)

        self.app_window.show()
    def openManageJobs(self, user, user_profile):
        from ManageJobs import ManageJobs
        
        self.manage_window = ManageJobs(user, self.db) 
        self.manage_window.show()
    def searchJobs(self):
        search_text = self.lineEdit_jobSearch.text().strip()

        user_id = self.current_user.get_user_id()
        

        query = """
            SELECT jp.Job_name, u.UserName, jp.Description 
            FROM job_posting jp
            JOIN users u ON jp.Poster_id = u.idUser
            WHERE jp.Poster_id <> %s 
            AND (jp.Job_name LIKE %s OR jp.Description LIKE %s)
        """
        

        search_param = f"%{search_text}%"
        
        try:
            self.db.cursor.execute(query, (user_id, search_param, search_param))
            results = self.db.cursor.fetchall()

            if not results:
                QMessageBox.information(self, "", "Not Found")

                self.tableWidget.setRowCount(0)
                return


            self.tableWidget.setRowCount(len(results))
            for row_index, row_data in enumerate(results):
                for column_index, data in enumerate(row_data):
                    item = QtWidgets.QTableWidgetItem(str(data))
                    self.tableWidget.setItem(row_index, column_index, item)
                    
        except Exception as e:
            print(f"An error occurred while searching: {e}")
        
    def reset(self):
        self.lineEdit_jobSearch.clear()
        self.loadRecommendedJobs()
    def goHome(self,user):
        from HomePage import HomePage 
  
        self.home_window = HomePage(user)
        self.home_window.show()
       
        self.close()
