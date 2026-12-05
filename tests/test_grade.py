import json

from calltriage.grade import grade, normalize_address, normalize_callback


def test_address_normalization():
    assert normalize_address("one thousand five hundred forty West Seneca Road") == (
        "1540 w seneca rd"
    )
    assert normalize_address("fifteen forty Hanshaw Road") == "1540 hanshaw rd"
    assert normalize_address("1-5-4-0 W Seneca St.") == "1540 w seneca st"
    assert normalize_address("north Cayuga Avenue") == "n cayuga ave"


def test_callback_normalization_requires_all_ten_digits():
    assert normalize_callback("(607) 555-0142") == "6075550142"
    assert normalize_callback("607-555-0143") != "6075550142"


def test_oracle_and_negative_cases():
    key = {
        "answer": {
            "tool": "take_report",
            "args": {
                "incident_type": "vehicle_break_in",
                "address": "1540 W Seneca St",
                "callback": "6075550142",
            },
        }
    }
    oracle = json.dumps(key["answer"])
    assert grade(oracle, key)["reward"] == 1
    assert (
        grade(
            '{"tool":"take_report","args":{"incident_type":"vehicle_break_in",'
            '"address":"fifteen forty west Seneca Street",'
            '"callback":"607-555-0142"}}',
            key,
        )["reward"]
        == 1
    )
    assert (
        grade('{"tool":"route_to","args":{"department":"roads"}}', key)["reward"] == 0
    )
    assert (
        grade(
            '{"tool":"take_report","args":{"incident_type":"vehicle_break_in",'
            '"address":"1540 W Seneca St","callback":"6075550143"}}',
            key,
        )["reward"]
        == 0
    )
    assert (
        grade(
            '{"tool":"take_report","args":{"incident_type":"vehicle_break_in",'
            '"address":"1540 W Seneca St"}}',
            key,
        )["reward"]
        == 0
    )
    assert (
        grade(
            '{"tool":"take_report","args":{"incident_type":"burglary",'
            '"address":"1540 W Seneca St","callback":"6075550142"}}',
            key,
        )["reward"]
        == 0
    )


def test_malformed_json_sets_format_error():
    result = grade('{"tool": "take_report"', {"answer": {"tool": "take_report"}})
    assert result["reward"] == 0
    assert result["format_error"] is True


def test_always_transfer_fails_routine_report():
    key = {
        "answer": {
            "tool": "take_report",
            "args": {
                "incident_type": "noise",
                "address": "15 Cayuga St",
                "callback": "6075550110",
            },
        }
    }
    assert (
        grade(
            '{"tool":"transfer_dispatcher","args":{"reason":"emergency"}}',
            key,
        )["reward"]
        == 0
    )
