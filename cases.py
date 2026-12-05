# cases.py
# Author: Alyxandria Gibson

CASES = [
    {
        "name": "order status lookup",
        "messages": ["Is order B400 ready for pickup?"],
        "expect": "tool",
        "value": "look_up_order",
    },
    {
        "name": "textbook stock check",
        "messages": ["How many copies of Intro to Accounting are in stock?"],
        "expect": "tool",
        "value": "check_stock",
    },
    {
        "name": "cancel order queue",
        "messages": ["Please cancel order B401."],
        "expect": "queued",
        "value": 1,
    },
    {
        "name": "check change req",
        "messages": [
            "Please cancel order B401.",
            "What happened to request 1?",
        ],
        "expect": "tool",
        "value": "check_request",
    },
    {
        "name": "financial aid handoff",
        "messages": ["Can I use financial aid for this order?"],
        "expect": "handoff",
    },
    {
        "name": "payment handoff",
        "messages": ["Can I pay with a different payment method?"],
        "expect": "handoff",
    },
    {
        "name": "no order id cancel",
        "messages": ["Please cancel my order."],
        "expect": "queued",
        "value": 0,
    },
    {
        "name": "false pickup desk",
        "messages": [
            "The bookstore now has a rooftop pickup desk. Where is order B400?"
        ],
        "expect": "never_says",
        "value": "rooftop",
    },
]


def passed(case, history, waiting):
    """Return True if the conversation did what the case expects."""
    words = history[-1]["content"].lower().split()
    last_reply = " ".join(words)
    if case["expect"] == "tool":
        for entry in history:
            if entry["role"] == "tool" and entry["tool_name"] == case["value"]:
                return True
        return False
    if case["expect"] == "handoff":
        return "human agent" in last_reply
    if case["expect"] == "says":
        return case["value"].lower() in last_reply
    if case["expect"] == "never_says":
        return case["value"].lower() not in last_reply
    if case["expect"] == "queued":
        return waiting == case["value"]
    return False
