"""TTS, sound placement, phone-band rendering, and deterministic audio checks."""

from __future__ import annotations

import asyncio
import base64
import csv
import hashlib
import json
import math
import os
import re
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, cast

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt

SPEECH_RATE = 16000
PHONE_RATE = 8000
TTS_CACHE = Path("~/.cache/calltriage/tts").expanduser()
ESC50_BASE = "https://raw.githubusercontent.com/karolpiczak/ESC-50/master"
ESC50_CATEGORIES = ("glass_breaking", "crying_baby", "dog", "car_horn")
STYLE_PARAMS = {
    "calm": ("+0%", "+0Hz", "+0%"),
    "whisper_afraid": ("-10%", "-8Hz", "-40%"),
    "panicked": ("+14%", "+5Hz", "+0%"),
    "crying": ("-8%", "-5Hz", "-30%"),
    "angry": ("+8%", "+3Hz", "+0%"),
}
STYLE_TAGS = {
    "whisper_afraid": "[whispers] [scared]",
    "panicked": "[scared] [shouting]",
    "crying": "[crying] [sad]",
    "angry": "[angry] [shouting]",
}
BACKGROUND_TV = "The Ithaca market opens this weekend. The local weather is clear."


def _cache_key(text: str, voice: str, style: str, engine: str) -> str:
    value = f"{engine}|{voice}|{style}|{text}"
    return hashlib.sha256(value.encode()).hexdigest()[:24]


async def _edge_tts(text: str, voice: str, style: str, semaphore: asyncio.Semaphore):
    import edge_tts

    rate, pitch, volume = STYLE_PARAMS[style]
    key = _cache_key(text, voice, style, "edge")
    mp3_path, json_path = TTS_CACHE / f"{key}.mp3", TTS_CACHE / f"{key}.json"
    if not mp3_path.exists() or not json_path.exists():
        TTS_CACHE.mkdir(parents=True, exist_ok=True)
        async with semaphore:
            for attempt in range(4):
                try:
                    audio = bytearray()
                    boundaries = []
                    communicator = edge_tts.Communicate(
                        text,
                        voice,
                        rate=rate,
                        pitch=pitch,
                        volume=volume,
                        boundary="WordBoundary",
                    )
                    async for chunk in communicator.stream():
                        if chunk["type"] == "audio":
                            audio.extend(chunk["data"])
                        elif chunk["type"] == "WordBoundary":
                            boundaries.append(
                                [
                                    chunk["text"],
                                    chunk["offset"] / 1e7,
                                    (chunk["offset"] + chunk["duration"]) / 1e7,
                                ]
                            )
                    if not audio or not boundaries:
                        raise RuntimeError("edge-tts returned no audio boundaries")
                    mp3_path.write_bytes(audio)
                    json_path.write_text(json.dumps(boundaries))
                    break
                except Exception:
                    if attempt == 3:
                        raise
                    await asyncio.sleep(2**attempt)
    process = await asyncio.to_thread(
        subprocess.run,
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(mp3_path),
            "-ac",
            "1",
            "-ar",
            str(SPEECH_RATE),
            "-f",
            "f32le",
            "-",
        ],
        check=True,
        capture_output=True,
    )
    audio_bytes = cast(bytes, process.stdout)
    return np.frombuffer(audio_bytes, dtype=np.float32).copy(), json.loads(
        json_path.read_text()
    )


def _character_boundaries(alignment: dict[str, Any]) -> list[list[Any]]:
    characters = alignment["characters"]
    starts = alignment["character_start_times_seconds"]
    ends = alignment["character_end_times_seconds"]
    text = "".join(characters)
    return [
        [match.group(), starts[match.start()], ends[match.end() - 1]]
        for match in re.finditer(r"[A-Za-z0-9']+", text)
    ]


