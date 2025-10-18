import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Jashwanth@123",
        database="medicine_db"
    )
