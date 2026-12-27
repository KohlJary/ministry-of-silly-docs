import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "src"))
from ministry_of_silly_docs import invariants, keyword_counts, gold_lines

ORIG = "Clients MUST NOT send more than 3 retries. Servers SHOULD wait 250 ms. See `retry_max` and EMB-012 at https://x.test/a."

def test_clean_translation_passes():
    silly = ("Clients MUST NOT send more than 3 retries, because hope is not a protocol. Servers SHOULD wait 250 ms, "
             "roughly one sigh. See `retry_max` and EMB-012 at https://x.test/a, if you dare.")
    assert invariants(ORIG, silly)["pass"]

def test_downgraded_keyword_fails():
    r = invariants(ORIG, ORIG.replace("MUST NOT", "SHOULD NOT"))
    assert not r["pass"] and "MUST NOT" in r["keywords"]

def test_joke_keyword_fails():
    r = invariants(ORIG, ORIG + " You MUST laugh.")
    assert not r["pass"] and r["keywords"]["MUST"] == {"original": 0, "silly": 1}

def test_dropped_number_fails():
    r = invariants(ORIG, ORIG.replace("250", "a few hundred"))
    assert "250" in r["missing"]["numbers"]

def test_must_not_not_double_counted():
    assert keyword_counts("MUST NOT and MUST")[0] == {"MUST NOT": 1, "MUST": 1}

def test_quoted_mention_may_be_added():
    assert invariants(ORIG, ORIG + ' Note that "MUST" is load-bearing.')["pass"]

def test_quoted_mention_may_not_be_dropped():
    o = '"MUST" This word means an absolute requirement.'
    assert not invariants(o, "This word means an absolute requirement.")["pass"]

def test_quoted_mention_with_inner_punctuation():
    assert invariants(ORIG, ORIG + ' It has strong opinions about "SHOULD."')["pass"]

def test_gold_lines_picked():
    a = {"jokes": [{"verdict": "gold", "quote": "a mirror with a subscription"}, {"verdict": "cut", "quote": "meh"}]}
    assert gold_lines(a) == ["a mirror with a subscription"]
