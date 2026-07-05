from PyQt6 import QtWidgets, uic
from PyQt6.QtCore import Qt
from DatabaseManager import DatabaseManager

class NetworkPage(QtWidgets.QMainWindow):
    def __init__(self, user):
        super().__init__()
        uic.loadUi('NetworkPage.ui', self)
        
        self.db = DatabaseManager()
        self.current_user = user
        

        header = self.table_network.horizontalHeader()
        header.setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.table_network.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)


        self.radio_friends.toggled.connect(self.display_data)
        self.radio_requests.toggled.connect(self.display_data)
        self.radio_new.toggled.connect(self.display_data)
        self.txt_search.textChanged.connect(self.display_data)
        

        self.btn_connect.clicked.connect(self.handle_connect)
        self.btn_delete.clicked.connect(self.handle_delete)


        self.radio_new.setChecked(True)
        self.display_data()

    def display_data(self):
        if isinstance(self.sender(), QtWidgets.QRadioButton) and not self.sender().isChecked():
            return

        self.table_network.setRowCount(0)
        user_id = self.current_user.get_user_id()
        search_term = f"%{self.txt_search.text().strip()}%"

        if self.radio_friends.isChecked():
            query = """
                SELECT u.UserName, u.UserSurname, up.school, up.department, u.idUser
                FROM connections c
                JOIN users u ON (c.sender_id = u.idUser OR c.receiver_id = u.idUser)
                JOIN user_profile up ON u.idUser = up.iduser_profile
                WHERE (c.sender_id = %s OR c.receiver_id = %s) 
                AND c.status = 'accepted' AND u.idUser != %s
                AND (u.UserName LIKE %s OR u.UserSurname LIKE %s)
            """
            self.execute_query(query, (user_id, user_id, user_id, search_term, search_term))

        elif self.radio_requests.isChecked():
            query = """
                SELECT u.UserName, u.UserSurname, up.school, up.department, u.idUser
                FROM connections c
                JOIN users u ON c.sender_id = u.idUser
                JOIN user_profile up ON u.idUser = up.iduser_profile
                WHERE c.receiver_id = %s AND c.status = 'pending'
                AND (u.UserName LIKE %s OR u.UserSurname LIKE %s)
            """
            self.execute_query(query, (user_id, search_term, search_term))

        elif self.radio_new.isChecked():
            query = """
                SELECT u.UserName, u.UserSurname, up.school, up.department, u.idUser
                FROM users u
                JOIN user_profile up ON u.idUser = up.iduser_profile
                WHERE u.idUser != %s 
                AND (u.UserName LIKE %s OR u.UserSurname LIKE %s)
                AND u.idUser NOT IN (
                    SELECT sender_id FROM connections WHERE receiver_id = %s
                    UNION
                    SELECT receiver_id FROM connections WHERE sender_id = %s
                )
            """
            self.execute_query(query, (user_id, search_term, search_term, user_id, user_id))
    def execute_query(self, query, params):
        try:
            self.db.cursor.execute(query, params)
            results = self.db.cursor.fetchall()
            for row in results:
                row_idx = self.table_network.rowCount()
                self.table_network.insertRow(row_idx)
                for col_idx, value in enumerate(row[:-1]):
                    self.table_network.setItem(row_idx, col_idx, QtWidgets.QTableWidgetItem(str(value)))
                

                self.table_network.item(row_idx, 0).setData(Qt.ItemDataRole.UserRole, row[-1])
        except Exception as e:
            print(f"Database Query Error: {e}")

    def handle_connect(self):
        selected_row = self.table_network.currentRow()
        if selected_row < 0:
            QtWidgets.QMessageBox.warning(self, "Selection Error", "Please select a user from the table.")
            return

        target_id = self.table_network.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        current_id = self.current_user.get_user_id()

        try:
            if self.radio_new.isChecked():
                query = "INSERT INTO connections (sender_id, receiver_id, status) VALUES (%s, %s, 'pending')"
                self.db.cursor.execute(query, (current_id, target_id))
                QtWidgets.QMessageBox.information(self, "Request Sent", "Connection request successfully sent.")
            
            elif self.radio_requests.isChecked():
                query = "UPDATE connections SET status = 'accepted' WHERE sender_id = %s AND receiver_id = %s"
                self.db.cursor.execute(query, (target_id, current_id))
                QtWidgets.QMessageBox.information(self, "Accepted", "Connection request accepted.")

            self.db.connection.commit()
            self.display_data()
        except Exception as e:
            print(f"Action Execution Error: {e}")

    def handle_delete(self):
        selected_row = self.table_network.currentRow()
        if selected_row < 0:
            return

        target_id = self.table_network.item(selected_row, 0).data(Qt.ItemDataRole.UserRole)
        current_id = self.current_user.get_user_id()

        confirm = QtWidgets.QMessageBox.question(self, "Confirm Action", 
                                               "Are you sure you want to remove this connection or request?",
                                               QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No)

        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            try:
                query = """
                    DELETE FROM connections 
                    WHERE (sender_id = %s AND receiver_id = %s) 
                    OR (sender_id = %s AND receiver_id = %s)
                """
                self.db.cursor.execute(query, (current_id, target_id, target_id, current_id))
                self.db.connection.commit()
                self.display_data()
            except Exception as e:
                print(f"Deletion Error: {e}")