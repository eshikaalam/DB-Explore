import sqlite3

conn = sqlite3.connect(r"C:\PythonBootCamp\PracticeProjects\hierarchy.db")
cursor = conn.cursor()

# Delete a row
cursor.execute("DELETE FROM usf_connection_groups WHERE id = 15")
cursor.execute("DELETE FROM usf_connection_groups WHERE id = 16")
cursor.execute("DELETE FROM usf_connection_groups WHERE id = 17")
cursor.execute("DELETE FROM usf_connection_groups WHERE id = 18")
conn.commit()
conn.close()