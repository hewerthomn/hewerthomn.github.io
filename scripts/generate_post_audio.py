#!/usr/bin/env python3
"""Generate local Kokoro narration for published Hugo post bundles."""

from __future__ import annotations

import argparse
import html
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


MODEL_DEFAULT = "mlx-community/Kokoro-82M-bf16"
LANGUAGE_SETTINGS = {
    "pt-BR": {"lang_code": "p", "voice": "pm_alex"},
    "en-US": {"lang_code": "a", "voice": "am_adam"},
}


@dataclass(frozen=True)
class Job:
    bundle: str
    language: str
    path: Path
    title: str
    body: str


def read_document(path: Path) -> tuple[str, str, str, str, bool]:
    raw = path.read_text(encoding="utf-8-sig")
    match = re.match(
        r"\A---[ \t]*\r?\n(.*?)\r?\n-{3,}[ \t]*(?:\r?\n|$)",
        raw,
        flags=re.DOTALL,
    )
    if not match:
        raise ValueError(f"{path}: Hugo YAML front matter was not found")

    front_matter = match.group(1)
    body = raw[match.end() :]
    title_match = re.search(r"(?m)^title:\s*(.*?)\s*$", front_matter)
    title = title_match.group(1).strip().strip("\"'") if title_match else path.parent.name
    slug_match = re.search(r"(?m)^slug:\s*[\"']?([^\"'\s#]+)", front_matter)
    slug = slug_match.group(1) if slug_match else ""
    is_draft = bool(
        re.search(
            r"(?im)^draft:\s*(?:true|yes|on)\s*(?:#.*)?$",
            front_matter,
        )
    )
    return front_matter, body, title, slug, is_draft


