import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from warlpiri_synth.pipeline import make_wg_record
from warlpiri_synth.prompting import render_wg_request
from warlpiri_synth.providers import DeepSeekProvider
from warlpiri_synth.retrieval import retrieve_context


INPUT_RECORD = {
    "input_id": "enw-v1-001",
    "english_input": "The dog ran.",
    "required_glosses": ["Dog", "ran"],
    "candidate_card_ids": ["g-v1-010", "g-v1-005"],
    "input_version": "v1",
    "status": "frozen",
}

LEXICON = [
    {"entry_id": "lex-v1-b002", "lemma": "jarntu", "english_glosses": ["dog"]},
    {"entry_id": "lex-v1-a001", "lemma": "yuwarli", "english_glosses": ["Dog"]},
    {"entry_id": "lex-v1-v001", "lemma": "parnkaja", "english_glosses": ["ran"]},
]

CARDS = [
    {"card_id": "g-v1-010", "label": "Grounding", "instruction": "Use only supplied entries.", "status": "working"},
    {"card_id": "g-v1-005", "label": "Tense", "instruction": "Match the supplied tense.", "status": "working"},
]


def test_retrieval_and_prompt_are_deterministic_and_json_only() -> None:
    """Removing candidate sorting, the per-gloss cap, or JSON-only output must fail this test."""
    context = retrieve_context(INPUT_RECORD, LEXICON, CARDS, max_candidates_per_gloss=1)

    assert context["candidate_entry_ids"] == ["lex-v1-a001", "lex-v1-v001"]
    assert context["selected_card_ids"] == ["g-v1-005", "g-v1-010"]
    payload = render_wg_request(INPUT_RECORD, context, model="deepseek-v4-flash", temperature=0.0)
    assert payload["model"] == "deepseek-v4-flash"
    assert payload["temperature"] == 0.0
    assert payload["stream"] is False
    prompt = json.loads(payload["messages"][1]["content"])
    assert prompt["prompt_version"] == "wg-prompt-v1"
    assert prompt["response_contract"] == {"output_text": "string", "uncertainty": "string", "used_entry_ids": ["string"]}


def test_provider_failure_becomes_a_safe_preserved_input_record() -> None:
    """Discarding a failed input or exposing an API key through an error must fail this test."""
    context = retrieve_context(INPUT_RECORD, LEXICON, CARDS, max_candidates_per_gloss=2)

    class FailingResponse:
        status_code = 503

    def failing_post(*_args, **_kwargs):
        return FailingResponse()

    provider = DeepSeekProvider(api_key="do-not-expose-this", post=failing_post)
    reply = provider.generate({"model": "deepseek-v4-flash", "messages": [], "stream": False})
    record = make_wg_record(INPUT_RECORD, context, reply, run_id="wg-v1-test-001")

    assert reply == {"ok": False, "error_type": "http_status_503"}
    assert "do-not-expose-this" not in json.dumps(reply)
    assert record["input_id"] == "enw-v1-001"
    assert record["candidate_entry_ids"] == ["lex-v1-a001", "lex-v1-b002", "lex-v1-v001"]
    assert record["selected_card_ids"] == ["g-v1-005", "g-v1-010"]
    assert record["parse_status"] == "provider_error"
    assert record["provider_error_type"] == "http_status_503"
    assert record["output_text"] == ""


def test_structured_provider_content_becomes_a_wg_output_record() -> None:
    """Invalid JSON or an unsupported used entry ID must fail structured response handling."""
    context = retrieve_context(INPUT_RECORD, LEXICON, CARDS, max_candidates_per_gloss=2)
    reply = {
        "ok": True,
        "content": json.dumps(
            {
                "output_text": "yuwarli parnkaja",
                "used_entry_ids": ["lex-v1-a001", "lex-v1-v001"],
                "uncertainty": "working-card guidance is simplified",
            }
        ),
    }

    record = make_wg_record(INPUT_RECORD, context, reply, run_id="wg-v1-test-001")

    assert record["parse_status"] == "ok"
    assert record["output_text"] == "yuwarli parnkaja"
    assert record["used_entry_ids"] == ["lex-v1-a001", "lex-v1-v001"]
    assert record["provider_error_type"] is None
