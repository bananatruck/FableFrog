"""Runs the app against a local stand-in for the OpenAI API, so no key and no money is needed."""
import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import openai_chat_stream as app
import Text_to_Speech as tts


@pytest.fixture
def openai_api(monkeypatch):
    """A server that records each request and streams two pieces of text back."""
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            base = {"id": "1", "object": "chat.completion.chunk", "created": 0, "model": "m"}
            for piece in ("Once ", "upon a time"):
                chunk = {**base, "choices": [{"index": 0, "delta": {"content": piece}, "finish_reason": None}]}
                self.wfile.write(f"data: {json.dumps(chunk)}\n\n".encode())
            # The API may send a last chunk that carries no choices.
            self.wfile.write(f"data: {json.dumps({**base, 'choices': []})}\n\n".encode())
            self.wfile.write(b"data: [DONE]\n\n")

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("OPENAI_API_KEY", "test")
    monkeypatch.setenv("OPENAI_BASE_URL", f"http://127.0.0.1:{server.server_port}/v1")
    monkeypatch.setattr(app, "narrate", lambda story: None)
    yield seen
    server.shutdown()


def test_the_chat_page_can_be_built():
    assert app.build_chat() is not None


def test_a_reply_streams_in_and_grows(openai_api):
    assert list(app.predict("a brave snail", [])) == ["Once ", "Once upon a time"]


def test_earlier_turns_are_sent_once_and_in_order(openai_api):
    history = [
        {"role": "user", "content": [{"type": "text", "text": "a frog"}]},
        {"role": "assistant", "content": [{"type": "text", "text": "What is the frog called?"}]},
    ]
    list(app.predict("Pip", history))
    sent = openai_api[0]["messages"]
    assert sent[0]["role"] == "system"
    assert sent[1:] == [
        {"role": "user", "content": "a frog"},
        {"role": "assistant", "content": "What is the frog called?"},
        {"role": "user", "content": "Pip"},
    ]


def test_the_model_can_be_changed(openai_api, monkeypatch):
    monkeypatch.setenv("OPENAI_MODEL", "another-model")
    list(app.predict("hello", []))
    assert openai_api[0]["model"] == "another-model"


def test_failed_narration_does_not_break_the_story(monkeypatch, capsys):
    monkeypatch.delenv("ELEVENLABS_API_KEY", raising=False)
    app.narrate("Once upon a time")
    assert "narration skipped" in capsys.readouterr().out


def test_a_missing_key_is_explained(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="OPENAI_API_KEY is not set"):
        app.openai_client()


def test_nothing_retired_is_used():
    # Shut down 23 October 2026; deprecated; voices that expire 31 December 2026.
    source = (ROOT / "openai_chat_stream.py").read_text() + (ROOT / "Text_to_Speech.py").read_text()
    for old in ("gpt-3.5-turbo", "eleven_turbo_v2", "pqHfZKP75CvOlQylNhV4", "AZnzlk1XvdvUeBnXmlldc"):
        assert old not in source


def test_speech_is_saved_and_the_voice_can_be_chosen(monkeypatch, tmp_path):
    from pydub import AudioSegment

    clip = tmp_path / "clip.mp3"
    AudioSegment.silent(duration=300).export(clip, format="mp3")
    calls = []

    class Fake:
        class text_to_speech:
            @staticmethod
            def convert(**kwargs):
                calls.append(kwargs)
                return iter([clip.read_bytes()])

    monkeypatch.setattr(tts, "client", lambda: Fake)
    for voice in ("female", "some-other-voice-id"):
        monkeypatch.setenv("ELEVENLABS_VOICE", voice)
        out = tts.text_to_speech_file("Hello", str(tmp_path / "out.mp3"))
        assert Path(out).stat().st_size > 0
    assert calls[0]["voice_id"] == tts.VOICE_IDS["female"]
    assert calls[1]["voice_id"] == "some-other-voice-id"
    assert calls[0]["text"] == "Hello"


def test_the_chat_has_no_share_button():
    chatbot = app.build_chat().chatbot
    assert "share" not in (chatbot.buttons if chatbot.buttons is not None else ["share"])
