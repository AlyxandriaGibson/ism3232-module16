# database.py
# Author: Alyxandria Gibson

import sqlite3


def query_all(db_file, sql, values=()):
    """Run a SELECT and return every row as a dictionary."""
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    rows = conn.execute(sql, values).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(db_file, sql, values=()):
    """Run a SELECT and return the first row as a dictionary, or None."""
    rows = query_all(db_file, sql, values)
    if rows == []:
        return None
    return rows[0]


def change(db_file, sql, values=()):
    """Run an INSERT or UPDATE, save it, and return the ID of the last row inserted."""
    conn = sqlite3.connect(db_file)
    cursor = conn.execute(sql, values)
    conn.commit()
    row_id = cursor.lastrowid
    conn.close()
    return row_id


def create_tables(db_file):
    """Create the tables and the sample rows, unless they are already there."""
    with open("schema.sql") as f:
        script = f.read()
    conn = sqlite3.connect(db_file)
    conn.executescript(script)
    conn.commit()
    conn.close()


def reset_database(db_file):
    """Delete all three tables, then build them again from schema.sql."""
    conn = sqlite3.connect(db_file)
    conn.execute("DROP TABLE IF EXISTS change_requests")
    conn.execute("DROP TABLE IF EXISTS textbooks")
    conn.execute("DROP TABLE IF EXISTS orders")
    conn.commit()
    conn.close()
    create_tables(db_file)


def find_order(db_file, order_id):
    """Return one order, or None if there is no order with exactly this ID."""
    return query_one(db_file, "SELECT * FROM orders WHERE order_id = ?", (order_id,))


def find_textbook(db_file, title):
    """Return one textbook, or None if there is no textbook with this title."""
    return query_one(db_file, "SELECT * FROM textbooks WHERE title = ?", (title,))


def textbook_names(db_file):
    """Return a list of all textbook titles."""
    rows = query_all(db_file, "SELECT title FROM textbooks")
    return [row["title"] for row in rows]


def add_change_request(db_file, order_id, new_value):
    """Add a waiting change request and return its request number."""
    return change(
        db_file,
        "INSERT INTO change_requests (order_id, new_value) VALUES (?, ?)",
        (order_id, new_value),
    )


def find_request(db_file, number):
    """Return one change request by number, or None if it does not exist."""
    return query_one(
        db_file,
        "SELECT * FROM change_requests WHERE number = ?",
        (number,),
    )


def waiting_requests(db_file):
    """Return every change request still waiting for staff."""
    return query_all(
        db_file,
        "SELECT * FROM change_requests WHERE status = 'waiting'",
    )


def approve_request(db_file, number):
    """Approve a waiting request and apply its change to orders."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE orders SET status = ? WHERE order_id = ?",
        (request["new_value"], request["order_id"]),
    )
    change(
        db_file,
        "UPDATE change_requests SET status = 'approved' WHERE number = ?",
        (number,),
    )
    return f"Request {number} approved."


def reject_request(db_file, number):
    """Reject a waiting request without changing the order."""
    request = find_request(db_file, number)
    if request is None:
        return f"There is no request {number}."
    if request["status"] != "waiting":
        return f"Request {number} is already {request['status']}."
    change(
        db_file,
        "UPDATE change_requests SET status = 'rejected' WHERE number = ?",
        (number,),
    )
    return f"Request {number} rejected."


def all_orders(db_file):
    """Return every row in orders."""
    return query_all(db_file, "SELECT * FROM orders")


def status_report(db_file):
    """Return how many orders have each status."""
    sql = (
        "SELECT status, COUNT(*) AS orders FROM orders GROUP BY status ORDER BY status"
    )
    return query_all(db_file, sql)


def restock(db_file, title, stock):
    """Set how many copies of one textbook are in stock."""
    change(db_file, "UPDATE textbooks SET stock = ? WHERE title = ?", (stock, title))
