import hashlib
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BUILD_SCRIPT = PROJECT_ROOT / "scripts" / "build_resources.py"


def _write_candidate_sources(tmp_path: Path) -> tuple[Path, Path]:
    lexicon_path = tmp_path / "legacy_lexicon.csv"
    lexicon_path.write_text(
        "id,lemma,english_gloss,pos,semantic_class,examples,confidence\n"
        "N001,yapa,Aboriginal person,NOUN,human,yapa-rlu (ERG),high\n"
        "V001,yanu,went/go PAST,VERB,motion,,high\n",
        encoding="utf-8",
    )
    cards_path = tmp_path / "legacy_cards.json"
    cards_path.write_text(
        json.dumps(
            {
                "version": "1.0",
                "cards": [
                    {
                        "id": "GC01",
                        "name": "Ergative Case Marking",
                        "rule": "Transitive agents take ergative marking.",
                        "generation_use": "Mark an overt transitive agent.",
                        "evaluation_use": "Flag an unmarked overt transitive agent.",
                        "examples": [{"warlpiri": "yapa-rlu karli wanti-rni"}],
                        "limitations": "Only overt agents are in scope.",
                    }
                ],
            }
        ),
        encoding="utf-8",
    )
    return lexicon_path, cards_path


def _build(tmp_path: Path) -> Path:
    lexicon_path, cards_path = _write_candidate_sources(tmp_path)
    output_dir = tmp_path / "normalized"
    completed = subprocess.run(
        [
            sys.executable,
            str(BUILD_SCRIPT),
            "--source-lexicon",
            str(lexicon_path),
            "--source-cards",
            str(cards_path),
            "--output-dir",
            str(output_dir),
        ],
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, completed.stderr
    return output_dir


def test_build_resources_writes_stable_normalized_records(tmp_path: Path) -> None:
    """A missing stable ID, working status, or gloss alias must fail this test."""
    output_dir = _build(tmp_path)

    lexicon_records = [
        json.loads(line)
        for line in (output_dir / "lexicon_v1.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert lexicon_records == [
        {
            "entry_id": "lex-v1-n001",
            "english_glosses": ["Aboriginal person"],
            "lemma": "yapa",
            "pos": "NOUN",
            "source_confidence": "high",
            "source_entry_id": "N001",
            "source_examples": "yapa-rlu (ERG)",
            "source_gloss": "Aboriginal person",
            "source_resource_id": "legacy-warlpiri-lexicon-v1",
        },
        {
            "entry_id": "lex-v1-v001",
            "english_glosses": ["went/go PAST", "went", "go PAST", "go"],
            "lemma": "yanu",
            "pos": "VERB",
            "source_confidence": "high",
            "source_entry_id": "V001",
            "source_examples": "",
            "source_gloss": "went/go PAST",
            "source_resource_id": "legacy-warlpiri-lexicon-v1",
        },
    ]

    card_records = [
        json.loads(line)
        for line in (output_dir / "grammar_cards_v1.jsonl").read_text(encoding="utf-8").splitlines()
    ]
    assert card_records == [
        {
            "applicability": "Mark an overt transitive agent.",
            "card_id": "g-v1-001",
            "failure_conditions": ["Flag an unmarked overt transitive agent."],
            "instruction": "Transitive agents take ergative marking.",
            "label": "Ergative Case Marking",
            "limitations": "Only overt agents are in scope.",
            "positive_pattern": "yapa-rlu karli wanti-rni",
            "source_card_id": "GC01",
            "source_resource_id": "legacy-warlpiri-grammar-cards-v1",
            "status": "working",
        }
    ]


def test_build_resources_manifest_hashes_exact_written_bytes(tmp_path: Path) -> None:
    """A stale manifest hash must fail this test."""
    output_dir = _build(tmp_path)
    manifest = json.loads((output_dir / "resource_manifest_v1.json").read_text(encoding="utf-8"))

    assert manifest["resource_version"] == "v1"
    assert manifest["lexicon"]["record_count"] == 2
    assert manifest["grammar_cards"]["record_count"] == 1
    for key, filename in (("lexicon", "lexicon_v1.jsonl"), ("grammar_cards", "grammar_cards_v1.jsonl")):
        expected_hash = hashlib.sha256((output_dir / filename).read_bytes()).hexdigest()
        assert manifest[key]["path"] == filename
        assert manifest[key]["sha256"] == expected_hash