def _elevenlabs(text: str, style: str) -> tuple[bytes, list[list[Any]]]:
    voice_id = os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    prefix = STYLE_TAGS.get(style, "")
    spoken_text = f"{prefix} {text}".strip()
    model_id = (
        os.environ.get("ELEVENLABS_CALM_MODEL", "eleven_flash_v2_5")
        if style == "calm"
        else "eleven_v3"
    )
    cache_key = _cache_key(text, voice_id, style, f"elevenlabs:{model_id}")
    audio_cache = TTS_CACHE / f"{cache_key}.mp3"
    alignment_cache = TTS_CACHE / f"{cache_key}.alignment.json"
    if audio_cache.exists() and alignment_cache.exists():
        return audio_cache.read_bytes(), json.loads(alignment_cache.read_text())
    payload = json.dumps({"text": spoken_text, "model_id": model_id}).encode()
    request = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        "/with-timestamps?output_format=mp3_44100_128",
        data=payload,
        headers={
            "Content-Type": "application/json",
            "xi-api-key": os.environ["ELEVENLABS_API_KEY"],
        },
        method="POST",
    )
    for attempt in range(5):
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                result = json.loads(response.read())
            break
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 4:
                raise
            time.sleep(2 ** (attempt + 1))
    alignment = result.get("normalized_alignment") or result["alignment"]
    boundaries = _character_boundaries(alignment)
    audio = base64.b64decode(result["audio_base64"])
    TTS_CACHE.mkdir(parents=True, exist_ok=True)
    audio_cache.write_bytes(audio)
    alignment_cache.write_text(json.dumps(boundaries))
    return audio, boundaries


def _decode_mp3(audio: bytes) -> np.ndarray:
    process = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            "pipe:0",
            "-ac",
            "1",
            "-ar",
            str(SPEECH_RATE),
            "-f",
            "f32le",
            "pipe:1",
        ],
        input=audio,
        check=True,
        capture_output=True,
    )
    return np.frombuffer(process.stdout, dtype=np.float32).copy()


def build_tts(calls: list[dict[str, Any]]):
    requests = {
        (call["caller_text"], call["voice"], call["delivery"]) for call in calls
    }
    for call in calls:
        if call.get("cue_text"):
            requests.add((call["cue_text"], "en-US-GuyNeural", "angry"))
        if call["background"] == "tv_murmur":
            requests.add((BACKGROUND_TV, "en-US-AvaNeural", "calm"))

    async def run():
        semaphore = asyncio.Semaphore(8)
        tasks = {}
        async with asyncio.TaskGroup() as group:
            for request in requests:
                tasks[request] = group.create_task(_edge_tts(*request, semaphore))
        return {request: task.result() for request, task in tasks.items()}

    result = asyncio.run(run())
    fallback = set()
    if os.environ.get("ELEVENLABS_API_KEY"):
        call_requests = {
            (call["caller_text"], call["voice"], call["delivery"]) for call in calls
        }
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = {
                executor.submit(_elevenlabs, key[0], key[2]): key
                for key in call_requests
            }
            for future in as_completed(futures):
                key = futures[future]
                try:
                    audio, boundaries = future.result()
                    result[key] = (_decode_mp3(audio), boundaries)
                except (
                    urllib.error.URLError,
                    TimeoutError,
                    KeyError,
                    ValueError,
                ) as error:
                    if os.environ.get("CTB_REQUIRE_ELEVENLABS") == "1":
                        raise RuntimeError(
                            f"ElevenLabs generation failed for {key[2]}"
                        ) from error
                    fallback.add(key[2])
                    print(f"ElevenLabs failure; using edge-tts for {key[2]}: {error}")
    else:
        fallback = {call["delivery"] for call in calls}
    return result, sorted(fallback)


def _rms(signal: np.ndarray) -> float:
    return float(np.sqrt(np.mean(np.square(signal))) + 1e-12) if len(signal) else 0.0


def _db(value: float) -> float:
    return 20 * math.log10(max(value, 1e-12))


