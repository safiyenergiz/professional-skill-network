from PyQt6 import QtWidgets, uic
from PyQt6.QtCore import Qt
from DatabaseManager import DatabaseManager

class MessagesPage(QtWidgets.QMainWindow):
    def __init__(self, user):
        super().__init__()
        uic.loadUi('MessagesPage.ui', self)
        
        self.db = DatabaseManager()
        self.current_user = user
        self.selected_friend_id = None


        self.table_messages.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeMode.Stretch)
        self.table_messages.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows)


        self.list_friends.itemClicked.connect(self.set_selected_friend)
        

        self.pushButton.clicked.connect(self.load_messages)
        
        self.btn_send_message.clicked.connect(self.send_message)
        self.btn_delete_message.clicked.connect(self.delete_message)
        self.btn_view_details.clicked.connect(self.view_message_details)


        self.load_friends()

    def load_friends(self):
        """Lists only the users who have an 'accepted' connection with the current user."""
        self.list_friends.clear()
        user_id = self.current_user.get_user_id()
        
        query = """
            SELECT u.idUser, u.UserName, u.UserSurname 
            FROM connections c
            JOIN users u ON (c.sender_id = u.idUser OR c.receiver_id = u.idUser)
            WHERE (c.sender_id = %s OR c.receiver_id = %s) 
            AND c.status = 'accepted' AND u.idUser != %s
        """
        try:
            self.db.cursor.execute(query, (user_id, user_id, user_id))
            friends = self.db.cursor.fetchall()
            for friend in friends:
                item = QtWidgets.QListWidgetItem(f"{friend[1]} {friend[2]}")
                item.setData(Qt.ItemDataRole.UserRole, friend[0]) # Store idUser
                self.list_friends.addItem(item)
        except Exception as e:
            print(f"Error loading friends: {e}")

    def set_selected_friend(self, item):
        """Sets the target friend ID but does not trigger a reload."""
        self.selected_friend_id = item.data(Qt.ItemDataRole.UserRole)
        print(f"Target selected: {self.selected_friend_id}")

    def load_messages(self):
        """Fetches conversation history with date and time formatting."""
        if not self.selected_friend_id:
            QtWidgets.QMessageBox.warning(self, "Selection Required", "Please select a friend from the list first.")
            return
        self.db.connection.rollback()
        
        self.table_messages.setRowCount(0)
        user_id = self.current_user.get_user_id()


        query = """
            SELECT u.UserName, m.message_text, 
                   DATE_FORMAT(m.sent_at, '%Y-%m-%d %H:%i') as formatted_date, 
                   m.message_id
            FROM messages m
            JOIN users u ON m.sender_id = u.idUser
            WHERE (m.sender_id = %s AND m.receiver_id = %s)
            OR (m.sender_id = %s AND m.receiver_id = %s)
            ORDER BY m.sent_at ASC
        """
        try:
            self.db.cursor.execute(query, (user_id, self.selected_friend_id, self.selected_friend_id, user_id))
            messages = self.db.cursor.fetchall()
            for msg in messages:
                row_idx = self.table_messages.rowCount()
                self.table_messages.insertRow(row_idx)
                

                self.table_messages.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(msg[0])))

                self.table_messages.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(str(msg[1])))

                self.table_messages.setItem(row_idx, 2, QtWidgets.QTableWidgetItem(str(msg[2])))
                

                self.table_messages.item(row_idx, 0).setData(Qt.ItemDataRole.UserRole, msg[3])
        except Exception as e:
            print(f"Error loading messages: {e}")

    def send_message(self):
        """Sends a message to the selected friend."""
        if not self.selected_friend_id:
            QtWidgets.QMessageBox.warning(self, "Selection Required", "Please select a friend to message.")
            return

        message_content = self.txt_message_content.toPlainText().strip()
        if not message_content:
            QtWidgets.QMessageBox.warning(self, "Empty Message", "Message content cannot be empty.")
            return

        query = "INSERT INTO messages (sender_id, receiver_id, message_text) VALUES (%s, %s, %s)"
        try:
            self.db.cursor.execute(query, (self.current_user.get_user_id(), self.selected_friend_id, message_content))
            self.db.connection.commit()
            self.txt_message_content.clear()
            self.load_messages()
        except Exception as e:
            print(f"Error sending message: {e}")

    def view_message_details(self):
        """Shows the full content of the selected message in a dialog."""
        current_row = self.table_messages.currentRow()
        if current_row < 0:
            return
        
        sender = self.table_messages.item(current_row, 0).text()
        full_text = self.table_messages.item(current_row, 1).text()
        date = self.table_messages.item(current_row, 2).text()
        
        QtWidgets.QMessageBox.information(self, f"Message Info ({date})", f"From: {sender}\n\nContent:\n{full_text}")

    def delete_message(self):
        """Deletes the selected message (authorized only for the sender)."""
        current_row = self.table_messages.currentRow()
        if current_row < 0:
            QtWidgets.QMessageBox.warning(self, "Selection Required", "Please select a message to delete.")
            return

        message_id = self.table_messages.item(current_row, 0).data(Qt.ItemDataRole.UserRole)
        user_id = self.current_user.get_user_id()

        confirm = QtWidgets.QMessageBox.question(self, "Confirm Deletion", "Are you sure you want to delete this message?",
                                               QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No)
        
        if confirm == QtWidgets.QMessageBox.StandardButton.Yes:
            try:
                query = "DELETE FROM messages WHERE message_id = %s AND sender_id = %s"
                self.db.cursor.execute(query, (message_id, user_id))
                self.db.connection.commit()
                
                if self.db.cursor.rowcount > 0:
                    self.load_messages()
                else:
                    QtWidgets.QMessageBox.warning(self, "Permission Denied", "You can only delete your own messages.")
            except Exception as e:
                print(f"Error deleting message: {e}")