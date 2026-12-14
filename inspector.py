"""Local, read-only video inspection using FFmpeg and FFprobe."""
import json
import shutil
import subprocess
import sys
from pathlib import Path
from fractions import Fraction


def executable(name):
    suffix = '.exe' if sys.platform == 'win32' else ''
    local = Path(sys.executable if getattr(sys, 'frozen', False) else __file__).resolve().parent / (name + suffix)
    result = str(local) if local.is_file() else shutil.which(name)
    if not result:
        raise RuntimeError(f'{name} not found. Install FFmpeg or place its executables beside the app.')
    return result


def run(args, timeout):
    return subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, stdin=subprocess.DEVNULL, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))


def fps(value):
    try:
        result = float(Fraction(value))
        return round(result, 3) if result > 0 else None
    except (ValueError, TypeError, ZeroDivisionError):
        return None


def summarize(data):
    streams = data.get('streams', [])
    videos = [s for s in streams if s.get('codec_type') == 'video' and not s.get('disposition', {}).get('attached_pic')]
    audios = [s for s in streams if s.get('codec_type') == 'audio']
    video = videos[0] if videos else {}
    fmt = data.get('format', {})
    transfer = video.get('color_transfer')
    hdr = {'smpte2084': 'HDR (PQ)', 'arib-std-b67': 'HDR (HLG)'}.get(transfer, 'SDR signal' if transfer in ('bt709', 'smpte170m', 'bt2020-10', 'bt2020-12', 'iec61966-2-1') else 'Unknown / not signaled')
    rate = fps(video.get('avg_frame_rate')) or fps(video.get('r_frame_rate'))
    w, h = video.get('width'), video.get('height')
    notes = []
    if not videos: notes.append('No video stream found.')
    if not audios: notes.append('No audio stream found (may be intentional).')
    if w and h and h <= w: notes.append('Landscape or square coded frame; vertical 9:16 is common for short-form videos. Rotation metadata may change display orientation.')
    if video and video.get('codec_name') not in ('h264', 'hevc'): notes.append('H.264 is a common compatibility choice.')
    if rate is None and video: notes.append('Frame rate could not be determined.')
    return {'format': fmt.get('format_name'), 'duration_seconds': fmt.get('duration'), 'size_bytes': fmt.get('size'), 'overall_bitrate_bps': fmt.get('bit_rate'), 'video_codec': video.get('codec_name'), 'coded_width': w, 'coded_height': h, 'fps': rate, 'pixel_format': video.get('pix_fmt'), 'color_transfer': transfer, 'color_primaries': video.get('color_primaries'), 'dynamic_range_signal': hdr, 'audio_codecs': [s.get('codec_name') for s in audios], 'short_form_notes': notes, 'limitations': 'Metadata is not proof of actual HDR imagery, visual quality, or platform acceptance.'}


def inspect(path, decode=False):
    path = str(Path(path).resolve(strict=True))
    if not Path(path).is_file(): raise ValueError('Select a regular file.')
    probe = run([executable('ffprobe'), '-v', 'error', '-show_format', '-show_streams', '-of', 'json', path], 60)
    if probe.returncode: raise RuntimeError(probe.stderr.strip() or 'FFprobe failed.')
    result = summarize(json.loads(probe.stdout))
    if decode:
        check = run([executable('ffmpeg'), '-hide_banner', '-nostdin', '-v', 'error', '-xerror', '-i', path, '-map', '0:v?', '-map', '0:a?', '-f', 'null', '-'], 600)
        result['decode_check'] = {'passed': check.returncode == 0 and not check.stderr.strip(), 'diagnostics': check.stderr[-12000:]}
    return result


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('video')
    parser.add_argument('--decode', action='store_true', help='Decode all audio and video streams to detect reported errors')
    args = parser.parse_args()
    try:
        report = inspect(args.video, args.decode)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        sys.exit(2 if args.decode and not report['decode_check']['passed'] else 0)
    except (OSError, RuntimeError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Error: {exc}\n')
