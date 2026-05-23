#!/usr/bin/env python3
"""CommentCut — overlay comment screenshots on videos."""

import argparse
import subprocess
import sys
import os
import json
import tempfile
from pathlib import Path
from PIL import Image


COMMON_PATHS = {
    'ffmpeg':  [r'C:\FFmpeg\bin\ffmpeg.exe',  r'C:\ffmpeg\bin\ffmpeg.exe'],
    'ffprobe': [r'C:\FFmpeg\bin\ffprobe.exe', r'C:\ffmpeg\bin\ffprobe.exe'],
    'yt-dlp':  [],
}

def find_tool(name):
    """Return the executable path for a tool, checking common locations if not in PATH."""
    import shutil
    found = shutil.which(name)
    if found:
        return found
    for p in COMMON_PATHS.get(name, []):
        if Path(p).exists():
            return p
    return None

TOOLS = {}

def check_deps():
    for tool in ['yt-dlp', 'ffmpeg', 'ffprobe']:
        path = find_tool(tool)
        if not path:
            print(f"ERROR: '{tool}' not found. Install it and try again.")
            sys.exit(1)
        TOOLS[tool] = path


def download_video(url, out_path):
    print("  Downloading video...")
    r = subprocess.run([
        TOOLS['yt-dlp'],
        '--format', 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        '--merge-output-format', 'mp4',
        '-o', str(out_path),
        url
    ])
    if r.returncode != 0:
        print("ERROR: Download failed.")
        sys.exit(1)


def get_video_size(video_path):
    r = subprocess.run(
        [TOOLS['ffprobe'], '-v', 'quiet', '-print_format', 'json', '-show_streams', str(video_path)],
        capture_output=True, text=True
    )
    data = json.loads(r.stdout)
    for s in data['streams']:
        if s['codec_type'] == 'video':
            return int(s['width']), int(s['height'])
    raise ValueError("No video stream found")


def prepare_comment(comment_path, video_w, margin_frac, tmpdir):
    margin_px = int(video_w * margin_frac)
    target_w   = video_w - 2 * margin_px

    img    = Image.open(comment_path).convert('RGBA')
    scale  = target_w / img.width
    target_h = int(img.height * scale)
    img    = img.resize((target_w, target_h), Image.LANCZOS)

    out = Path(tmpdir) / 'comment.png'
    img.save(str(out), 'PNG')
    return str(out), margin_px, target_w, target_h


def render(video_path, comment_img, margin_px, comment_h, output_path, y_frac):
    vw, vh = get_video_size(video_path)
    y = int(vh * y_frac)

    # Push up if comment bleeds below the frame
    if y + comment_h > vh:
        y = vh - comment_h - 20

    print(f"  Video: {vw}x{vh} | Comment at y={y}px | margin={margin_px}px each side")
    print("  Rendering...")

    r = subprocess.run([
        TOOLS['ffmpeg'], '-y',
        '-i', str(video_path),
        '-i', comment_img,
        '-filter_complex', f'[0:v][1:v]overlay={margin_px}:{y}',
        '-c:a', 'copy',
        str(output_path)
    ], capture_output=True, text=True)

    if r.returncode != 0:
        print("ERROR: ffmpeg failed:")
        print(r.stderr[-3000:])
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description='CommentCut — overlay comments on videos')
    ap.add_argument('--video',    required=True,  help='Video URL or local file path')
    ap.add_argument('--comment',  required=True,  help='Comment screenshot path')
    ap.add_argument('--output',   default='output.mp4', help='Output file (default: output.mp4)')
    ap.add_argument('--margin',   type=float, default=0.05,  help='Left/right margin as fraction of width (default: 0.05)')
    ap.add_argument('--position', type=float, default=0.75,  help='Top of comment as fraction from top (default: 0.75)')
    args = ap.parse_args()

    print("CommentCut")
    print("=" * 40)

    check_deps()

    with tempfile.TemporaryDirectory() as tmpdir:
        is_url = args.video.startswith('http://') or args.video.startswith('https://')

        if is_url:
            video_path = Path(tmpdir) / 'video.mp4'
            download_video(args.video, video_path)
        else:
            video_path = Path(args.video)
            if not video_path.exists():
                print(f"ERROR: File not found: {args.video}")
                sys.exit(1)

        vw, _ = get_video_size(str(video_path))
        comment_img, margin_px, cw, ch = prepare_comment(args.comment, vw, args.margin, tmpdir)

        render(str(video_path), comment_img, margin_px, ch, args.output, args.position)

    print(f"\nDone! Saved to: {os.path.abspath(args.output)}")


if __name__ == '__main__':
    main()
