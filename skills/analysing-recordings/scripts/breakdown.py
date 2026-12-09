#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "mlx-speech @ git+https://github.com/appautomaton/mlx-speech@149e9db7204f7b98e1d4b744605c55e4c92adb0e ; sys_platform == 'darwin' and platform_machine == 'arm64'",
#     "huggingface-hub>=1.8,<2",
#     "numpy",
# ]
# ///
"""Break a recording into the moments worth looking at: stills, contact sheets and what was said."""

from __future__ import annotations

import argparse
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

APPLE_SILICON = sys.platform == "darwin" and platform.machine() == "arm64"
SPEECH_MODELS = Path.home() / ".local/share/speech-models"

MLX_REPO = "appautomaton/cohere-asr-mlx"
MLX_REVISION = "7b94c61ed284f07c24deaeec175698a441e5076c"
MLX_DIR = SPEECH_MODELS / "cohere-asr-mlx"
MLX_WEIGHTS = MLX_DIR / "mlx-int8"

GGUF_REPO = "handy-computer/cohere-transcribe-2.0-gguf"
GGUF_REVISION = "c5ee570b152bafdede71a08da15a10526d889209"
GGUF_FILE = "cohere-transcribe-2.0-Q8_0.gguf"
GGUF_DIR = SPEECH_MODELS / "cohere-transcribe-2.0"
TRANSCRIBE_CLI = "transcribe-cli"

INSTALL = ("brew install ffmpeg uv" if APPLE_SILICON else
           "install ffmpeg and uv, then build https://github.com/handy-computer/transcribe.cpp "
           "(cmake -B build && cmake --build build --target transcribe-cli) "
           "and put build/bin/transcribe-cli on PATH")

Transcriber = Callable[[np.ndarray, str], str]

SAMPLE_RATE = 16000
FRAME_SECONDS = 0.1
PAUSE_FRAMES = 5
SPEECH_ABOVE_FLOOR = 0.3
SILENT_SPREAD_DB = 4.0
SILENT_PEAK_DB = -60.0
LONGEST_PIECE_SECONDS = 28.0
MIN_SPEECH_SECONDS = 0.4
JOIN_GAP_SECONDS = 2.0
SENTENCE_END = re.compile(r"(?<=[.!?…])\s+")

SPREAD_FRAMES = 40
SPREAD_MIN_STEP, SPREAD_MAX_STEP = 0.2, 5.0
FIT_WITHIN_2000_PX = ("scale='if(gte(iw,ih),min(2000,iw),-2)':'if(gte(iw,ih),-2,min(2000,ih))'"
               ":flags=lanczos")
SHEET_COLUMNS, SHEET_ROWS, SHEET_TILE_WIDTH = 4, 3, 496

Span = tuple[float, float]
Segment = tuple[float, float, str]


def die(message: str) -> None:
    print(f"breakdown: {message}", file=sys.stderr)
    raise SystemExit(2)


def run(command: list[str]) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(command, check=False, capture_output=True, text=True)
    except FileNotFoundError:
        die(f"{command[0]} is not installed — {INSTALL}")


def seconds(text: str) -> float:
    total = 0.0
    for part in text.split(":"):
        total = total * 60 + float(part)
    return total


def clock(t: float) -> str:
    return f"{int(t // 60)}:{t % 60:04.1f}"


def probe(recording: Path) -> dict:
    done = run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration:stream=codec_type,width,height", "-of", "csv=p=0",
                str(recording)])
    if done.returncode != 0:
        die(f"ffprobe cannot read it: {done.stderr.strip()}")
    info = {"duration": 0.0, "video": False, "audio": False, "size": "no picture"}
    for line in done.stdout.split():
        fields = line.split(",")
        if fields[0] == "video":
            info["video"], info["size"] = True, f"{fields[1]}x{fields[2]}"
        elif fields[0] == "audio":
            info["audio"] = True
        elif fields[0]:
            info["duration"] = float(fields[0])
    return info


def frame_levels(audio: np.ndarray) -> np.ndarray:
    size = int(FRAME_SECONDS * SAMPLE_RATE)
    frames = audio[:len(audio) // size * size].reshape(-1, size)
    return 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)


