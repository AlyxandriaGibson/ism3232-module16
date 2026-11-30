import database
from tools import BookstoreTools


def make_tools(tmp_path):
    """Build tools over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return BookstoreTools(db_file)


def customer(text):
    """Build a history that holds one customer message."""
    return [{"role": "user", "content": text}]


def test_lookup_finds_id_inside_sentence(tmp_path):
    tools = make_tools(tmp_path)
    msg = "Can you check on order B401?"
    reply = tools.run("look_up_order", {"order_id": msg}, customer(msg))
    assert "Order B401 is ordered" in reply


def test_change_request_waits_for_staff(tmp_path):
    tools = make_tools(tmp_path)
    msg = "Please cancel order B401"
    reply = tools.run(
        "request_order_change",
        {"order_id": "B401", "new_value": "cancel"},
        customer(msg),
    )
    assert "Request 1 was sent to staff." in reply
    assert database.find_order(tools.db_file, "B401")["status"] == "ordered"
    assert len(database.waiting_requests(tools.db_file)) == 1


def test_unknown_tool_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("delete_order", {"order_id": "B401"}, customer("Delete B401"))
    assert "There is no tool named delete_order." in reply


def test_missing_value_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {"order_id": ""}, customer("Where is my order?"))
    assert "order ID is missing" in reply


def test_made_up_order_id_is_refused(tmp_path):
    tools = make_tools(tmp_path)
    reply = tools.run("look_up_order", {"order_id": "B401"}, customer("Where is B400?"))
    assert "has not given that order ID" in reply
