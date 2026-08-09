import hashlib
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BUILD_SCRIPT = PROJECT_ROOT / "scripts" / "build_team_lexicon_v2.py"


def test_team_tsv_build_preserves_snapshot_and_row_level_mapping(tmp_path: Path) -> None:
    """Changing a raw TSV row, its stable mapping, or either hash must fail this test."""
    source_tsv = tmp_path / "en_wbp.tsv"
    source_bytes = b"dog\tmaliki\r\nchurch\tjaaji\r\n"
    source_tsv.write_bytes(source_bytes)
    output_dir = tmp_path / "resources"

    completed = subprocess.run(
        [
            sys.executable,
            str(BUILD_SCRIPT),
            "--source-tsv",
            str(source_tsv),
            "--source-relative-path",
            "references/lexc-draft-plan/LexC-Gen/lexicons/en_wbp.tsv",
            "--output-dir",
            str(output_dir),
        ],
        check=False,
        capture_output=True,
        text=True,
    )

    assert completed.returncode == 0, completed.stderr
    snapshot = output_dir / "lexc_en_wbp_v2.tsv"
    lexicon = output_dir / "lexicon_v2_team.jsonl"
    manifest_path = output_dir / "resource_manifest_v2_team.json"
    assert snapshot.read_bytes() == source_bytes

    records = [json.loads(line) for line in lexicon.read_text(encoding="utf-8").splitlines()]
    assert records == [
        {
            "english_glosses": ["dog"],
            "entry_id": "lex-v2-team-000001",
            "lemma": "maliki",
            "pos": "unknown",
            "source_confidence": "not-provided",
            "source_entry_id": "lexc-en-wbp-line-000001",
            "source_english": "dog",
            "source_examples": "",
            "source_gloss": "dog",
            "source_line_number": 1,
            "source_resource_id": "team-provided-warlpiri-lexc-tsv-v2",
            "source_warlpiri": "maliki",
        },
        {
            "english_glosses": ["church"],
            "entry_id": "lex-v2-team-000002",
            "lemma": "jaaji",
            "pos": "unknown",
            "source_confidence": "not-provided",
            "source_entry_id": "lexc-en-wbp-line-000002",
            "source_english": "church",
            "source_examples": "",
            "source_gloss": "church",
            "source_line_number": 2,
            "source_resource_id": "team-provided-warlpiri-lexc-tsv-v2",
            "source_warlpiri": "jaaji",
        },
    ]

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["resource_version"] == "v2"
    assert manifest["resource_classification"] == "team-provided working lexicon"
    assert manifest["license_status"] == "unconfirmed"
    assert manifest["source_snapshot"] == {
        "path": "lexc_en_wbp_v2.tsv",
        "record_count": 2,
        "sha256": hashlib.sha256(source_bytes).hexdigest(),
        "source_relative_path": "references/lexc-draft-plan/LexC-Gen/lexicons/en_wbp.tsv",
    }
    assert manifest["lexicon"] == {
        "path": "lexicon_v2_team.jsonl",
        "record_count": 2,
        "sha256": hashlib.sha256(lexicon.read_bytes()).hexdigest(),
        "source_resource_id": "team-provided-warlpiri-lexc-tsv-v2",
    }


def test_team_tsv_build_refuses_to_replace_a_frozen_v2_resource(tmp_path: Path) -> None:
    """Reusing an output path with a different source TSV must fail rather than rewrite history."""
    source_tsv = tmp_path / "en_wbp.tsv"
    source_tsv.write_text("dog\tmaliki\n", encoding="utf-8")
    output_dir = tmp_path / "resources"
    command = [
        sys.executable,
        str(BUILD_SCRIPT),
        "--source-tsv",
        str(source_tsv),
        "--source-relative-path",
        "references/lexc-draft-plan/LexC-Gen/lexicons/en_wbp.tsv",
        "--output-dir",
        str(output_dir),
    ]
    first = subprocess.run(command, check=False, capture_output=True, text=True)
    source_tsv.write_text("dog\twujuju\n", encoding="utf-8")
    second = subprocess.run(command, check=False, capture_output=True, text=True)

    assert first.returncode == 0, first.stderr
    assert second.returncode == 1
    assert "refusing to overwrite frozen resource" in second.stderr
