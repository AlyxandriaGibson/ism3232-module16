CREATE TABLE IF NOT EXISTS orders (
    order_id    TEXT PRIMARY KEY,
    student     TEXT NOT NULL,
    title       TEXT NOT NULL,
    status      TEXT NOT NULL,
    pickup_desk TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS textbooks (
    title  TEXT PRIMARY KEY,
    course TEXT NOT NULL,
    price  REAL NOT NULL,
    stock  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS change_requests (
    number    INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id  TEXT NOT NULL,
    new_value TEXT NOT NULL,
    status    TEXT NOT NULL DEFAULT 'waiting'
);

INSERT OR IGNORE INTO orders (order_id, student, title, status, pickup_desk) VALUES
    ('B400', 'Mia Park', 'Intro to Accounting', 'ready for pickup', 'North desk'),
    ('B401', 'Leo Grant', 'Business Statistics', 'ordered', 'South desk'),
    ('B402', 'Melanie Lopez', 'Microeconomics', 'ready for pickup', 'South desk'),
    ('B403', 'Natalia Hernandez', 'Computers in Business', 'picked up', 'North desk'),
    ('B404', 'Chris Martinez', 'Business Application Development', 'cancelled', 'North desk'),
    ('B405', 'Leah Brooks', 'Intro to Humanities', 'ordered', 'South desk');

INSERT OR IGNORE INTO textbooks (title, course, price, stock) VALUES
    ('Intro to Accounting', 'ACG2021', 120.00, 4),
    ('Business Statistics', 'QMB3200', 95.00, 0),
    ('Microeconomics', 'ECO2023', 145.00, 7),
    ('Computers in Business', 'CGS2100', 115.00, 3),
    ('Business Application Development', 'ISM3232', 850.00, 1),
    ('Intro to Humanities', 'HUM1020', 60.00, 5);