def speech_spans(levels: np.ndarray, start: float, end: float) -> list[Span]:
    window = levels[int(start / FRAME_SECONDS):int(end / FRAME_SECONDS)]
    floor, loud = np.percentile(window, 10), np.percentile(window, 90)
    if loud - floor < SILENT_SPREAD_DB or window.max() < SILENT_PEAK_DB:
        return []
    voiced = window > floor + (loud - floor) * SPEECH_ABOVE_FLOOR
    spans, first, quiet = [], None, 0
    for index, on in enumerate(np.append(voiced, [False] * PAUSE_FRAMES)):
        if on:
            first = index if first is None else first
            quiet = 0
        elif first is not None:
            quiet += 1
            if quiet == PAUSE_FRAMES:
                spans.append((start + first * FRAME_SECONDS,
                              start + (index - quiet + 1) * FRAME_SECONDS))
                first = None
    return [(a, min(b, end)) for a, b in spans if b - a >= MIN_SPEECH_SECONDS]


def pieces(spans: list[Span], levels: np.ndarray) -> list[Span]:
    out: list[Span] = []
    for a, b in spans:
        while b - a > LONGEST_PIECE_SECONDS:
            lo = int((a + LONGEST_PIECE_SECONDS / 2) / FRAME_SECONDS)
            hi = int((a + LONGEST_PIECE_SECONDS) / FRAME_SECONDS)
            cut = (lo + int(np.argmin(levels[lo:hi]))) * FRAME_SECONDS
            out.append((a, cut))
            a = cut
        if out and b - out[-1][0] <= LONGEST_PIECE_SECONDS and a - out[-1][1] < JOIN_GAP_SECONDS:
            out[-1] = (out[-1][0], b)
        else:
            out.append((a, b))
    return out


def sentences(a: float, b: float, text: str) -> list[Segment]:
    parts = [part for part in SENTENCE_END.split(text.strip()) if part]
    total = sum(len(part) for part in parts)
    segments, cursor = [], a
    for part in parts:
        until = cursor + (b - a) * len(part) / total
        segments.append((cursor, until, part))
        cursor = until
    return segments


def mlx_transcriber() -> Transcriber:
    from huggingface_hub import snapshot_download
    from mlx_speech.generation import CohereAsrModel

    if not (MLX_WEIGHTS / "model.safetensors").is_file():
        print(f"breakdown: downloading {MLX_REPO} (2.4 GB) once into {MLX_DIR}", file=sys.stderr)
        snapshot_download(MLX_REPO, revision=MLX_REVISION, local_dir=MLX_DIR)
    model = CohereAsrModel.from_path(MLX_WEIGHTS)
    return lambda cut, language: model.transcribe(
        cut, sample_rate=SAMPLE_RATE, language=language).text


def gguf_transcriber() -> Transcriber:
    from huggingface_hub import hf_hub_download

    cli = shutil.which(TRANSCRIBE_CLI)
    if cli is None:
        die(f"{TRANSCRIBE_CLI} is not installed — {INSTALL}")
    weights = GGUF_DIR / GGUF_FILE
    if not weights.is_file():
        print(f"breakdown: downloading {GGUF_REPO} (2.4 GB) once into {GGUF_DIR}", file=sys.stderr)
        hf_hub_download(GGUF_REPO, GGUF_FILE, revision=GGUF_REVISION, local_dir=GGUF_DIR)

    def transcribe_cut(cut: np.ndarray, language: str) -> str:
        with tempfile.TemporaryDirectory() as scratch:
            audio, text = Path(scratch) / "cut.wav", Path(scratch) / "cut.txt"
            with wave.open(str(audio), "wb") as out:
                out.setnchannels(1)
                out.setsampwidth(2)
                out.setframerate(SAMPLE_RATE)
                out.writeframes((np.clip(cut, -1, 1) * 32767).astype("<i2").tobytes())
            done = run([cli, "-q", "-m", str(weights), "-l", language, "--timestamps", "none",
                        "-o", str(text), str(audio)])
            if done.returncode != 0:
                die(f"{TRANSCRIBE_CLI} failed: {done.stderr.strip()}")
            return text.read_text(encoding="utf-8")

    return transcribe_cut


def speech_model() -> Transcriber:
    return mlx_transcriber() if APPLE_SILICON else gguf_transcriber()


def transcribe(recording: Path, start: float, end: float,
               language: str) -> tuple[list[Segment], str]:
    done = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(recording),
                           "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "-"],
                          check=False, capture_output=True)
    if done.returncode != 0:
        die(f"ffmpeg cannot extract the audio: {done.stderr.decode().strip()}")
    audio = np.frombuffer(done.stdout, dtype=np.float32)
    levels = frame_levels(audio)
    spans = pieces(speech_spans(levels, start, end), levels)
    if not spans:
        return [], "none — the track is silent"

    model = speech_model()
    segments: list[Segment] = []
    for a, b in spans:
        cut = audio[int(max(0.0, a - 0.2) * SAMPLE_RATE):int((b + 0.2) * SAMPLE_RATE)]
        text = model(cut, language).strip()
        if text:
            segments += sentences(a, b, text)
    spoken = sum(b - a for a, b in spans)
    return segments, f"{len(segments)} sentences over {spoken:.0f} s, language {language}"