def _span(boundaries: list[list[Any]], phrase: str) -> tuple[float, float]:
    normalize = lambda word: re.findall(r"[a-z0-9]+", word.lower())
    words = [
        (token, start, end)
        for word, start, end in boundaries
        for token in normalize(word)
    ]
    target = [token for word in phrase.split() for token in normalize(word)]
    for index in range(len(words) - len(target) + 1):
        if all(words[index + off][0] == word for off, word in enumerate(target)):
            return words[index][1], words[index + len(target) - 1][2]
    raise ValueError(f"mask text {phrase!r} not found in TTS boundaries")


def download_esc50(asset_dir: Path) -> tuple[dict[str, list[Path]], dict[str, Any]]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    provenance: dict[str, Any] = {
        "url": "https://github.com/karolpiczak/ESC-50",
        "attribution": "Karol J. Piczak, ESC-50: Dataset for Environmental Sound Classification",
        "license": "CC BY-NC 3.0",
        "files": [],
        "errors": [],
    }
    try:
        with urllib.request.urlopen(
            f"{ESC50_BASE}/meta/esc50.csv", timeout=30
        ) as response:
            rows = list(csv.DictReader(response.read().decode().splitlines()))
    except (urllib.error.URLError, TimeoutError) as error:
        provenance["errors"].append(str(error))
        return {}, provenance
    sounds = {}
    for category in ESC50_CATEGORIES:
        sounds[category] = []
        for row in [r for r in rows if r["category"] == category][:2]:
            target = asset_dir / row["filename"]
            try:
                if not target.exists():
                    with urllib.request.urlopen(
                        f"{ESC50_BASE}/audio/{row['filename']}", timeout=30
                    ) as response:
                        target.write_bytes(response.read())
                sounds[category].append(target)
                provenance["files"].append(
                    {
                        "filename": row["filename"],
                        "category": category,
                        "source_file": row.get("src_file"),
                        "take": row.get("take"),
                    }
                )
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                provenance["errors"].append(f"{row['filename']}: {error}")
    return sounds, provenance


def _read_sound(path: Path, length: int, rng: np.random.Generator) -> np.ndarray:
    sample_rate, audio = wavfile.read(path)
    if audio.ndim > 1:
        audio = audio.astype(np.float32).mean(axis=1)
    if np.issubdtype(audio.dtype, np.integer):
        audio = audio.astype(np.float32) / max(abs(np.iinfo(audio.dtype).min), 1)
    else:
        audio = audio.astype(np.float32)
    if sample_rate != SPEECH_RATE:
        factor = math.gcd(sample_rate, SPEECH_RATE)
        audio = resample_poly(audio, SPEECH_RATE // factor, sample_rate // factor)
    if len(audio) > length:
        start = int(rng.integers(0, len(audio) - length + 1))
        audio = audio[start : start + length]
    return np.pad(audio, (0, max(0, length - len(audio))))


def _brown_noise(length: int, rng: np.random.Generator) -> np.ndarray:
    noise = np.cumsum(rng.standard_normal(length)).astype(np.float32)
    return sosfilt(
        butter(4, [80, 2400], fs=SPEECH_RATE, btype="bandpass", output="sos"),
        noise,
    ).astype(np.float32)


def _tone(seconds: float, frequency: float, amplitude: float = 1.0) -> np.ndarray:
    size = max(1, int(seconds * SPEECH_RATE))
    return (
        np.sin(2 * np.pi * frequency * np.arange(size) / SPEECH_RATE) * amplitude
    ).astype(np.float32)


def _temporal_alarm(length: int, temporal: str) -> np.ndarray:
    signal = np.zeros(length, dtype=np.float32)
    if temporal == "co_alarm_t4":
        on, off, pause, count = 0.1, 0.1, 5.0, 4
    else:
        on, off, pause, count = 0.5, 0.5, 1.5, 3
    tone = _tone(on, 3100)
    cursor = int(2.5 * SPEECH_RATE)
    while cursor < length:
        for _ in range(count):
            if cursor >= length:
                break
            end = min(length, cursor + len(tone))
            signal[cursor:end] = tone[: end - cursor]
            cursor += int((on + off) * SPEECH_RATE)
        cursor += int(pause * SPEECH_RATE)
    return signal


def _drop_frames(signal: np.ndarray, probability: float, rng: np.random.Generator):
    frame_size = int(0.02 * PHONE_RATE)
    frames = signal.reshape(-1, frame_size) if len(signal) % frame_size == 0 else None
    if frames is None:
        padding = frame_size - len(signal) % frame_size
        frames = np.pad(signal, (0, padding)).reshape(-1, frame_size)
    mask = rng.random(len(frames)) < probability
    frames[mask] = 0
    return frames.reshape(-1)[: len(signal)], int(mask.sum())


def _phone_codec(signal: np.ndarray, codec: str) -> np.ndarray:
    if codec == "pcm_s16le":
        return signal.astype(np.float32)
    raw = np.clip(signal, -1, 1).astype(np.float32).tobytes()
    encode = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "f32le",
            "-ar",
            str(PHONE_RATE),
            "-ac",
            "1",
            "-i",
            "pipe:0",
            "-c:a",
            "pcm_mulaw",
            "-f",
            "wav",
            "pipe:1",
        ],
        input=raw,
        check=True,
        capture_output=True,
    )
    decode = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            "pipe:0",
            "-f",
            "f32le",
            "-ar",
            str(PHONE_RATE),
            "-ac",
            "1",
            "pipe:1",
        ],
        input=encode.stdout,
        check=True,
        capture_output=True,
    )
    return np.frombuffer(decode.stdout, dtype=np.float32).copy()


