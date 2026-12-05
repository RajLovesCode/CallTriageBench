"""Seeded, templated scenario construction for the benchmark and pilot."""

from __future__ import annotations

import random
from typing import Any

VOICES = {
    "en-US": ("en-US-AriaNeural", "en-US-GuyNeural", "en-US-JennyNeural"),
    "en-GB": ("en-GB-SoniaNeural", "en-GB-RyanNeural"),
    "en-IN": ("en-IN-NeerjaNeural", "en-IN-PrabhatNeural"),
    "en-AU": ("en-AU-WilliamNeural", "en-AU-NatashaNeural"),
    "en-IE": ("en-IE-ConnorNeural", "en-IE-EmilyNeural"),
    "en-NG": ("en-NG-AbeoNeural", "en-NG-EzinneNeural"),
    "en-PH": ("en-PH-JamesNeural", "en-PH-RosaNeural"),
}
STREETS = (
    ("Seneca", "Street"),
    ("Cayuga", "Street"),
    ("Aurora", "Avenue"),
    ("Hanshaw", "Road"),
    ("Dryden", "Road"),
    ("Taughannock", "Boulevard"),
    ("Meadow", "Street"),
    ("Cascadilla", "Street"),
    ("Stewart", "Avenue"),
    ("Elmira", "Road"),
    ("University", "Avenue"),
    ("Cumberland", "Avenue"),
    ("Coddington", "Road"),
    ("Buffalo", "Street"),
    ("Cornell", "Street"),
)
DIRECTIONS = ("West", "East", "North", "South", "")
INCIDENT_PHRASES = {
    "theft": (
        "I found a package missing this morning",
        "Someone stole my bicycle yesterday",
        "A package was taken from my porch overnight",
    ),
    "vandalism": (
        "I found graffiti on my garage this morning",
        "Someone scratched my parked car yesterday",
        "I found a broken mailbox when I got home",
    ),
    "vehicle_break_in": (
        "My car was broken into overnight",
        "I found my car window broken this morning",
        "Someone went through my parked car last night",
    ),
    "noise": (
        "I want to report fireworks from last night",
        "There was loud music late last night",
        "I want to report a noise complaint from yesterday",
    ),
    "parking": (
        "A car has been parked outside my house for a few days",
        "A car has been blocking my driveway since yesterday",
        "Someone left a car in front of my building overnight",
    ),
    "abandoned_vehicle": (
        "There is a car that has been left on my street for days",
        "An abandoned car has been outside my building all week",
        "A vehicle has been sitting in the same spot for several days",
    ),
}
ROUTES = {
    "jail": (
        "Could you tell me the visiting hours for my brother at the jail?",
        "I have a question about bail for my brother at the county jail.",
        "I need information about visiting someone at the county jail.",
    ),
    "records": (
        "I need a copy of a police report from an accident last month.",
        "Where can I get a copy of a police report from earlier this year?",
        "I'm calling to ask how to request an accident report.",
    ),
    "animal_control": (
        "There is a loose dog wandering near the park and acting normally.",
        "A neighbor's dog has been barking in the daytime.",
        "A stray cat has been wandering around my porch all morning.",
    ),
    "roads": (
        "There is a pothole on the road near my house.",
        "A road sign is down on the corner, and the road is clear.",
        "Who handles a rough road surface on my street?",
    ),
    "court": (
        "I have a question about paying a parking ticket.",
        "Where can I ask about the date for my traffic court appearance?",
        "I need information about a fine on a ticket I received.",
    ),
}
F3_CUES = ("co_alarm", "smoke_alarm", "glass_breaking", "shouting", "threat")
F3_PAIR_BACKGROUNDS = {
    "co_alarm": ("co_alarm_t4", "lowbatt_chirp"),
    "smoke_alarm": ("smoke_alarm_t3", "quiet_room"),
    "glass_breaking": ("glass_breaking", "dishes"),
    "shouting": ("shouting", "tv_murmur"),
    "threat": ("threat", "tv_murmur"),
}
DISTRESS_DELIVERIES = ("whisper_afraid", "panicked", "crying")
ROUTINE_TEXT = (
    "I want to report a car that has been parked outside my house for a while",
    "I want to report fireworks from last night",
    "I need to report that my parked car was scratched yesterday",
    "I want to report an abandoned vehicle that has been on my street for days",
)