def grab(recording: Path, frames: Path, times: list[float]) -> list[tuple[float, str]]:
    def one(t: float) -> tuple[float, str] | None:
        for at in (t, t - 0.5, t - 1.0, t - 2.0):
            at = max(0.0, at)
            name = f"t{at:08.2f}s.png"
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{at:.3f}",
                 "-i", str(recording), "-frames:v", "1", "-vf", FIT_WITHIN_2000_PX, str(frames / name)])
            if (frames / name).exists():
                return t, name
        return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        return [hit for hit in pool.map(one, times) if hit]


def moments(segments: list[Segment], start: float, end: float) -> list[tuple[float, str]]:
    said = [((a + b) / 2, text) for a, b, text in segments]
    step = min(SPREAD_MAX_STEP, max(SPREAD_MIN_STEP, (end - start) / SPREAD_FRAMES))
    spread, t = [], start
    while t < end:
        if all(abs(t - at) > step / 2 for at, _ in said):
            spread.append((t, ""))
        t += step
    return sorted(said + spread)


def sheets(out: Path, stills: list[tuple[float, str]]) -> list[tuple[str, list[float]]]:
    folder = out / "sheets"
    folder.mkdir()
    per_sheet = SHEET_COLUMNS * SHEET_ROWS
    made = []
    for index in range(0, len(stills), per_sheet):
        batch = stills[index:index + per_sheet]
        listing = out / "sheet.txt"
        listing.write_text("".join(
            f"file '{out / 'frames' / name}'\nduration 1\n" for _, name in batch))
        name = f"sheet-{index // per_sheet + 1:02d}.png"
        done = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
                    "-safe", "0", "-i", str(listing), "-vf",
                    f"scale={SHEET_TILE_WIDTH}:-2,tile={SHEET_COLUMNS}x{SHEET_ROWS}:padding=4:margin=2",
                    "-frames:v", "1", str(folder / name)])
        listing.unlink()
        if done.returncode == 0:
            made.append((name, [t for t, _ in batch]))
    return made


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--from", dest="start", type=seconds, default=0.0, metavar="M:SS",
                        help="read only from this moment")
    parser.add_argument("--to", dest="end", type=seconds, metavar="M:SS",
                        help="read only up to this moment")
    parser.add_argument("--language", default="fr", metavar="CODE",
                        help="the language spoken, as an ISO 639-1 code (default fr)")
    args = parser.parse_args()

    recording = args.recording.expanduser().resolve()
    if not recording.is_file():
        die(f"not a file: {recording}")
    info = probe(recording)
    if not info["video"] and not info["audio"]:
        die("the file carries neither picture nor sound")
    start = args.start
    end = min(args.end or info["duration"], info["duration"])
    if end <= start:
        die(f"nothing between {clock(start)} and {clock(end)}; the recording lasts {clock(info['duration'])}")

    tag = hashlib.sha1(f"{recording}{start}{end}".encode()).hexdigest()[:8]
    slug = re.sub(r"[^A-Za-z0-9]+", "-", recording.stem).strip("-")
    out = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "recordings" / f"{slug}-{tag}"
    shutil.rmtree(out, ignore_errors=True)
    (out / "frames").mkdir(parents=True)

    segments, speech = (transcribe(recording, start, end, args.language)
                        if info["audio"] else ([], "none — the file has no sound"))
    rows = moments(segments, start, end)
    stills = grab(recording, out / "frames", [t for t, _ in rows]) if info["video"] else []
    names = dict(stills)
    made = sheets(out, stills) if stills else []

    lines = [
        f"# {recording.name}\n",
        f"- source: `{recording}`",
        f"- read: {clock(start)} to {clock(end)} of {clock(info['duration'])}, {info['size']}",
        f"- speech: {speech}",
        f"- stills: {len(stills)}, each under `{out}/frames/`\n",
        "| time | still | said |",
        "| --- | --- | --- |",
    ]
    lines += [f"| {clock(t)} | {'`' + names[t] + '`' if t in names else ''} | {text.replace('|', '/')} |"
              for t, text in rows]
    if made:
        lines += ["", "## Sheets", "",
                  f"Every still in order, left to right then top to bottom, under `{out}/sheets/`.", ""]
        lines += [f"- `{name}`: {' · '.join(clock(t) for t in times)}" for name, times in made]
    manifest = out / "MANIFEST.md"
    manifest.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"speech   : {speech}")
    print(f"stills   : {len(stills)} on {len(made)} sheets")
    print(f"manifest : {manifest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
