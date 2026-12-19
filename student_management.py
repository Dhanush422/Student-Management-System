import os
from flask import Flask, request, redirect, render_template_string, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = "student_management_secret"

# CHANGE THIS TO YOUR MYSQL PASSWORD
MYSQL_PASSWORD = os.environ.get("MYSQL_PASSWORD")
app.secret_key = os.environ.get("FLASK_SECRET_KEY")


# DATABASE CONNECTION
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=MYSQL_PASSWORD,
        database="student_db"
    )


# CREATE DATABASE AND TABLE
def setup_database():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password=MYSQL_PASSWORD
    )
    cursor = conn.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS student_db")
    cursor.execute("USE student_db")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100) NOT NULL UNIQUE,
            course VARCHAR(100) NOT NULL,
            phone VARCHAR(15) NOT NULL
        )
    """)

    conn.commit()
    cursor.close()
    conn.close()


# COMPLETE HTML AND CSS
HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Student Management System</title>
    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #eef2f7;
            margin: 0;
            padding: 25px;
            color: #1e293b;
        }

        .container {
            max-width: 1100px;
            margin: auto;
        }

        h1 {
            text-align: center;
            color: #1d4ed8;
        }

        .card {
            background: white;
            padding: 25px;
            margin: 20px 0;
            border-radius: 10px;
            box-shadow: 0 3px 12px #00000012;
        }

        input {
            padding: 12px;
            margin: 5px;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        button {
            background: #2563eb;
            color: white;
            border: none;
            padding: 11px 17px;
            border-radius: 5px;
            cursor: pointer;
            margin: 3px;
        }

        button:hover {
            background: #1d4ed8;
        }

        .delete {
            background: #dc2626;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        th, td {
            padding: 12px;
            border-bottom: 1px solid #ddd;
            text-align: left;
        }

        th {
            background: #dbeafe;
        }

        .message {
            padding: 12px;
            background: #dcfce7;
            margin: 10px 0;
            border-radius: 5px;
        }

        .search {
            width: 60%;
        }

        .table-wrap {
            overflow-x: auto;
        }

        @media(max-width: 600px) {
            input, .search {
                width: 100%;
            }
        }
    </style>
</head>

<body>
<div class="container">

    <h1>Student Management System</h1>
    <p style="text-align:center">
        Manage Student Information Easily
    </p>

    {% with messages = get_flashed_messages() %}
        {% for message in messages %}
            <div class="message">{{ message }}</div>
        {% endfor %}
    {% endwith %}

    <div class="card">
        <h2>Add New Student</h2>

        <form action="/add" method="POST">
            <input name="name" placeholder="Student Name" required>
            <input type="email" name="email"
                   placeholder="Email" required>
            <input name="course" placeholder="Course" required>
            <input name="phone" placeholder="Phone Number" required>
            <button type="submit">Add Student</button>
        </form>
    </div>

    <div class="card">
        <h2>Student Records</h2>

        <form action="/" method="GET">
            <input class="search" name="search"
                   placeholder="Search student by name or email"
                   value="{{ search }}">
            <button type="submit">Search</button>
            <a href="/">Clear</a>
        </form>

        <div class="table-wrap">
        <table>
            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Email</th>
                <th>Course</th>
                <th>Phone</th>
                <th>Actions</th>
            </tr>

            {% for s in students %}
            <tr>
                <td>{{ s.id }}</td>
                <td>{{ s.name }}</td>
                <td>{{ s.email }}</td>
                <td>{{ s.course }}</td>
                <td>{{ s.phone }}</td>
                <td>
                    <details>
                        <summary>Edit</summary>
                        <form action="/update/{{ s.id }}"
                              method="POST">
                            <input name="name" value="{{ s.name }}" required>
                            <input type="email" name="email"
                                   value="{{ s.email }}" required>
                            <input name="course"
                                   value="{{ s.course }}" required>
                            <input name="phone"
                                   value="{{ s.phone }}" required>
                            <button type="submit">Update</button>
                        </form>
                    </details>

                    <form action="/delete/{{ s.id }}" method="POST"
                          onsubmit="return confirm('Delete this record?')">
                        <button class="delete" type="submit">
                            Delete
                        </button>
                    </form>
                </td>
            </tr>
            {% else %}
            <tr>
                <td colspan="6">No student records found.</td>
            </tr>
            {% endfor %}
        </table>
        </div>
    </div>
</div>
</body>
</html>
"""


# DISPLAY AND SEARCH STUDENTS
@app.route("/")
def home():
    search = request.args.get("search", "").strip()

    conn = connect_db()
    cursor = conn.cursor(dictionary=True)

    if search:
        cursor.execute("""
            SELECT * FROM students
            WHERE name LIKE %s OR email LIKE %s
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%"))
    else:
        cursor.execute("SELECT * FROM students ORDER BY id DESC")

    students = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template_string(
        HTML, students=students, search=search
    )


# ADD STUDENT
@app.route("/add", methods=["POST"])
def add():
    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()
    phone = request.form["phone"].strip()

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT INTO students(name,email,course,phone)
            VALUES(%s,%s,%s,%s)
        """, (name, email, course, phone))

        conn.commit()
        flash("Student added successfully!")

    except mysql.connector.IntegrityError:
        conn.rollback()
        flash("This email already exists.")

    finally:
        cursor.close()
        conn.close()

    return redirect("/")


# UPDATE STUDENT
@app.route("/update/<int:id>", methods=["POST"])
def update(id):
    name = request.form["name"].strip()
    email = request.form["email"].strip()
    course = request.form["course"].strip()
    phone = request.form["phone"].strip()

    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            UPDATE students
            SET name=%s, email=%s, course=%s, phone=%s
            WHERE id=%s
        """, (name, email, course, phone, id))

        conn.commit()
        flash("Student updated successfully!")

    except mysql.connector.IntegrityError:
        conn.rollback()
        flash("This email already exists.")

    finally:
        cursor.close()
        conn.close()

    return redirect("/")


# DELETE STUDENT
@app.route("/delete/<int:id>", methods=["POST"])
def delete(id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Student deleted successfully!")
    return redirect("/")


# RUN APPLICATION
if __name__ == "__main__":
    setup_database()
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        debug=False
    )
