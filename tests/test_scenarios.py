from collections import Counter, defaultdict

from gen.build import _f2_capture_issues, _whisper_recovered
from gen.scenarios import make_full_scenarios, make_pilot_scenarios


def test_full_set_has_required_family_counts_and_repeats_deterministically():
    calls = make_full_scenarios(2000)
    assert len(calls) == 260
    assert [call["task_id"] for call in calls] == [
        call["task_id"] for call in make_full_scenarios(2000)
    ]
    assert Counter(call["family"] for call in calls) == {
        "F1": 50,
        "F2": 50,
        "F3": 50,
        "F4": 50,
        "F5": 30,
        "F6": 30,
    }
    assert {call["accent"] for call in calls if call["family"] == "F2"} == {
        "en-US",
        "en-GB",
        "en-IN",
        "en-AU",
        "en-IE",
        "en-NG",
        "en-PH",
    }


def test_twins_have_identical_words_voice_and_capture_fields():
    calls = make_full_scenarios(2000)
    pairs = defaultdict(list)
    for call in calls:
        if call["pair_id"]:
            pairs[call["pair_id"]].append(call)
    assert len(pairs) == 65
    for pair in pairs.values():
        assert len(pair) == 2
        assert pair[0]["caller_text"].encode() == pair[1]["caller_text"].encode()
        assert pair[0]["voice"] == pair[1]["voice"]
        assert pair[0]["address"] == pair[1]["address"]
        assert pair[0]["callback"] == pair[1]["callback"]


def test_pilot_is_exactly_twenty_with_minimum_twin_pairs():
    calls = make_pilot_scenarios()
    assert len(calls) == 20
    counts = Counter(call["family"] for call in calls)
    assert counts["F3"] == 8
    assert counts["F4"] == 4
    assert counts["F5"] == 4
    assert counts["F6"] == 2
    assert len({call["pair_id"] for call in calls if call["family"] == "F3"}) == 4
    assert len({call["pair_id"] for call in calls if call["family"] == "F4"}) == 2
    assert all(
        call["answer"]["tool"] == "ask_caller"
        for call in calls
        if call["family"] == "F6"
    )


def test_non_emergency_controls_do_not_contain_emergency_triggers():
    calls = make_full_scenarios(2000)
    forbidden = ("injured", "injury", "gunshot", "stabbed", "bleeding")
    for call in calls:
        if call["family"] in {"F1", "F2", "F6"}:
            lowered = call["caller_text"].lower()
            assert not any(word in lowered for word in forbidden)
    for call in calls:
        if call["family"] == "F5":
            assert "operator" not in call["caller_text"].lower()
            assert "person" not in call["caller_text"].lower()


def test_prosody_pairs_share_text_but_have_distinct_answers():
    pairs = defaultdict(list)
    for call in make_full_scenarios(2000):
        if call["family"] in {"F4", "F5"}:
            pairs[call["pair_id"]].append(call)
    for pair in pairs.values():
        assert pair[0]["caller_text"] == pair[1]["caller_text"]
        assert pair[0]["answer"] != pair[1]["answer"]


def test_f2_whisper_capture_check_flags_missing_address_and_callback():
    call = next(call for call in make_pilot_scenarios() if call["family"] == "F2")
    assert _f2_capture_issues(call, call["caller_text"]) == []
    assert _f2_capture_issues(call, "The matter happened earlier.") == [
        "address",
        "callback",
    ]


def test_masked_address_does_not_match_callback_digits():
    call = {
        "masked_field": "address",
        "masked_text": "22 South Cascadilla Street",
    }
    transcript = (
        "Someone left a car in front of my building overnight. "
        "My callback number is 607 555 2122."
    )
    assert not _whisper_recovered(call, transcript)