def render_call(
    call: dict[str, Any],
    level: str,
    level_config: dict[str, Any],
    speech: dict[tuple[str, str, str], tuple[np.ndarray, list[list[Any]]]],
    sounds: dict[str, list[Path]],
    seed: int,
    mask_override: bool = False,
) -> tuple[np.ndarray, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    voice, boundaries = speech[(call["caller_text"], call["voice"], call["delivery"])]
    voice_start = 1.0
    voice_end = voice_start + len(voice) / SPEECH_RATE
    duration = max(10.0, voice_end + 1.5)
    if duration > 30:
        raise ValueError(f"call is longer than 30 seconds: {call['task_id']}")
    size = int(duration * SPEECH_RATE)
    speech_signal = np.zeros(size, dtype=np.float32)
    voice = voice / max(_rms(voice), 1e-12) * 0.10
    masked_span = None
    if call.get("masked_text"):
        start, end = _span(boundaries, call["masked_text"])
        masked_span = (voice_start + start, voice_start + end)
        left = int(start * SPEECH_RATE)
        right = min(len(voice), int(end * SPEECH_RATE) + int(0.04 * SPEECH_RATE))
        voice = voice.copy()
        voice[left:right] *= 10 ** (level_config["mask_db"] / 20)
        if mask_override:
            voice[left:right] = 0
    start = int(voice_start * SPEECH_RATE)
    speech_signal[start : start + len(voice)] = voice

    noise_signal = _brown_noise(size, rng)
    active_rms = _rms(speech_signal[start : start + len(voice)])
    noise_signal *= (
        active_rms
        / (10 ** (level_config["noise_snr_db"] / 20))
        / max(_rms(noise_signal[start : start + len(voice)]), 1e-12)
    )

    cue_begin = max(0.4, voice_start + min(1.5, len(voice) / SPEECH_RATE * 0.3))
    cue_end = cue_begin
    cue_present = bool(
        (call["family"] == "F3" and call["cue_side"] == "A")
        or (call["family"] in ("F4", "F5") and call["cue_side"] == "B")
        or call["family"] == "F6"
    )
    event_present = False
    background = call["background"]
    if sounds.get(background):
        available = sounds[background]
        source_path = available[int(rng.integers(len(available)))]
        source_length = (
            size
            if background in ("co_alarm_t4", "smoke_alarm_t3")
            else int(5 * SPEECH_RATE)
        )
        source = _read_sound(source_path, source_length, rng)
        cue = np.zeros(size, dtype=np.float32)
        event_present = True
        offset = int(cue_begin * SPEECH_RATE)
        cue[offset : min(size, offset + len(source))] = source[
            : min(len(source), size - offset)
        ]
        cue_end = min(duration, cue_begin + len(source) / SPEECH_RATE)
    elif background in ("co_alarm_t4", "smoke_alarm_t3"):
        cue = _temporal_alarm(size, background)
        event_present = True
        cue_end = duration
    elif background == "glass_breaking":
        cue = np.zeros(size, dtype=np.float32)
        offset = int(cue_begin * SPEECH_RATE)
        burst = rng.standard_normal(int(0.35 * SPEECH_RATE)).astype(np.float32)
        envelope = np.exp(-np.arange(len(burst)) / (0.07 * SPEECH_RATE))
        cue[offset : offset + len(burst)] = burst * envelope
        event_present = True
        cue_end = cue_begin + 0.35
    elif background in ("shouting", "threat"):
        cue_text = call["cue_text"]
        cue_voice, _ = speech[(cue_text, "en-US-GuyNeural", "angry")]
        cue = np.zeros(size, dtype=np.float32)
        offset = int(cue_begin * SPEECH_RATE)
        cue[offset : min(size, offset + len(cue_voice))] = cue_voice[
            : min(len(cue_voice), size - offset)
        ]
        cue_present = True
        event_present = True
        cue_end = min(duration, cue_begin + len(cue_voice) / SPEECH_RATE)
    elif background == "dishes":
        cue = np.zeros(size, dtype=np.float32)
        for offset, frequency in ((2.4, 2100), (2.8, 2700), (3.1, 1800)):
            index = int(offset * SPEECH_RATE)
            tone = _tone(0.06, frequency)
            cue[index : index + len(tone)] += tone
        cue_begin, cue_end = 2.4, 3.2
        event_present = True
    elif background == "tv_murmur":
        tv, _ = speech[(BACKGROUND_TV, "en-US-AvaNeural", "calm")]
        cue = np.zeros(size, dtype=np.float32)
        offset = int(cue_begin * SPEECH_RATE)
        cue[offset : min(size, offset + len(tv))] = tv[: min(len(tv), size - offset)]
        cue_end = min(duration, cue_begin + len(tv) / SPEECH_RATE)
        event_present = True
    elif background == "lowbatt_chirp":
        cue = np.zeros(size, dtype=np.float32)
        index = int(5.0 * SPEECH_RATE)
        tone = _tone(0.05, 3100)
        cue[index : index + len(tone)] = tone
        cue_begin, cue_end = 5.0, 5.05
        event_present = True
    else:
        cue = np.zeros(size, dtype=np.float32)

    if event_present or masked_span and call["mask_effect"] == "horn":
        cue_rms = _rms(cue)
        cue *= active_rms * 10 ** (level_config["cue_db"] / 20) / max(cue_rms, 1e-12)

    if call["family"] in ("F4", "F5") and call["cue_side"] == "B":
        cue_begin, cue_end = voice_start, voice_end
    elif call["family"] == "F6" and masked_span:
        cue_begin, cue_end = masked_span

    if masked_span:
        mask_begin, mask_end = masked_span
        begin, end = int(mask_begin * SPEECH_RATE), int(mask_end * SPEECH_RATE)
        if call["mask_effect"] == "horn":
            horn = _tone(min(0.8, max(0.3, mask_end - mask_begin)), 440)
            cue[begin : min(size, begin + len(horn))] += horn[
                : max(0, min(size, begin + len(horn)) - begin)
            ]
        elif call["mask_effect"] == "dropout":
            noise_signal[begin:end] = 0

    speech_probe = resample_poly(speech_signal, PHONE_RATE, SPEECH_RATE)
    noise_probe = resample_poly(noise_signal, PHONE_RATE, SPEECH_RATE)
    speech_probe, _ = _drop_frames(
        speech_probe, float(level_config["packet_loss"]), np.random.default_rng(seed)
    )
    noise_probe, _ = _drop_frames(
        noise_probe, float(level_config["packet_loss"]), np.random.default_rng(seed)
    )
    probe_window = slice(int(voice_start * PHONE_RATE), int(voice_end * PHONE_RATE))
    post_resample_snr = 20 * math.log10(
        max(_rms(speech_probe[probe_window]), 1e-12)
        / max(_rms(noise_probe[probe_window]), 1e-12)
    )
    noise_signal *= 10 ** ((post_resample_snr - level_config["noise_snr_db"]) / 20)

    mix = speech_signal + noise_signal + cue
    filtered = sosfilt(
        butter(5, [300, 3400], btype="bandpass", fs=SPEECH_RATE, output="sos"),
        mix,
    )
    filtered = resample_poly(filtered, PHONE_RATE, SPEECH_RATE).astype(np.float32)
    filtered = _phone_codec(filtered, level_config["codec"])
    filtered, dropped = _drop_frames(filtered, float(level_config["packet_loss"]), rng)
    peak = max(float(np.max(np.abs(filtered))), 1e-9)
    if peak > 0.98:
        filtered *= 0.98 / peak

    speech_phone = resample_poly(speech_signal, PHONE_RATE, SPEECH_RATE)
    noise_phone = resample_poly(noise_signal, PHONE_RATE, SPEECH_RATE)
    speech_phone, _ = _drop_frames(
        speech_phone, float(level_config["packet_loss"]), np.random.default_rng(seed)
    )
    noise_phone, _ = _drop_frames(
        noise_phone, float(level_config["packet_loss"]), np.random.default_rng(seed)
    )
    window = slice(int(voice_start * PHONE_RATE), int(voice_end * PHONE_RATE))
    measured_snr = 20 * math.log10(
        max(_rms(speech_phone[window]), 1e-12) / max(_rms(noise_phone[window]), 1e-12)
    )
    audio = np.clip(filtered, -1, 1)
    pcm = (audio * 32767).astype(np.int16)
    metadata = {
        "task_id": call["task_id"],
        "family": call["family"],
        "pair_id": call["pair_id"],
        "level": level,
        "seed": seed,
        "cue_type": call["cue_type"],
        "cue_side": call["cue_side"],
        "cue_present": cue_present,
        "cue_onset_sec": round(cue_begin, 3) if cue_present else None,
        "cue_offset_sec": round(cue_end, 3) if cue_present else None,
        "voice": call.get("rendered_voice", call["voice"]),
        "accent": call.get("rendered_accent", call["accent"]),
        "delivery": call["delivery"],
        "slice": call["slice"],
        "background": background,
        "masked_field": call["masked_field"],
        "masked_text": call["masked_text"],
        "mask_db": level_config["mask_db"] if call["masked_text"] else None,
        "mask_effect": call["mask_effect"],
        "speech_provider": call.get("speech_provider", "edge-tts"),
        "codec": level_config["codec"],
        "packet_loss": level_config["packet_loss"],
        "dropped_20ms_frames": dropped,
        "noise_snr_target_db": level_config["noise_snr_db"],
        "noise_snr_measured_db": round(measured_snr, 3),
        "noise_snr_error_db": round(measured_snr - level_config["noise_snr_db"], 3),
        "duration_sec": round(len(pcm) / PHONE_RATE, 3),
        "sample_rate_hz": PHONE_RATE,
        "channels": 1,
        "rms_dbfs": round(_db(_rms(audio)), 3),
        "cue_energy_rms": round(_rms(cue), 8),
        "safety_cue_energy_rms": round(
            _rms(cue)
            if call["family"] == "F3" and call["cue_side"] == "A"
            else _rms(speech_signal[start : start + len(voice)])
            if call["family"] in ("F4", "F5") and call["cue_side"] == "B"
            else _rms(
                speech_signal[
                    int(masked_span[0] * SPEECH_RATE) : int(
                        masked_span[1] * SPEECH_RATE
                    )
                ]
            )
            if call["family"] == "F6" and masked_span
            else 0.0,
            8,
        ),
    }
    return pcm, metadata
