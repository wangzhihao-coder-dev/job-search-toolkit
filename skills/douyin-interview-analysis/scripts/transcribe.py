"""视频 -> 16k 单声道 wav -> faster-whisper 中文逐字稿

用法: python transcribe.py <视频.mp4> [--model small|medium] [--out 目录]
依赖: pip install faster-whisper imageio-ffmpeg
（系统 PATH 有 ffmpeg 就用系统的，否则用 imageio-ffmpeg 自带的；首次运行会下载模型）
输出: <视频名>_transcript.txt，每行 "[mm:ss] 文本"
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path


def find_ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        sys.exit("没有 ffmpeg：pip install imageio-ffmpeg，或 winget install Gyan.FFmpeg")
    return imageio_ffmpeg.get_ffmpeg_exe()


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--model", default="medium")
    ap.add_argument("--out", help="输出目录，默认与视频相同")
    ap.add_argument("--prompt", default="以下是普通话的技术面试对话，使用简体中文和标点。",
                    help="引导简体、标点和术语的提示")
    a = ap.parse_args()
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("缺少依赖：pip install faster-whisper imageio-ffmpeg")
    video = Path(a.video)
    if not video.is_file():
        sys.exit(f"找不到文件: {video}")
    out = Path(a.out) if a.out else video.parent
    out.mkdir(parents=True, exist_ok=True)
    dest = out / f"{video.stem}_transcript.txt"
    t0 = time.time()
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "audio.wav"
        r = subprocess.run([find_ffmpeg(), "-v", "error", "-y", "-i", str(video), "-vn",
                            "-ac", "1", "-ar", "16000", str(wav)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode:
            sys.exit(f"ffmpeg 失败: {r.stderr}")
        # 直接传数组：faster-whisper 1.2.1 自带的解码与 PyAV 19 不兼容（metadata_errors）
        import numpy as np
        with wave.open(str(wav), "rb") as w:
            audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        model = WhisperModel(a.model, device="cpu", compute_type="int8")
        segments, info = model.transcribe(
            audio, language="zh", vad_filter=True, beam_size=5,
            initial_prompt=a.prompt, condition_on_previous_text=False)
        lines = []
        for seg in segments:
            m, s = divmod(int(seg.start), 60)
            lines.append(f"[{m:02d}:{s:02d}] {seg.text.strip()}")
            print(lines[-1], flush=True)
    dest.write_text("\n".join(lines) + "\n", "utf-8")
    print(f"音频 {info.duration:.0f}s，{len(lines)} 行，用时 {time.time() - t0:.0f}s -> {dest.resolve()}",
          file=sys.stderr)


if __name__ == "__main__":
    main()
