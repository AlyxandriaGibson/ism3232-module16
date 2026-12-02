import database


def make_db(tmp_path):
    """Create a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return db_file


def test_create_tables_twice_adds_no_duplicate_rows(tmp_path):
    db_file = make_db(tmp_path)
    first_count = len(database.all_orders(db_file))
    database.create_tables(db_file)
    assert len(database.all_orders(db_file)) == first_count


def test_find_order_needs_the_exact_id(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "b400") is None
    assert database.find_order(db_file, "B400 ") is None


def test_sql_in_an_order_id_is_just_text(tmp_path):
    db_file = make_db(tmp_path)
    assert database.find_order(db_file, "B400' OR '1'='1") is None


def test_change_requests_get_numbers_and_wait(tmp_path):
    db_file = make_db(tmp_path)
    number = database.add_change_request(db_file, "B401", "cancelled")
    assert number == 1
    waiting = database.waiting_requests(db_file)
    assert len(waiting) == 1
    assert waiting[0]["order_id"] == "B401"
    assert waiting[0]["new_value"] == "cancelled"
    assert waiting[0]["status"] == "waiting"


def test_approve_changes_status_once(tmp_path):
    db_file = make_db(tmp_path)
    database.add_change_request(db_file, "B401", "cancelled")
    assert database.approve_request(db_file, 1) == "Request 1 approved."
    assert database.find_order(db_file, "B401")["status"] == "cancelled"
    assert database.approve_request(db_file, 1) == "Request 1 is already approved."
    assert database.waiting_requests(db_file) == []


def test_reject_changes_nothing_and_cannot_be_approved_later(tmp_path):
    db_file = make_db(tmp_path)
    before = database.find_order(db_file, "B401")["status"]
    database.add_change_request(db_file, "B401", "cancelled")
    assert database.reject_request(db_file, 1) == "Request 1 rejected."
    assert database.find_order(db_file, "B401")["status"] == before
    assert database.approve_request(db_file, 1) == "Request 1 is already rejected."
    assert database.waiting_requests(db_file) == []


def test_status_report_counts_orders(tmp_path):
    db_file = make_db(tmp_path)
    report = database.status_report(db_file)
    assert report == [
        {"status": "cancelled", "orders": 1},
        {"status": "ordered", "orders": 2},
        {"status": "picked up", "orders": 1},
        {"status": "ready for pickup", "orders": 2},
    ]


def test_restock(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Business Application Development", 15)
    assert (
        database.find_textbook(db_file, "Business Application Development")["stock"]
        == 15
    )


def test_restock_leaves_other_rows_alone(tmp_path):
    db_file = make_db(tmp_path)
    database.restock(db_file, "Business Application Development", 15)
    assert database.find_textbook(db_file, "Computers in Business")["stock"] == 3
