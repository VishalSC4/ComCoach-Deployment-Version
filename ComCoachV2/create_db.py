import psycopg2

conn = psycopg2.connect(
    host="comcoach-db.cv6qeeceg4sx.ap-south-1.rds.amazonaws.com",
    database="postgres",
    user="postgres",
    password="Comcoach123",
    port=5432
)

conn.autocommit = True
cursor = conn.cursor()

cursor.execute("CREATE DATABASE comcoach;")

print("Database created successfully!")

cursor.close()
conn.close()