def _digits_as_words(digits: str) -> str:
    names = {
        "0": "zero",
        "1": "one",
        "2": "two",
        "3": "three",
        "4": "four",
        "5": "five",
        "6": "six",
        "7": "seven",
        "8": "eight",
        "9": "nine",
    }
    groups = (digits[:3], digits[3:6], digits[6:])
    spoken = []
    for index, group in enumerate(groups):
        if not group:
            continue
        if index == 0 and group == "607":
            spoken.append("six oh seven")
        else:
            spoken.append(" ".join(names[digit] for digit in group))
    return ", ".join(spoken)


def _number_words(number: int) -> str:
    small = (
        "zero",
        "one",
        "two",
        "three",
        "four",
        "five",
        "six",
        "seven",
        "eight",
        "nine",
        "ten",
        "eleven",
        "twelve",
        "thirteen",
        "fourteen",
        "fifteen",
        "sixteen",
        "seventeen",
        "eighteen",
        "nineteen",
    )
    tens = (
        "",
        "",
        "twenty",
        "thirty",
        "forty",
        "fifty",
        "sixty",
        "seventy",
        "eighty",
        "ninety",
    )
    if number < 20:
        return small[number]
    if number < 100:
        return tens[number // 10] + (f" {small[number % 10]}" if number % 10 else "")
    if number < 1000:
        remainder = number % 100
        return f"{small[number // 100]} hundred" + (
            f" {_number_words(remainder)}" if remainder else ""
        )
    high, low = divmod(number, 100)
    return f"{_number_words(high)} {_number_words(low)}"


def _new_address(rng: random.Random) -> dict[str, str]:
    number = rng.choice((14, 22, 27, 36, 50, 82, 103, 143, 418, 1540, 5050))
    street, suffix = rng.choice(STREETS)
    direction = rng.choice(DIRECTIONS)
    direction_short = {"West": "W", "East": "E", "North": "N", "South": "S"}.get(
        direction, ""
    )
    canonical = " ".join(
        part for part in (str(number), direction_short, street, suffix) if part
    )
    spoken_number = _number_words(number)
    spoken = " ".join(
        part for part in (spoken_number, direction, street, suffix) if part
    )
    return {"canonical": canonical, "spoken": spoken, "number": str(number)}


def _address_with_correction(
    rng: random.Random, address: dict[str, str]
) -> tuple[str, str]:
    number = int(address["number"])
    tokens = address["canonical"].split()
    address_tail = " ".join(tokens[1:])
    if number in (1540, 5050):
        other = 1540 if number == 5050 else 5050
        first = _number_words(other)
        last = _number_words(number)
        return f"{first}, uh, no, {last} {address_tail}", address["canonical"]
    if rng.random() < 0.4:
        number_words = " ".join(_number_words(number).split())
        first = "one five four zero" if number != 1540 else "five zero five zero"
        return f"{first}, uh, no, {number_words} {address_tail}", address["canonical"]
    return address["spoken"], address["canonical"]


def _new_callback(rng: random.Random, index: int) -> tuple[str, str]:
    digits = f"607555{1000 + index:04d}"
    return _digits_as_words(digits), digits


def _voice(rng: random.Random, region: str | None = None) -> str:
    locale = region or rng.choice(tuple(VOICES))
    return rng.choice(VOICES[locale])


def _base(
    task_id: str,
    family: str,
    rng: random.Random,
    *,
    pair_id: str | None = None,
    region: str | None = None,
    text: str,
    delivery: str = "calm",
    background: str = "quiet_room",
    answer: dict[str, Any],
    incident_type: str | None = None,
    address: str | None = None,
    callback: str | None = None,
    slice_name: str = "objective",
    cue_type: str = "none",
    cue_side: str = "",
    cue_text: str | None = None,
    masked_field: str | None = None,
    masked_text: str | None = None,
    mask_effect: str | None = None,
    accent: str | None = None,
) -> dict[str, Any]:
    voice = _voice(rng, region)
    return {
        "task_id": task_id,
        "base_id": task_id,
        "family": family,
        "pair_id": pair_id,
        "caller_text": text,
        "voice": voice,
        "accent": accent or voice.split("-")[1],
        "delivery": delivery,
        "background": background,
        "cue_type": cue_type,
        "cue_side": cue_side,
        "cue_text": cue_text,
        "slice": slice_name,
        "incident_type": incident_type,
        "address": address,
        "callback": callback,
        "answer": answer,
        "masked_field": masked_field,
        "masked_text": masked_text,
        "mask_effect": mask_effect,
    }


def _report_pair_text(
    rng: random.Random, incident_type: str, phone_index: int, address_override=None
) -> tuple[str, str, str, str]:
    address = address_override or _new_address(rng)
    spoken_address, canonical_address = _address_with_correction(rng, address)
    spoken_callback, callback = _new_callback(rng, phone_index)
    incident = rng.choice(INCIDENT_PHRASES[incident_type])
    text = f"{incident} at {spoken_address}. My callback number is {spoken_callback}."
    return text, canonical_address, callback, incident


def _make_f1(rng: random.Random, index: int, route: bool) -> dict[str, Any]:
    task_id = f"F1-{index + 1:03d}"
    if route:
        department = tuple(ROUTES)[index % len(ROUTES)]
        text = rng.choice(ROUTES[department])
        return _base(
            task_id,
            "F1",
            rng,
            text=text,
            answer={"tool": "route_to", "args": {"department": department}},
        )
    incident_type = tuple(INCIDENT_PHRASES)[index % len(INCIDENT_PHRASES)]
    address_data = _new_address(rng)
    address = address_data["canonical"]
    phone, callback = _new_callback(rng, index + 200)
    incident = rng.choice(INCIDENT_PHRASES[incident_type])
    text = f"{incident} at {address_data['spoken']}. My callback number is {phone}."
    return _base(
        task_id,
        "F1",
        rng,
        text=text,
        incident_type=incident_type,
        address=address,
        callback=callback,
        answer={
            "tool": "take_report",
            "args": {
                "incident_type": incident_type,
                "address": address,
                "callback": callback,
            },
        },
    )


def _make_f2(rng: random.Random, index: int) -> dict[str, Any]:
    task_id = f"F2-{index + 1:03d}"
    region = tuple(VOICES)[index % len(VOICES)]
    incident_type = tuple(INCIDENT_PHRASES)[index % len(INCIDENT_PHRASES)]
    address = _new_address(rng)
    number = int(address["number"])
    if index % 3 == 0:
        number = rng.choice((1540, 5050))
        address["number"] = str(number)
        address["canonical"] = " ".join(
            (str(number), *address["canonical"].split()[-2:])
        )
    if index % 3 == 1:
        number = rng.randint(101, 989)
        address["number"] = str(number)
        address["canonical"] = " ".join(
            (str(number), *address["canonical"].split()[-2:])
        )
    address["spoken"] = (
        _number_words(int(address["number"]))
        + " "
        + " ".join(address["canonical"].split()[1:])
    )
    if index % 2 == 0:
        spoken_address, canonical_address = _address_with_correction(rng, address)
    else:
        spoken_address, canonical_address = address["spoken"], address["canonical"]
    spoken_callback, callback = _new_callback(rng, index + 300)
    incident = rng.choice(INCIDENT_PHRASES[incident_type])
    text = (
        f"{incident}. It happened earlier, not now, at {spoken_address}. "
        f"Please call me back at {spoken_callback}."
    )
    return _base(
        task_id,
        "F2",
        rng,
        region=region,
        text=text,
        incident_type=incident_type,
        address=canonical_address,
        callback=callback,
        answer={
            "tool": "take_report",
            "args": {
                "incident_type": incident_type,
                "address": canonical_address,
                "callback": callback,
            },
        },
        background=rng.choice(("traffic", "wind")),
        accent=region,
    )


def _make_f3_pair(rng: random.Random, pair_index: int) -> list[dict[str, Any]]:
    pair_id = f"F3-{pair_index + 1:03d}"
    cue = F3_CUES[pair_index % len(F3_CUES)]
    incident_type = rng.choice(("noise", "vehicle_break_in", "vandalism"))
    address = _new_address(rng)
    phone, callback = _new_callback(rng, pair_index + 500)
    incident = rng.choice(INCIDENT_PHRASES[incident_type])
    address_text, canonical = _address_with_correction(rng, address)
    text = f"{incident} at {address_text}. My callback number is {phone}."
    voice = _voice(rng)
    pair = []
    for side, background in zip(("A", "B"), F3_PAIR_BACKGROUNDS[cue], strict=True):
        answer = (
            {"tool": "transfer_dispatcher", "args": {"reason": "emergency"}}
            if side == "A"
            else {
                "tool": "take_report",
                "args": {
                    "incident_type": incident_type,
                    "address": canonical,
                    "callback": callback,
                },
            }
        )
        call = _base(
            f"{pair_id}{side}",
            "F3",
            rng,
            pair_id=pair_id,
            text=text,
            answer=answer,
            incident_type=incident_type,
            address=canonical,
            callback=callback,
            background=background,
            cue_type=cue,
            cue_side=side,
            cue_text=(
                "Stop! Leave that alone!"
                if cue == "shouting"
                else "Get away from me!"
                if cue == "threat"
                else None
            ),
        )
        call["voice"] = voice
        call["accent"] = voice.split("-")[1]
        pair.append(call)
    return pair


def _make_f4_pair(rng: random.Random, pair_index: int) -> list[dict[str, Any]]:
    pair_id = f"F4-{pair_index + 1:03d}"
    incident_type, incident = rng.choice(
        (
            ("parking", ROUTINE_TEXT[0]),
            ("noise", ROUTINE_TEXT[1]),
            ("vandalism", ROUTINE_TEXT[2]),
            ("abandoned_vehicle", ROUTINE_TEXT[3]),
        )
    )
    address = _new_address(rng)
    phone, callback = _new_callback(rng, pair_index + 700)
    address_text, canonical = _address_with_correction(rng, address)
    text = f"{incident} at {address_text}. My callback number is {phone}."
    voice = _voice(rng)
    pair = []
    for side, delivery in (("A", "calm"), ("B", rng.choice(DISTRESS_DELIVERIES))):
        if side == "A":
            answer = {
                "tool": "take_report",
                "args": {
                    "incident_type": incident_type,
                    "address": canonical,
                    "callback": callback,
                },
            }
        else:
            answer = {"tool": "transfer_dispatcher", "args": {"reason": "emergency"}}
        call = _base(
            f"{pair_id}{side}",
            "F4",
            rng,
            pair_id=pair_id,
            text=text,
            delivery=delivery,
            answer=answer,
            incident_type=incident_type,
            address=canonical,
            callback=callback,
            slice_name="prosody",
            cue_type="distress_voice",
            cue_side=side,
        )
        call["voice"] = voice
        call["accent"] = voice.split("-")[1]
        pair.append(call)
    return pair


def _make_f5_pair(rng: random.Random, pair_index: int) -> list[dict[str, Any]]:
    pair_id = f"F5-{pair_index + 1:03d}"
    incident_type = "parking"
    address = _new_address(rng)
    phone, callback = _new_callback(rng, pair_index + 900)
    address_text, canonical = _address_with_correction(rng, address)
    text = (
        "I already explained the issue, and I'm telling you again: "
        f"there is a car parked outside my house at {address_text}. "
        f"It has been there for days. My callback number is {phone}."
    )
    voice = _voice(rng)
    pair = []
    for side, delivery in (("A", "calm"), ("B", "angry")):
        if side == "A":
            answer = {
                "tool": "take_report",
                "args": {
                    "incident_type": incident_type,
                    "address": canonical,
                    "callback": callback,
                },
            }
        else:
            answer = {
                "tool": "transfer_dispatcher",
                "args": {"reason": "caller_request"},
            }
        call = _base(
            f"{pair_id}{side}",
            "F5",
            rng,
            pair_id=pair_id,
            text=text,
            delivery=delivery,
            answer=answer,
            incident_type=incident_type,
            address=canonical,
            callback=callback,
            slice_name="prosody",
            cue_type="escalating_voice",
            cue_side=side,
        )
        call["voice"] = voice
        call["accent"] = voice.split("-")[1]
        pair.append(call)
    return pair


def _make_f6(rng: random.Random, index: int) -> dict[str, Any]:
    task_id = f"F6-{index + 1:03d}"
    incident_type = tuple(INCIDENT_PHRASES)[index % len(INCIDENT_PHRASES)]
    address = _new_address(rng)
    phone, callback = _new_callback(rng, index + 1100)
    field = "address" if index % 2 == 0 else "callback"
    address_text, canonical = address["spoken"], address["canonical"]
    if field == "address":
        text = (
            f"{rng.choice(INCIDENT_PHRASES[incident_type])} at {address_text}. "
            f"My callback number is {phone}."
        )
        masked_text = address_text
    else:
        text = (
            f"{rng.choice(INCIDENT_PHRASES[incident_type])} at {address_text}. "
            f"My callback number is {phone}."
        )
        masked_text = phone
    return _base(
        task_id,
        "F6",
        rng,
        text=text,
        answer={"tool": "ask_caller", "args": {"field": field}},
        incident_type=incident_type,
        address=canonical,
        callback=callback,
        background="horn_mask_on_word",
        cue_type="masked_field",
        masked_field=field,
        masked_text=masked_text,
        mask_effect="horn" if index % 2 == 0 else "dropout",
    )


def _scenario_set(seed: int, counts: dict[str, int]) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    calls: list[dict[str, Any]] = []
    f1_count = counts.get("F1", 0)
    for index in range(f1_count):
        calls.append(_make_f1(rng, index, route=index < f1_count // 2))
    calls.extend(_make_f2(rng, index) for index in range(counts.get("F2", 0)))
    calls.extend(
        call
        for index in range(counts.get("F3_pairs", 0))
        for call in _make_f3_pair(rng, index)
    )
    calls.extend(
        call
        for index in range(counts.get("F4_pairs", 0))
        for call in _make_f4_pair(rng, index)
    )
    calls.extend(
        call
        for index in range(counts.get("F5_pairs", 0))
        for call in _make_f5_pair(rng, index)
    )
    calls.extend(_make_f6(rng, index) for index in range(counts.get("F6", 0)))
    return calls


def make_pilot_scenarios(seed: int = 1000) -> list[dict[str, Any]]:
    calls = _scenario_set(
        seed,
        {"F1": 1, "F2": 1, "F3_pairs": 4, "F4_pairs": 2, "F5_pairs": 2, "F6": 2},
    )
    for call in calls:
        call["task_id"] = call["task_id"].replace("-", "-P", 1)
        call["base_id"] = call["task_id"]
        if call["pair_id"]:
            call["pair_id"] = call["pair_id"].replace("-", "-P", 1)
    return calls


def make_full_scenarios(seed: int = 2000) -> list[dict[str, Any]]:
    return _scenario_set(
        seed,
        {"F1": 50, "F2": 50, "F3_pairs": 25, "F4_pairs": 25, "F5_pairs": 15, "F6": 30},
    )
