import os
import sqlite3
from datetime import datetime, timedelta
import random

db_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(db_dir, "database.db")
sql_path = os.path.join(db_dir, "database.sql")

# Create a connection to the database
connection = sqlite3.connect(db_path)
cursor = connection.cursor()

# Run schema
with open(sql_path, "r") as f:
    cursor.executescript(f.read())

# Clear existing data just in case
cursor.executescript('''
    DELETE FROM enrollments;
    DELETE FROM students;
    DELETE FROM courses;
    DELETE FROM query_logs;
''')

# Seed student data (10 students)
students = [
    ("Alice Smith", "A"),
    ("Bob Johnson", "B"),
    ("Charlie Brown", "A"),
    ("Diana Prince", "A"),
    ("Evan Wright", "C"),
    ("Fiona Gallagher", "B"),
    ("George Costanza", "C"),
    ("Hannah Abbott", "A"),
    ("Ian Malcolm", "B"),
    ("Julia Child", "A")
]
for name, grade in students:
    cursor.execute(
        "INSERT INTO students (name, grade) VALUES (?, ?)",
        (name, grade),
    )

# Seed course data (5 courses)
courses = [
    ("Introduction to Python", "Programming"),
    ("Advanced Data Structures", "Computer Science"),
    ("Web Development with FastAPI", "Web Development"),
    ("Machine Learning Basics", "AI"),
    ("Database Management", "Database")
]
for name, category in courses:
    cursor.execute(
        "INSERT INTO courses (name, category) VALUES (?, ?)",
        (name, category),
    )

# Get inserted IDs
cursor.execute("SELECT id FROM students")
student_ids = [row[0] for row in cursor.fetchall()]

cursor.execute("SELECT id FROM courses")
course_ids = [row[0] for row in cursor.fetchall()]

# Seed enrollment data (20 enrollments)
base_date = datetime(2024, 1, 1)
for i in range(20):
    student_id = random.choice(student_ids)
    course_id = random.choice(course_ids)
    # Random enrolled_at date in 2024
    enrolled_at = base_date + timedelta(days=random.randint(0, 300))
    
    cursor.execute(
        "INSERT INTO enrollments (student_id, course_id, enrolled_at) VALUES (?, ?, ?)",
        (student_id, course_id, enrolled_at.strftime("%Y-%m-%d %H:%M:%S")),
    )

# Commit the changes
connection.commit()

# Close the connection
connection.close()

print("Successfully seeded 10 students, 5 courses, and 20 enrollments.")