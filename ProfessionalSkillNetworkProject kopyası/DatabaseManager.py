import mysql.connector

class DatabaseManager:
    def __init__(self):
        self.connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="s2n00a323",
            database="linkedin_project"
        )
        self.cursor = self.connection.cursor()


   