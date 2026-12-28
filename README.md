# Library Management System

A menu-driven program in Python with a MySQL database.

## Features
- Add books and students
- List and search books
- Issue and return books
- List books that are not yet returned

## Requirements
- Python 3.10 or later
- MySQL Server 8.0.16 or later

## How to run
1. Install the connector: `pip install mysql-connector-python`
2. Create the database. Open the MySQL Command Line Client and run:
   `source C:/path/to/schema.sql`
3. Start the program: `python library.py`
4. Enter your MySQL root password.

## Database design
| Table | Stores |
| --- | --- |
| books | title, author, copies on the shelf |
| students | name, department |
| issues | which student has which book, with issue and return dates |

`issues.book_id` and `issues.student_id` are foreign keys.
