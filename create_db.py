import MySQLdb

try:
    db = MySQLdb.connect(host="localhost", user="root", passwd="7499")
    cursor = db.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS bookstore_db")
    print("Database 'bookstore_db' created successfully.")
except Exception as e:
    print(f"Error creating database: {e}")
