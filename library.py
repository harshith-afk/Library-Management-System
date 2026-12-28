"""Library Management System: Python menu + MySQL database."""
from getpass import getpass

import mysql.connector


def show(cursor, query, values=()):
    """Run a SELECT query and print the rows as a table."""
    cursor.execute(query, values)
    rows = cursor.fetchall()
    if not rows:
        print("No records found.")
        return

    headings = [name.replace("_", " ").title() for name in cursor.column_names]
    table = [headings] + [[str(value) for value in row] for row in rows]

    # Each column is as wide as its longest value
    widths = [max(len(value) for value in column) for column in zip(*table)]
    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    print(border)
    for number, row in enumerate(table):
        cells = [value.ljust(width) for value, width in zip(row, widths)]
        print("| " + " | ".join(cells) + " |")
        if number == 0:
            print(border)
    print(border)


def add_book(cursor):
    title = input("Title: ").strip()
    author = input("Author: ").strip()
    copies = int(input("Number of copies: "))
    cursor.execute(
        "INSERT INTO books (title, author, copies) VALUES (%s, %s, %s)",
        (title, author, copies),
    )
    print("Book added with ID", cursor.lastrowid)


def add_student(cursor):
    name = input("Name: ").strip()
    department = input("Department: ").strip()
    cursor.execute(
        "INSERT INTO students (name, department) VALUES (%s, %s)",
        (name, department),
    )
    print("Student added with ID", cursor.lastrowid)


def view_books(cursor):
    show(cursor, "SELECT book_id, title, author, copies FROM books")


def search_book(cursor):
    word = input("Title or author to search: ").strip()
    pattern = f"%{word}%"
    show(
        cursor,
        "SELECT book_id, title, author, copies FROM books "
        "WHERE title LIKE %s OR author LIKE %s",
        (pattern, pattern),
    )


def issue_book(cursor):
    book_id = int(input("Book ID: "))
    student_id = int(input("Student ID: "))

    # Reduce the count only if a copy is available
    cursor.execute(
        "UPDATE books SET copies = copies - 1 WHERE book_id = %s AND copies > 0",
        (book_id,),
    )
    if cursor.rowcount == 0:
        print("Book not found or no copies left.")
        return

    cursor.execute(
        "INSERT INTO issues (book_id, student_id, issue_date) "
        "VALUES (%s, %s, CURDATE())",
        (book_id, student_id),
    )
    print("Book issued. Issue ID:", cursor.lastrowid)


def return_book(cursor):
    issue_id = int(input("Issue ID: "))
    cursor.execute(
        "SELECT book_id FROM issues WHERE issue_id = %s AND return_date IS NULL",
        (issue_id,),
    )
    row = cursor.fetchone()
    if row is None:
        print("No pending issue with that ID.")
        return

    cursor.execute(
        "UPDATE issues SET return_date = CURDATE() WHERE issue_id = %s", (issue_id,)
    )
    cursor.execute("UPDATE books SET copies = copies + 1 WHERE book_id = %s", (row[0],))
    print("Book returned.")


def view_issued(cursor):
    show(
        cursor,
        "SELECT i.issue_id, b.title, s.name, i.issue_date "
        "FROM issues i "
        "JOIN books b ON i.book_id = b.book_id "
        "JOIN students s ON i.student_id = s.student_id "
        "WHERE i.return_date IS NULL",
    )


MENU = """
===== LIBRARY MANAGEMENT SYSTEM =====
1. Add book
2. Add student
3. View books
4. Search book
5. Issue book
6. Return book
7. View issued books
0. Exit
====================================="""

ACTIONS = {
    "1": add_book,
    "2": add_student,
    "3": view_books,
    "4": search_book,
    "5": issue_book,
    "6": return_book,
    "7": view_issued,
}


def main():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=getpass("MySQL password: "),
        database="library_db",
    )
    cursor = connection.cursor()

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "0":
            break
        if choice not in ACTIONS:
            print("Invalid choice.")
            continue
        print()
        try:
            ACTIONS[choice](cursor)
            connection.commit()      # save all changes together
        except ValueError:
            connection.rollback()
            print("Please enter a number.")
        except mysql.connector.Error as error:
            connection.rollback()    # undo half-finished changes
            print("Database error:", error.msg)
        input("\nPress Enter to continue...")

    cursor.close()
    connection.close()


if __name__ == "__main__":
    main()
