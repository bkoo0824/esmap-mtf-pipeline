import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mtf


def test_literal_numbers_flagged_and_tokens_ignored():
    txt = "Access is {{ACCESS_NAT}}% in 2024 (Table 2.1).\nLiteral 49.5% here.\n<!-- 12.3% in comment -->\n"
    hits = mtf._lint_literal_numbers(txt)
    assert [h[0] for h in hits] == [2]


def test_allow_region_skipped():
    txt = "<!-- lint:allow-literals: ref -->\n| >=10% | 5 hours |\n<!-- lint:end -->\nok 3.4% bad\n"
    assert [h[0] for h in mtf._lint_literal_numbers(txt)] == [4]
