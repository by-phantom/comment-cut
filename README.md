# CommentCut

Overlay funny comments on videos automatically. Give it a video URL and a comment screenshot — it outputs a ready-to-post clip.

Works with TikTok, Instagram, Facebook, YouTube — anything.

---

## Demo

> Drop a GIF here showing input → output

---

## How it works

1. See a funny comment on any video
2. Screenshot it
3. Run CommentCut with the video link + screenshot
4. Get a finished video with the comment overlaid

---

## Install

```bash
pip install Pillow yt-dlp
```

You also need [ffmpeg](https://ffmpeg.org/download.html) installed on your system.

```bash
git clone https://github.com/phantom-labs/comment-cut
cd comment-cut
```

---

## Usage

```bash
python commentcut.py --video "https://www.tiktok.com/..." --comment screenshot.png
```

Output is saved as `output.mp4`.

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--video` | required | Video URL or local file path |
| `--comment` | required | Comment screenshot (PNG or JPG) |
| `--output` | `output.mp4` | Output filename |
| `--position` | `0.75` | How far down the comment sits (0.0 = top, 1.0 = bottom) |
| `--margin` | `0.05` | Left/right margin as fraction of video width |

---

## Examples

```bash
# Facebook reel
python commentcut.py --video "https://facebook.com/reel/..." --comment comment.png

# Local video file
python commentcut.py --video myvideo.mp4 --comment comment.png

# Adjust position
python commentcut.py --video "https://..." --comment comment.png --position 0.8
```

---

## Part of Phantom Labs

A collection of free tools for creators.  
[github.com/phantom-labs](https://github.com/phantom-labs)
