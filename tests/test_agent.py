import database
from agent import SupportChatbot
from fake_model import FakeModel
from fallback_model import FallbackModel
from keyword_model import KeywordModel
from tools import BookstoreTools


class SilentModel:
    """A model that never has an answer. It stands in for Ollama being switched off."""

    def decide(self, instructions, history, tools):
        return None


def make_bot(tmp_path, model):
    """Build a chatbot over a fresh database with the sample rows."""
    db_file = tmp_path / "test.db"
    database.create_tables(db_file)
    return SupportChatbot("Poppy", "Be friendly.", BookstoreTools(db_file), model)


def ask_for_tool(name, arguments):
    """Build the decision a model returns when it wants a tool."""
    return {"tool": name, "arguments": arguments}


def test_model_chosen_lookup_answers_from_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool("look_up_order", {"order_id": "B400"}),
            {"text": "Order B400 is ready for pickup at North desk."},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Is order B400 ready?")
    assert bot.history[1]["content"] == "Order B400 is ready for pickup at North desk."


def test_made_up_change_never_reaches_the_database(tmp_path):
    model = FakeModel(
        [
            ask_for_tool(
                "request_order_change",
                {"order_id": "B401", "new_value": "cancelled"},
            ),
            {"text": "What change do you want to make?"},
        ]
    )
    bot = make_bot(tmp_path, model)
    bot.respond("Please update order B401")
    assert database.waiting_requests(bot.tools.db_file) == []


def test_fallback_model_uses_keyword_model_when_first_is_silent(tmp_path):
    model = FallbackModel(SilentModel(), KeywordModel())
    bot = make_bot(tmp_path, model)
    reply = bot.respond("Is order B401 ready?")
    assert "B401" in reply
    assert "ordered" in reply
