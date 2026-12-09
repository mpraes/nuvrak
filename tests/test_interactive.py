from io import StringIO

import questionary
from rich.console import Console

from nuvrak import interactive
from nuvrak.core.metadata import Metadata


def test_interactive_search_prompts_before_showing_content(monkeypatch, tmp_path):
    content = tmp_path / "broadcast-join.py"
    content.write_text("df.hint('broadcast')\n", encoding="utf-8")
    item = Metadata(
        name="Broadcast Join",
        type="snippet",
        technology="python",
        category="joins",
        tags=["spark"],
        path=content,
    )

    monkeypatch.setattr(interactive, "load_all_metadata", lambda _root: [item])

    buffer = StringIO()
    monkeypatch.setattr(
        interactive,
        "console",
        Console(file=buffer, force_terminal=False, width=120, no_color=True),
    )

    calls = []
    text_answers = iter(["broadcast", "", "/q"])
    select_answers = iter([item])
    confirm_answers = iter([True])

    def fake_text(message, **kwargs):
        calls.append(("text", message))

        class Prompt:
            def ask(self):
                return next(text_answers)

        return Prompt()

    def fake_select(message, *, choices, **kwargs):
        calls.append(("select", message))
        values = [choice.value for choice in choices]
        assert item in values
        assert interactive.NEW_SEARCH in values

        class Prompt:
            def ask(self):
                return next(select_answers)

        return Prompt()

    def fake_confirm(message, **kwargs):
        calls.append(("confirm", message))

        class Prompt:
            def ask(self):
                return next(confirm_answers)

        return Prompt()

    monkeypatch.setattr(questionary, "text", fake_text)
    monkeypatch.setattr(questionary, "select", fake_select)
    monkeypatch.setattr(questionary, "confirm", fake_confirm)

    interactive.interactive_search()

    assert [kind for kind, _ in calls] == ["text", "select", "confirm", "text", "text"]
    output = buffer.getvalue()
    assert "Broadcast Join" in output
    assert "df.hint('broadcast')" in output


def test_interactive_search_new_search_returns_to_query(monkeypatch):
    item = Metadata(
        name="Broadcast Join",
        type="snippet",
        technology="python",
        category="joins",
        tags=["spark"],
    )
    monkeypatch.setattr(interactive, "load_all_metadata", lambda _root: [item])

    calls = []
    text_answers = iter(["broadcast", "/q"])

    def fake_text(message, **kwargs):
        calls.append("text")

        class Prompt:
            def ask(self):
                return next(text_answers)

        return Prompt()

    def fake_select(message, *, choices, **kwargs):
        calls.append("select")

        class Prompt:
            def ask(self):
                return interactive.NEW_SEARCH

        return Prompt()

    monkeypatch.setattr(questionary, "text", fake_text)
    monkeypatch.setattr(questionary, "select", fake_select)

    interactive.interactive_search()

    assert calls == ["text", "select", "text"]
