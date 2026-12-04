# tools.py
# Author: Alyxandria Gibson

import database


class BookstoreTools:
    """The tools the model may ask for. Every request is checked in a run first."""

    def __init__(self, db_file):
        """Remember which database the tools read and write."""
        self.db_file = db_file

    def tool_list(self):
        """Return the tools the model may ask for. They are not called here."""
        return [
            self.look_up_order,
            self.check_stock,
            self.request_order_change,
            self.check_request,
        ]

    def look_up_order(self, order_id):
        """Look up the status and pickup desk of one order.

        ARGS:
            order_id: The order ID, like B400.
        """
        for word in order_id.upper().split():
            order = database.find_order(self.db_file, word.strip("?.!,"))
            if order is not None:
                return (
                    f"Order {order['order_id']} is {order['status']} "
                    f"at {order['pickup_desk']}."
                )
        return "No order with that ID was found. Order IDs look like B400."

    def check_stock(self, title):
        """Check how many of one textbook are in stock and its price.

        ARGS:
            title: The textbook title, such as Intro to Accounting.
        """
        for name in database.textbook_names(self.db_file):
            if name.lower() in title.lower():
                textbook = database.find_textbook(self.db_file, name)
                stock = textbook["stock"]
                return (
                    f"We have {stock} of {textbook['title']} in stock, "
                    f"at ${textbook['price']:.2f}."
                )
        return "That textbook was not found."

    def request_order_change(self, order_id, new_value):
        """Ask staff to change the status of one order. Staff must approve it.

        ARGS:
            order_id: The order ID, like B401.
            new_value: The requested new order status, like cancelled.
        """
        order_id = order_id.upper()
        if database.find_order(self.db_file, order_id) is None:
            return "No order with that ID was found. Order IDs look like B401."
        number = database.add_change_request(self.db_file, order_id, new_value)
        return f"Request {number} was sent to staff. The order has not changed yet."

    def check_request(self, number):
        """Check what staff decided about one change request.

        ARGS:
            number: The request number, like 1.
        """
        try:
            request = database.find_request(self.db_file, int(number))
        except ValueError:
            return "Request numbers look like 1."
        except OverflowError:
            return f"There is no request {number}."
        if request is None:
            return f"There is no request {number}."
        order_id = request["order_id"]
        if request["status"] == "waiting":
            return f"Request {number} for order {order_id} is waiting for staff."
        return f"Request {number} for order {order_id} was {request['status']}."

    def run(self, name, arguments, history):
        """Check one tool request. Run the tool only if every test passes."""
        if name == "look_up_order":
            order_id = self.clean(arguments, "order_id")
            if order_id == "":
                return "The order ID is missing. Ask the customer for it."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            return self.look_up_order(order_id)
        if name == "check_stock":
            title = self.clean(arguments, "title")
            if title == "":
                return "The textbook title is missing. Ask the customer which textbook."
            return self.check_stock(title)
        if name == "request_order_change":
            order_id = self.clean(arguments, "order_id")
            new_value = self.clean(arguments, "new_value")
            if order_id == "" or new_value == "":
                return "The order ID and the new status are both needed."
            if not self.customer_said(history, order_id):
                return "The customer has not given that order ID. Ask them for it."
            cancel_requested = (
                self.customer_said(history, "cancel")
                or self.customer_said(history, "cancellation")
                or self.customer_said(history, "cancelled")
            )
            if not (
                self.customer_said(history, new_value)
                or (new_value.lower() == "cancelled" and cancel_requested)
            ):
                return "The customer has not given that change. Ask them for it."
            return self.request_order_change(order_id, new_value)
        if name == "check_request":
            number = self.clean(arguments, "number")
            if number == "":
                return "The request number is missing. Ask the customer for it."
            if not self.customer_said(history, number):
                return "The customer has not given that change request number. Ask them for it."
            return self.check_request(number)
        return f"There is no tool named {name}."

    def clean(self, arguments, key):
        """Return one argument as text without extra spaces, or "" if it is missing."""
        return str(arguments.get(key, "")).strip()

    def words(self, text):
        """Return text in lower case as whole words, without ?.!,# around each word."""
        cleaned = []
        for word in text.lower().split():
            cleaned.append(word.strip("?.!,#"))
        return " " + " ".join(cleaned) + " "

    def customer_said(self, history, text):
        """Return True if the customer typed text as whole words."""
        wanted = self.words(text)
        for message in history:
            if message["role"] == "user" and wanted in self.words(message["content"]):
                return True
        return False