def markdown_to_speech(markdown: str) -> str:
    text = re.sub(r"(?s)<!--.*?-->", " ", markdown)
    text = re.sub(r"(?is)<(script|style)\b[^>]*>.*?</\1\s*>", " ", text)
    fence = chr(96) * 3
    text = re.sub(r"(?s)" + re.escape(fence) + r".*?" + re.escape(fence), " ", text)
    text = re.sub(r"(?s)~~~.*?~~~", " ", text)
    text = re.sub(r"(?m)^\s*\[[^\]]+\]:\s+\S+.*$", " ", text)
    # Markdown tables often contain long numeric/code values that phonemizers expand excessively.
    text = "\n".join(line for line in text.splitlines() if line.count("|") < 2)
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\[[^\]]*\]", r"\1", text)
    text = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", text)
    text = re.sub(r"(?m)^\s*(?:[-+*]|\d+[.)])\s+", "", text)
    text = re.sub(r"(?m)^\s*>\s?", "", text)
    text = re.sub(r"(?m)^\s*\|?[\s:|+-]+\|?\s*$", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = text.replace(chr(96), "")
    text = re.sub(r"(?<!\w)[*_]{1,3}|[*_]{1,3}(?!\w)", "", text)
    text = text.replace("|", ". ")
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def split_chunks(text: str, max_chars: int) -> list[str]:
    chunks: list[str] = []
    current = ""

    def add_piece(piece: str) -> None:
        nonlocal current
        piece = piece.strip()
        if not piece:
            return
        if current and len(current) + 1 + len(piece) <= max_chars:
            current += " " + piece
        else:
            if current:
                chunks.append(current)
            current = piece

    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = re.sub(r"\s+", " ", paragraph).strip()
        if not paragraph:
            continue
        for sentence in re.split(r"(?<=[.!?…])\s+", paragraph):
            sentence = sentence.strip()
            if not sentence:
                continue
            if len(sentence) <= max_chars:
                add_piece(sentence)
                continue

            piece = ""
            for word in sentence.split():
                if len(word) > max_chars:
                    if piece:
                        add_piece(piece)
                        piece = ""
                    for start in range(0, len(word), max_chars):
                        add_piece(word[start : start + max_chars])
                elif piece and len(piece) + 1 + len(word) > max_chars:
                    add_piece(piece)
                    piece = word
                else:
                    piece = f"{piece} {word}".strip()
            if piece:
                add_piece(piece)

    if current:
        chunks.append(current)
    return chunks


def discover_jobs(
    posts_dir: Path,
    languages: set[str],
    selected_bundles: set[str] | None,
    include_drafts: bool,
) -> list[Job]:
    jobs: list[Job] = []
    for source in sorted(posts_dir.glob("*/index.md")):
        bundle = source.parent.name
        try:
            _, body, title, slug, draft = read_document(source)
        except (OSError, ValueError) as error:
            print(f"Skipping {source}: {error}", file=sys.stderr)
            continue
        if selected_bundles and bundle not in selected_bundles and slug not in selected_bundles:
            continue

        if include_drafts or not draft:
            if "pt-BR" in languages:
                cleaned = markdown_to_speech(body)
                if cleaned:
                    jobs.append(Job(bundle, "pt-BR", source, title, cleaned))

        english_source = source.with_name("index.en.md")
        if "en-US" in languages and english_source.is_file():
            try:
                _, english_body, english_title, english_slug, english_draft = read_document(
                    english_source
                )
            except (OSError, ValueError) as error:
                print(f"Skipping {english_source}: {error}", file=sys.stderr)
                continue
            if selected_bundles and bundle not in selected_bundles and english_slug not in selected_bundles:
                continue
            if include_drafts or not english_draft:
                cleaned = markdown_to_speech(english_body)
                if cleaned:
                    jobs.append(Job(bundle, "en-US", english_source, english_title, cleaned))
    return jobs


def generate_wav(model, job: Job, chunks: list[str], output: Path, speed: float) -> int:
    import numpy as np
    import soundfile as sf

    settings = LANGUAGE_SETTINGS[job.language]
    audio_parts = []
    sample_rate = 24000
    silence = np.zeros(int(sample_rate * 0.28), dtype=np.float32)

    for chunk_number, chunk in enumerate(chunks, start=1):
        print(
            f"    trecho {chunk_number}/{len(chunks)} ({len(chunk)} caracteres)",
            flush=True,
        )
        results = model.generate(
            text=chunk,
            voice=settings["voice"],
            speed=speed,
            lang_code=settings["lang_code"],
        )
        for result in results:
            audio = np.asarray(result.audio, dtype=np.float32).squeeze()
            if audio.ndim != 1 or audio.size == 0:
                raise RuntimeError(f"Unexpected audio shape from Kokoro: {audio.shape}")
            result_rate = int(getattr(result, "sample_rate", sample_rate) or sample_rate)
            if result_rate != sample_rate:
                if audio_parts:
                    raise RuntimeError(
                        f"Kokoro changed sample rate from {sample_rate} to {result_rate}"
                    )
                sample_rate = result_rate
                silence = np.zeros(int(sample_rate * 0.28), dtype=np.float32)
            audio_parts.append(audio)
            audio_parts.append(silence)

    if not audio_parts:
        raise RuntimeError(f"Kokoro returned no audio for {job.path}")

    audio_parts.pop()
    sf.write(output, np.concatenate(audio_parts), sample_rate, subtype="PCM_16")
    return sample_rate


def display_path(path: Path, repo_root: Path) -> str:
    try:
        return str(path.relative_to(repo_root))
    except ValueError:
        return str(path)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(
        description=(
            "Generate resumable local Kokoro MP3 narration for Hugo post bundles. "
            "Portuguese is generated for each published index.md; English is generated "
            "only when index.en.md exists."
        )
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Process every eligible post bundle (the default when no --slug is provided).",
    )
    parser.add_argument(
        "--slug",
        action="append",
        default=[],
        help="Limit to a bundle folder or Hugo slug; may be repeated.",
    )
    parser.add_argument(
        "--lang",
        choices=sorted(LANGUAGE_SETTINGS),
        action="append",
        help="Limit to one language; may be repeated. Default: both available languages.",
    )
    parser.add_argument(
        "--include-drafts",
        action="store_true",
        help="Include posts with draft: true (excluded by default).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate tracks even when their MP3 already exists.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="List the tracks that would be generated without loading Kokoro.",
    )
    parser.add_argument("--model", default=MODEL_DEFAULT, help="Hugging Face MLX model ID.")
    parser.add_argument("--speed", type=float, default=1.0, help="Kokoro speech speed.")
    parser.add_argument(
        "--max-chars",
        type=int,
        default=300,
        help="Maximum characters in each text chunk (default: 300).",
    )
    parser.add_argument(
        "--bitrate",
        default="96k",
        help="MP3 bitrate passed to ffmpeg (default: 96k).",
    )
    parser.add_argument(
        "--posts-dir",
        type=Path,
        default=repo_root / "content" / "posts",
        help="Hugo posts directory.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=repo_root / "static" / "audio" / "posts",
        help="Audio output directory.",
    )
    args = parser.parse_args()

    if args.max_chars < 100:
        parser.error("--max-chars must be at least 100")
    if args.speed <= 0:
        parser.error("--speed must be greater than zero")

    languages = set(args.lang or LANGUAGE_SETTINGS)
    selected_bundles = set(args.slug) or None
    jobs = discover_jobs(
        args.posts_dir.resolve(),
        languages,
        selected_bundles,
        args.include_drafts,
    )
    pending: list[tuple[Job, list[str], Path]] = []
    for job in jobs:
        chunks = split_chunks(job.body, args.max_chars)
        destination = args.output_dir.resolve() / job.bundle / f"{job.language}.mp3"
        if destination.is_file() and destination.stat().st_size > 0 and not args.force:
            print(f"Pulado (já existe): {display_path(destination, repo_root)}")
            continue
        pending.append((job, chunks, destination))

    print(f"Faixas elegíveis: {len(jobs)}; pendentes: {len(pending)}")
    for job, chunks, destination in pending:
        print(
            f"  {job.bundle} [{job.language}]: {len(chunks)} trechos -> "
            f"{display_path(destination, repo_root)}"
        )

    if args.dry_run or not pending:
        return 0

    if platform.system() != "Darwin" or platform.machine() not in {"arm64", "aarch64"}:
        print(
            "Kokoro MLX requires macOS on Apple Silicon. "
            "Run this script with the Python interpreter from your MLX-Audio uv tool.",
            file=sys.stderr,
        )
        return 2

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("ffmpeg was not found. Install it with: brew install ffmpeg", file=sys.stderr)
        return 2

    try:
        from mlx_audio.tts.utils import load_model
    except ImportError as error:
        print(
            "Could not import MLX-Audio. Run this script with the Python interpreter "
            "from the mlx-audio uv tool.",
            file=sys.stderr,
        )
        print(f"Details: {error}", file=sys.stderr)
        return 2

    print(f"Carregando modelo {args.model}...")
    model = load_model(args.model)

    for index, (job, chunks, destination) in enumerate(pending, start=1):
        print(
            f"[{index}/{len(pending)}] {job.bundle} [{job.language}] "
            f"— voz {LANGUAGE_SETTINGS[job.language]['voice']}",
            flush=True,
        )
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="hugo-kokoro-") as temporary_dir:
            wav_path = Path(temporary_dir) / "narration.wav"
            sample_rate = generate_wav(model, job, chunks, wav_path, args.speed)
            partial_mp3 = destination.with_name(destination.stem + ".partial.mp3")
            try:
                subprocess.run(
                    [
                        ffmpeg,
                        "-y",
                        "-hide_banner",
                        "-loglevel",
                        "error",
                        "-i",
                        str(wav_path),
                        "-codec:a",
                        "libmp3lame",
                        "-b:a",
                        args.bitrate,
                        "-ar",
                        str(sample_rate),
                        "-ac",
                        "1",
                        "-metadata",
                        f"title={job.title}",
                        "-metadata",
                        f"language={job.language}",
                        str(partial_mp3),
                    ],
                    check=True,
                    capture_output=True,
                    text=True,
                )
                if not partial_mp3.is_file() or partial_mp3.stat().st_size == 0:
                    raise RuntimeError("ffmpeg did not create a non-empty MP3")
                os.replace(partial_mp3, destination)
            except (subprocess.CalledProcessError, RuntimeError) as error:
                partial_mp3.unlink(missing_ok=True)
                details = getattr(error, "stderr", "") or str(error)
                print(f"ffmpeg failed for {job.path}:\n{details}", file=sys.stderr)
                return 1

        print(
            f"  Salvo: {display_path(destination, repo_root)} "
            f"({destination.stat().st_size / 1024 / 1024:.1f} MiB)",
            flush=True,
        )

    print("Geração concluída. As faixas existentes serão preservadas na próxima execução.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
