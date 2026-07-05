from PyQt6 import QtWidgets, uic
from PyQt6.QtWidgets import QMessageBox
import mysql.connector

class ManageJobs(QtWidgets.QMainWindow):
    def __init__(self, user, db_manager):
        super().__init__()
        uic.loadUi("ManageJobs.ui", self) 
        
        self.current_user = user
        self.db = db_manager

        self.setupTables()
        self.loadMyPostings()

        self.btn_edit.clicked.connect(self.editJob)
        self.btn_showParticipants.clicked.connect(self.showParticipants)
        self.btn_applyStatus.clicked.connect(self.processApplication) 

    def setupTables(self):
        self.table_myJobs.setColumnCount(3)
        self.table_myJobs.setHorizontalHeaderLabels(["Job Title", "Description", "ID (Hidden)"])
        self.table_myJobs.setColumnHidden(2, True) 
        
        self.table_participants.setColumnCount(4)
        self.table_participants.setHorizontalHeaderLabels(["Full Name", "Department", "City", "User ID (Hidden)"])
        self.table_participants.setColumnHidden(3, True) 

    def loadMyPostings(self):
        user_id = self.current_user.get_user_id()
        query = "SELECT Job_name, Description, Posting_ID FROM job_posting WHERE Poster_id = %s"
        
        try:
            self.db.cursor.execute(query, (user_id,))
            my_jobs = self.db.cursor.fetchall()
            
            self.table_myJobs.setRowCount(len(my_jobs))
            for row_idx, row_data in enumerate(my_jobs):
                for col_idx, data in enumerate(row_data):
                    item = QtWidgets.QTableWidgetItem(str(data))
                    self.table_myJobs.setItem(row_idx, col_idx, item)
            self.table_myJobs.resizeColumnsToContents()
        except Exception as e:
            print(f"An error occurred while loading the job postings: {e}")

    def editJob(self):
        selected_row = self.table_myJobs.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "eror", "Please Select job")
            return

        new_name = self.table_myJobs.item(selected_row, 0).text()
        new_desc = self.table_myJobs.item(selected_row, 1).text()
        job_id = self.table_myJobs.item(selected_row, 2).text()
        if new_name.strip() ==""  or new_desc.strip() == "" :
            QMessageBox.warning(self,"eror","please fill the all blanks")
            return

        query = "UPDATE job_posting SET Job_name = %s, Description = %s WHERE Posting_ID = %s"
        try:
            self.db.cursor.execute(query, (new_name, new_desc, job_id))
            self.db.connection.commit()
            QMessageBox.information(self, "Success", "Job posting updated successfully!")
        except Exception as e:
            print(f"Update Error: {e}")

    def showParticipants(self):
        selected_row = self.table_myJobs.currentRow()
        if selected_row == -1:
            QMessageBox.warning(self, "Error", "Select a job!")
            return
        
        job_id = self.table_myJobs.item(selected_row, 2).text()


        query = """
            SELECT CONCAT(u.UserName, ' ', u.UserSurname), up.department, up.city, u.idUser
            FROM Job_app ja
            JOIN users u ON ja.member_id = u.idUser
            JOIN user_profile up ON u.idUser = up.iduser_profile
            WHERE ja.idjob_app = %s
        """
        try:
            self.db.cursor.execute(query, (job_id,))
            participants = self.db.cursor.fetchall()

            self.table_participants.setRowCount(len(participants))
            for row_idx, row_data in enumerate(participants):
                for col_idx, data in enumerate(row_data):
                    item = QtWidgets.QTableWidgetItem(str(data))
                    self.table_participants.setItem(row_idx, col_idx, item)
        except Exception as e:
            print(f"An error occurred while loading the participants: {e}")

    def processApplication(self):
        job_row = self.table_myJobs.currentRow()
        part_row = self.table_participants.currentRow()

        if job_row == -1 or part_row == -1:
            QMessageBox.warning(self, "Error", "Please make your selections!")
            return

        job_id = self.table_myJobs.item(job_row, 2).text()
        applicant_id = self.table_participants.item(part_row, 3).text()
        applicant_name = self.table_participants.item(part_row, 0).text()

        if self.radio_show_info.isChecked():
            self.showApplicantDetails(applicant_id, applicant_name)
            return 

        status = "Accepted" if self.radio_apply.isChecked() else "Refused"
        if not (self.radio_apply.isChecked() or self.radio_refuse.isChecked()):
            QMessageBox.warning(self, "Error", "Please select an action!")
            return

        query = "UPDATE Job_app SET app_situation = %s WHERE idjob_app = %s AND member_id = %s"
        try:
            self.db.cursor.execute(query, (status, job_id, applicant_id))
            self.db.connection.commit()
            QMessageBox.information(self, "Success", f"{applicant_name} Status: {status}")
        except Exception as e:
            print(f"Error: {e}")

    def showApplicantDetails(self, user_id, user_name):

        query = """
            SELECT up.city, up.school, up.department, up.skill1, up.skill2, up.skill3 
            FROM user_profile up 
            WHERE up.iduser_profile = %s
        """
        try:
            self.db.cursor.execute(query, (user_id,))
            p = self.db.cursor.fetchone()

            if p:
                detail_text = f"""
                <font color='white'>
                <b>Aday:</b> {user_name}<br><br>
                <b>Eğitim:</b> {p[1]} - {p[2]}<br>
                <b>Konum:</b> {p[0]}<br>
                <b>Yetenekler:</b> {p[3]}, {p[4]}, {p[5]}
                </font>
                """
                QMessageBox.about(self, "Candidate Detail", detail_text)
            else:
                QMessageBox.warning(self, "Error", "No profile found.")
        except Exception as e:
            print(f"An error occurred while loading the profile: {e}")
