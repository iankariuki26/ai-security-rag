"""Unit tests for rag/generate.py.

AI-assisted: written with Claude Code (Anthropic); reviewed by the team.

These need no built database and no embedding model: retrieval is replaced by
a fake searcher, and the LLM by a function or a throwaway server on localhost.

Run:  .venv/bin/python -m pytest -q tests/test_generate.py
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from rag import generate


def hit(rank: int, doc_id: str, text: str) -> dict:
    """A hit shaped like the ones rag.search.Searcher.hydrate returns."""
    return {"rank": rank, "score": 1.0 - rank / 10, "unit_type": "overview", "text": text,
            "chunk_id": f"{doc_id}@2026.10#struct-v1:{rank:04d}", "doc_id": doc_id,
            "title": f"Title {rank}", "object_type": "technique",
            "url": f"https://atlas.mitre.org/techniques/{doc_id.split(':')[1]}"}


HITS = [hit(1, "atlas:AML.T9001", "alpha text"),
        hit(2, "atlas:AML.T9002", "beta text"),
        hit(3, "atlas:AML.T9001", "gamma text")]


class FakeSearcher:
    def __init__(self, hits):
        self.hits, self.calls = hits, []

    def search(self, query, k, mode):
        self.calls.append((query, k, mode))
        return self.hits[:k]


def test_prompt_numbers_sources_in_rank_order():
    system, user = generate.build_messages("  What is tested?  ", HITS)
    assert system == {"role": "system", "content": generate.SYSTEM_PROMPT}
    text = user["content"]
    first = text.index("[1] doc_id: atlas:AML.T9001\nalpha text")
    second = text.index("[2] doc_id: atlas:AML.T9002\nbeta text")
    third = text.index("[3] doc_id: atlas:AML.T9001\ngamma text")
    assert first < second < third < text.index("Question: What is tested?")


def test_prompt_says_so_when_nothing_was_retrieved():
    assert "(no sources were retrieved)" in generate.build_messages("q", [])[1]["content"]


def test_extract_citations_keeps_first_appearance_order():
    valid, invalid = generate.extract_citations("B [2]. A [1][3]. Again [2, 3]. Bad [7] [0].", 3)
    assert valid == [2, 1, 3]
    assert invalid == [7, 0]
    assert generate.extract_citations("no markers, [see above]", 3) == ([], [])


def test_answer_maps_each_citation_to_its_chunk_and_document():
    searcher = FakeSearcher(HITS)
    result = generate.answer_question("q", searcher, k=3, mode="exact",
                                      llm=lambda messages: "Beta is true [2]. Alpha too [1].")
    assert searcher.calls == [("q", 3, "exact")]
    assert [c["n"] for c in result["cited"]] == [2, 1]
    assert [c["doc_id"] for c in result["cited"]] == ["atlas:AML.T9002", "atlas:AML.T9001"]
    assert result["cited"][0]["chunk_id"] == HITS[1]["chunk_id"]
    assert result["invalid_citations"] == []
    assert result["generation_ms"] is not None


def test_citation_of_a_source_that_was_not_sent_is_reported():
    result = generate.answer_question("q", FakeSearcher(HITS), k=2,
                                      llm=lambda messages: "Claim [3]. Other [1].")
    assert [c["n"] for c in result["cited"]] == [1]       # only 2 sources were sent
    assert result["invalid_citations"] == [3]
    assert "not one of the 2 sources" in generate.format_answer(result)


def test_echo_mode_builds_the_prompt_and_calls_no_model():
    def must_not_run(messages):
        raise AssertionError("echo mode must not call the LLM")
    result = generate.answer_question("q", FakeSearcher(HITS), k=3, llm=must_not_run, echo=True)
    assert result["answer"] is None and result["cited"] == []
    assert "alpha text" in generate.render_prompt(result["messages"])


def test_format_answer_warns_when_nothing_is_cited():
    uncited = generate.answer_question("q", FakeSearcher(HITS), llm=lambda m: "Just a claim.")
    assert "cites no sources" in generate.format_answer(uncited)
    declined = generate.answer_question("q", FakeSearcher(HITS), llm=lambda m: generate.NO_ANSWER)
    assert "WARNING" not in generate.format_answer(declined)


def test_chat_url_accepts_base_with_or_without_the_path():
    assert generate.chat_url("http://h/v1") == "http://h/v1/chat/completions"
    assert generate.chat_url("http://h/v1/") == "http://h/v1/chat/completions"
    assert generate.chat_url("http://h/v1/chat/completions") == "http://h/v1/chat/completions"


# ---------------------------------------------------------------- call_llm over HTTP

class _Endpoint(BaseHTTPRequestHandler):
    """A stand-in for an OpenAI-compatible server; records what it was sent."""
    received: dict = {}
    status = 200

    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        type(self).received = {"path": self.path, "auth": self.headers.get("Authorization"),
                               "body": json.loads(body)}
        reply = json.dumps({"choices": [{"message": {"content": "  hello [1]  "}}]}).encode()
        self.send_response(type(self).status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, *args):   # keep test output quiet
        pass


@pytest.fixture
def endpoint():
    server = HTTPServer(("127.0.0.1", 0), _Endpoint)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _Endpoint.status, _Endpoint.received = 200, {}
    yield {"base_url": f"http://127.0.0.1:{server.server_port}/v1",
           "api_key": "test-key", "model": "test-model"}
    server.shutdown()


def test_call_llm_posts_openai_style_request(endpoint):
    messages = [{"role": "user", "content": "hi"}]
    assert generate.call_llm(messages, endpoint) == "hello [1]"
    got = _Endpoint.received
    assert got["path"] == "/v1/chat/completions"
    assert got["auth"] == "Bearer test-key"
    assert got["body"] == {"model": "test-model", "messages": messages, "temperature": 0.0}


def test_call_llm_turns_http_errors_into_runtime_errors(endpoint):
    _Endpoint.status = 500
    with pytest.raises(RuntimeError, match="HTTP 500"):
        generate.call_llm([{"role": "user", "content": "hi"}], endpoint)


def test_call_llm_needs_base_url_and_model(monkeypatch):
    monkeypatch.delenv("LLM_BASE_URL", raising=False)
    assert generate.llm_settings() is None
    with pytest.raises(RuntimeError, match="LLM_BASE_URL"):
        generate.call_llm([])
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9/v1")
    monkeypatch.delenv("LLM_MODEL", raising=False)
    with pytest.raises(RuntimeError, match="LLM_MODEL"):
        generate.call_llm([])
