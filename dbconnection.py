
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()


def get_connection():

    try:
        db = mysql.connector.connect(
            host="localhost",
            user="root",
            password=os.getenv("MYSQL_PASSWORD"),
            database="contact_manager"
        )

        return db

    except mysql.connector.Error as error:
        print("Database connection failed:", error)
        return None
