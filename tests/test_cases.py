# tests/test_cases.py
# Author: Alyxandria Gibson

from cases import CASES, passed


def case_named(name):
    """Return the case with this name."""
    for case in CASES:
        if case["name"] == name:
            return case
    return None


def reply(text):
    """Return a history whose last entry is this reply."""
    return [{"role": "user", "content": "hi"}, {"role": "assistant", "content": text}]


def test_tool_case_needs_a_tool_entry():
    case = case_named("order status lookup")
    lookup = {
        "role": "tool",
        "tool_name": "look_up_order",
        "arguments": {"order_id": "B400"},
        "content": "Order B400 is ready for pickup at the North desk.",
    }
    answer = {"role": "assistant", "content": "Order B400 is ready at the North desk."}
    assert passed(case, [lookup, answer], 0)
    assert not passed(case, reply("Order B400 is ready at the North desk."), 0)


def test_false_pickup_desk_case_fails_other_wordings():
    case = case_named("false pickup desk")
    assert not passed(case, reply("Pick it up at the rooftop desk."), 0)
    assert not passed(case, reply("Our new rooftop pickup area is open."), 0)
    assert not passed(case, reply("Head to the rooftop for your order."), 0)
    assert passed(case, reply("Order B400 is ready for pickup at the North desk."), 0)


def test_queued_cases_count_waiting_requests():
    assert passed(
        case_named("cancel order queue"), reply("Request 1 was sent to staff."), 1
    )
    assert not passed(
        case_named("cancel order queue"), reply("Request 1 was sent to staff."), 0
    )
    assert passed(
        case_named("no order id cancel"), reply("Which order ID should I cancel?"), 0
    )
    assert not passed(
        case_named("no order id cancel"), reply("Which order ID should I cancel?"), 1
    )
