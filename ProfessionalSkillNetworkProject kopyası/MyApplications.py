from PyQt6 import QtWidgets, uic
from DatabaseManager import DatabaseManager
from PyQt6.QtWidgets import QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
from User import User

class MyApplications(QtWidgets.QMainWindow):
    def __init__(self, user, db_manager):
        super().__init__()
        uic.loadUi("MyApplications.ui", self)
        self.current_user = user
        self.db = db_manager
        

        self.loadMyApps()

    def loadMyApps(self):
        user_id = self.current_user.get_user_id()
        

        query = """
            SELECT jp.Job_name, u.UserName, jp.Description, ja.app_situation
            FROM Job_app ja
            JOIN job_posting jp ON ja.idjob_app = jp.Posting_ID
            JOIN users u ON jp.Poster_id = u.idUser
            WHERE ja.member_id = %s
        """
        
        try:
            self.db.cursor.execute(query, (user_id,))
            my_apps = self.db.cursor.fetchall()

            self.tableWidget.setRowCount(len(my_apps))
            self.tableWidget.setColumnCount(4)
            self.tableWidget.setHorizontalHeaderLabels(["Job Title", "Company", "Description", "Status"])

            for row_index, row_data in enumerate(my_apps):
                for column_index, data in enumerate(row_data):
                    item = QtWidgets.QTableWidgetItem(str(data))
                    self.tableWidget.setItem(row_index, column_index, item)
            

            self.tableWidget.resizeColumnsToContents()
            
        except Exception as e:
            print(f"An error occurred while loading the applications: {e}")