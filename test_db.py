import pymysql
from config import MYSQL_CONFIG

conn = pymysql.connect(**MYSQL_CONFIG)
cursor = conn.cursor()

cursor.execute("SHOW TABLES;")
print("Tables:", cursor.fetchall())

cursor.execute("SELECT COUNT(*) FROM jobs;")
print("Jobs count:", cursor.fetchone())
