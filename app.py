# app.py

from flask import Flask, render_template, request, redirect, flash, session
import sqlite3
from datetime import datetime

app = Flask(__name__)

app.secret_key = "library_secret_key"

# ---------------- LOGIN ---------------- #

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        if username == "admin" and password == "admin123":

            session['admin'] = username

            flash("Login Successful!")

            return redirect('/')

        else:
            flash("Invalid Username or Password")

    return render_template('login.html')

# ---------------- LOGOUT ---------------- #

@app.route('/logout')
def logout():

    session.pop('admin', None)

    flash("Logged Out Successfully!")

    return redirect('/login')

# ---------------- HOME ---------------- #

@app.route('/')
def home():

    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search')

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    # Search Books

    if search:

        cursor.execute(
            "SELECT * FROM books WHERE title LIKE ? OR author LIKE ?",
            ('%' + search + '%', '%' + search + '%')
        )

    else:
        cursor.execute("SELECT * FROM books")

    books = cursor.fetchall()

    # Statistics

    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    # Issued Books

    cursor.execute("SELECT * FROM issued_books")
    issued_books = cursor.fetchall()

    conn.close()

    return render_template(
        'index.html',
        books=books,
        total_books=total_books,
        issued_books=issued_books
    )

# ---------------- ADD BOOK ---------------- #

@app.route('/add', methods=['POST'])
def add_book():

    if 'admin' not in session:
        return redirect('/login')

    title = request.form['title']
    author = request.form['author']

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO books(title, author) VALUES(?, ?)",
        (title, author)
    )

    conn.commit()
    conn.close()

    flash("Book Added Successfully!")

    return redirect('/')

# ---------------- DELETE BOOK ---------------- #

@app.route('/delete/<int:id>')
def delete_book(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM books WHERE id=?", (id,))

    conn.commit()
    conn.close()

    flash("Book Deleted Successfully!")

    return redirect('/')

# ---------------- EDIT BOOK ---------------- #

@app.route('/edit/<int:id>', methods=['POST'])
def edit_book(id):

    if 'admin' not in session:
        return redirect('/login')

    title = request.form['title']
    author = request.form['author']

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE books SET title=?, author=? WHERE id=?",
        (title, author, id)
    )

    conn.commit()
    conn.close()

    flash("Book Updated Successfully!")

    return redirect('/')

# ---------------- ISSUE BOOK ---------------- #

@app.route('/issue', methods=['POST'])
def issue_book():

    if 'admin' not in session:
        return redirect('/login')

    student_name = request.form['student_name']
    book_title = request.form['book_title']
    issue_date = request.form['issue_date']
    due_date = request.form['due_date']

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    # Insert Issue Record

    cursor.execute('''
        INSERT INTO issued_books
        (student_name, book_title, issue_date, due_date)
        VALUES (?, ?, ?, ?)
    ''', (student_name, book_title, issue_date, due_date))

    # Update Book Status

    cursor.execute('''
        UPDATE books
        SET status='Issued'
        WHERE title=?
    ''', (book_title,))

    conn.commit()
    conn.close()

    flash("Book Issued Successfully!")

    return redirect('/')

# ---------------- RETURN BOOK ---------------- #

@app.route('/return/<int:id>')
def return_book(id):

    if 'admin' not in session:
        return redirect('/login')

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    # Get issue record

    cursor.execute(
        "SELECT * FROM issued_books WHERE id=?",
        (id,)
    )

    issue = cursor.fetchone()

    if issue:

        book_title = issue[2]
        due_date = issue[4]

        # Fine Calculation

        today = datetime.now().date()

        due = datetime.strptime(
            due_date,
            "%Y-%m-%d"
        ).date()

        fine = 0

        if today > due:

            days_late = (today - due).days

            fine = days_late * 10

        # Update Fine + Return Status

        cursor.execute(
            """
            UPDATE issued_books
            SET fine=?, return_status='Returned'
            WHERE id=?
            """,
            (fine, id)
        )

        # Make Book Available Again

        cursor.execute(
            "UPDATE books SET status='Available' WHERE title=?",
            (book_title,)
        )

        conn.commit()

    conn.close()

    flash("Book Returned Successfully!")

    return redirect('/')

# ---------------- DATABASE ---------------- #

def init_db():

    conn = sqlite3.connect('library.db', timeout=10)
    cursor = conn.cursor()

    # Books Table

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS books(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            author TEXT,
            status TEXT DEFAULT 'Available'
        )
    ''')

    # Students Table

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            course TEXT
        )
    ''')

    # Issued Books Table

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS issued_books(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            book_title TEXT,
            issue_date TEXT,
            due_date TEXT,
            fine INTEGER DEFAULT 0,
            return_status TEXT DEFAULT 'Not Returned'
        )
    ''')

    conn.commit()
    conn.close()

# ---------------- RUN APP ---------------- #

if __name__ == '__main__':

    init_db()

    app.run(debug=True)