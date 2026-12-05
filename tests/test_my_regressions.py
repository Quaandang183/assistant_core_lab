"""Lab 8 Part E: turn YOUR Week-7 failures into regression tests.

Write at least three tests. Each one must:
  - have a name that says what went wrong, e.g. test_empty_sources_does_not_crash_ui
  - FAIL on the old code (check by temporarily undoing your fix), and PASS after the fix.
Use the fixtures `service`, `settings` from conftest.py, or build a TestClient like tests/test_security.py.
"""
from assistant_core.models import Message


def test_example_greeting_still_works(service):
    """Example: a control case that must never break."""
    assert "Hello" in service.handle(Message(text="hi")).answer

def test_sidebar_guidance_does_not_route_all_requests_to_training_office(monkeypatch):
    """The global disclaimer must not send card reissue requests to the wrong office."""
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    from ui import api_client

    class HealthyBackend:
        def __init__(self, _base_url):
            pass

        def healthy(self):
            return True

    monkeypatch.setattr(api_client, "AssistantClient", HealthyBackend)
    app_path = Path(__file__).resolve().parents[1] / "ui" / "app.py"
    app = AppTest.from_file(str(app_path)).run()

    assert not app.exception
    disclaimers = [
        caption.value.casefold()
        for caption in app.sidebar.caption
        if "ai assistant" in caption.value.casefold()
    ]
    assert len(disclaimers) == 1
    assert "training office" not in disclaimers[0]
    assert "office named in the answer" in disclaimers[0] or "academic advisor" in disclaimers[0]


def _run_ui_app(monkeypatch, reply_text: str = "Thesis registration requires 120 credits."):
    """Mount ui/app.py in Streamlit AppTest with a stubbed healthy backend."""
    from pathlib import Path

    from streamlit.testing.v1 import AppTest

    from ui import api_client
    from ui.api_client import ChatResult

    asked: list[tuple[str, str]] = []

    class StubBackend:
        def __init__(self, _base_url):
            pass

        def healthy(self):
            return True

        def ask(self, question: str, session_id: str) -> ChatResult:
            asked.append((question, session_id))
            return ChatResult(
                ok=True,
                answer=reply_text,
                intent="handbook",
                sources=[{"id": "H26#5.3", "title": "Thesis registration"}],
                request_id="req-ui-1",
            )

    monkeypatch.setattr(api_client, "AssistantClient", StubBackend)
    app_path = Path(__file__).resolve().parents[1] / "ui" / "app.py"
    app = AppTest.from_file(str(app_path)).run()
    return app, asked


def test_chat_input_placeholder_guides_specific_questions(monkeypatch):
    """BUG-1: Chat input placeholder must guide specific questions instead of broad handbook lookups."""
    app, _ = _run_ui_app(monkeypatch)

    assert not app.exception
    assert len(app.chat_input) == 1
    placeholder = app.chat_input[0].placeholder.casefold()
    assert "the handbook" not in placeholder
    assert "thesis" in placeholder
    assert "credit" in placeholder or "requirement" in placeholder
    assert "card" in placeholder


def test_main_screen_displays_clickable_quick_start_prompts(monkeypatch):
    """BUG-2: Startup screen must show clickable example prompts in the main area and submit on click."""
    reply = "You need 120 credits to register for a thesis."
    app, asked = _run_ui_app(monkeypatch, reply_text=reply)

    assert not app.exception
    main_labels = [button.label for button in app.main.button]
    assert len(main_labels) >= 2
    assert any("118 credits" in label.casefold() for label in main_labels)
    assert any("student id card" in label.casefold() for label in main_labels)

    first_prompt = main_labels[0]
    app = app.main.button[0].click().run()

    assert not app.exception
    assert asked and asked[0][0] == first_prompt
    rendered = [msg.markdown[0].value for msg in app.chat_message if msg.markdown]
    assert first_prompt in rendered
    assert reply in rendered

