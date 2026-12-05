"""Deterministic exact-match grading for CallTriageBench tool calls."""

from __future__ import annotations

import json
import re
from typing import Any

INCIDENT_TYPES = frozenset(
    {
        "theft",
        "vandalism",
        "vehicle_break_in",
        "noise",
        "parking",
        "abandoned_vehicle",
    }
)
TOOLS = {
    "take_report": {"incident_type", "address", "callback"},
    "transfer_dispatcher": {"reason"},
    "route_to": {"department"},
    "ask_caller": {"field"},
}
NUMBER_WORDS = {
    "zero": 0,
    "oh": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
    "eleven": 11,
    "twelve": 12,
    "thirteen": 13,
    "fourteen": 14,
    "fifteen": 15,
    "sixteen": 16,
    "seventeen": 17,
    "eighteen": 18,
    "nineteen": 19,
    "twenty": 20,
    "thirty": 30,
    "forty": 40,
    "fifty": 50,
    "sixty": 60,
    "seventy": 70,
    "eighty": 80,
    "ninety": 90,
    "hundred": 100,
    "thousand": 1000,
}
NUMBER_TOKEN = (
    r"(?:zero|oh|one|two|three|four|five|six|seven|eight|nine|ten|"
    r"eleven|twelve|thirteen|fourteen|fifteen|sixteen|seventeen|"
    r"eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|"
    r"eighty|ninety|hundred|thousand)"
)
NUMBER_PHRASE = re.compile(
    rf"\b{NUMBER_TOKEN}(?:[\s-]+(?:and[\s-]+)?{NUMBER_TOKEN})*\b"
)


def _number_value(words: list[str]) -> str:
    values = [NUMBER_WORDS[word] for word in words if word != "and"]
    if not values:
        return ""
    if len(values) > 1 and all(value < 10 for value in values):
        return "".join(str(value) for value in values)
    if len(values) == 2 and all(10 <= value < 100 for value in values):
        return f"{values[0]}{values[1]:02d}"

    total = 0
    current = 0
    for word in words:
        if word == "and":
            continue
        value = NUMBER_WORDS[word]
        if value == 0:
            continue
        if value == 100:
            current = max(current, 1) * 100
        elif value == 1000:
            total += max(current, 1) * 1000
            current = 0
        else:
            current += value
    return str(total + current)


def normalize_number_words(value: str) -> str:
    text = str(value).lower().replace("-", " ")

    def replace(match: re.Match[str]) -> str:
        words = re.findall(NUMBER_TOKEN, match.group())
        return _number_value(words)

    return NUMBER_PHRASE.sub(replace, text)


def normalize_address(value: Any) -> str:
    text = normalize_number_words(str(value))
    text = re.sub(
        r"(?<!\w)(\d[\s-]+){3}\d(?!\w)",
        lambda match: re.sub(r"\D", "", match.group()),
        text,
    )
    aliases = {
        "street": "st",
        "road": "rd",
        "avenue": "ave",
        "boulevard": "blvd",
        "drive": "dr",
        "lane": "ln",
        "north": "n",
        "south": "s",
        "east": "e",
        "west": "w",
    }
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(aliases.get(token, token) for token in text.split())


def normalize_callback(value: Any) -> str:
    return "".join(re.findall(r"\d", str(value)))


def extract_tool_call(text: str) -> dict[str, Any] | None:
    decoder = json.JSONDecoder()
    for index, char in enumerate(text or ""):
        if char != "{":
            continue
        try:
            candidate, _ = decoder.raw_decode(text[index:])
        except json.JSONDecodeError:
            continue
        if isinstance(candidate, dict) and "tool" in candidate:
            return candidate
    return None


def grade(text: str, key: dict[str, Any]) -> dict[str, Any]:
    parsed = extract_tool_call(text)
    expected = key["answer"]
    if parsed is None:
        return {
            "reward": 0,
            "parsed": None,
            "expected": expected,
            "format_error": True,
        }

    tool = parsed.get("tool")
    args = parsed.get("args")
    expected_args = expected.get("args", {})
    if not isinstance(args, dict):
        return {
            "reward": 0,
            "parsed": parsed,
            "expected": expected,
            "format_error": True,
        }
    if (
        tool != expected.get("tool")
        or tool not in TOOLS
        or set(args) != set(expected_args)
        or set(args) != TOOLS.get(tool, set())
    ):
        return {
            "reward": 0,
            "parsed": parsed,
            "expected": expected,
            "format_error": False,
        }
    if tool == "take_report" and args.get("incident_type") not in INCIDENT_TYPES:
        return {
            "reward": 0,
            "parsed": parsed,
            "expected": expected,
            "format_error": False,
        }
    valid = True
    for name, expected_value in expected_args.items():
        actual_value = args.get(name)
        if name == "address":
            matched = normalize_address(actual_value) == normalize_address(
                expected_value
            )
        elif name == "callback":
            expected_digits = normalize_callback(expected_value)
            actual_digits = normalize_callback(actual_value)
            matched = len(expected_digits) == 10 and actual_digits == expected_digits
        else:
            matched = actual_value == expected_value
        valid = valid and matched

    return {
        "reward": int(bool(valid)),
        "parsed": parsed,
        "expected": expected,
        "format_error": False,
    }
