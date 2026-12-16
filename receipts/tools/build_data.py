"""Receipts data builder. v1 · Dec 16, 2026 · CURRENT

Turns the YouTube caption files (.en-orig.vtt), index.txt and .description files
pulled by yt-dlp into one compact JSON the Receipts app searches.

python3 build_data.py <folder with captions> <out.json>
Runs on Python 3.9 (the Mac's built-in python3).
"""
import html
import json
import os
import re
import sys

TS = re.compile(r"(\d+):(\d{2}):(\d{2})\.(\d{3})\s*-->")
TAG = re.compile(r"<[^>]+>")
BLEEP = re.compile(r"\[\s*_+\s*\]")


def clean(text):
    text = html.unescape(text).replace("\u00a0", " ")
    text = BLEEP.sub("[bleep]", text)
    text = text.replace(">>", " ").replace("[Music]", "").replace("[music]", "")
    return re.sub(r"\s+", " ", text).strip()


def caption_lines(path):
    out, last = [], None
    with open(path, encoding="utf-8") as f:
        blocks = f.read().split("\n\n")
    for block in blocks:
        lines = block.strip().split("\n")
        for i, line in enumerate(lines):
            m = TS.match(line)
            if not m:
                continue
            h, mi, s, _ = m.groups()
            start = int(h) * 3600 + int(mi) * 60 + int(s)
            text = [TAG.sub("", l).strip() for l in lines[i + 1:]]
            text = [t for t in text if t]
            if text and text[-1] != last:
                last = text[-1]
                t = clean(last)
                if t:
                    out.append([start, t])
            break
    return out


def main(folder, out_path):
    videos = []
    with open(os.path.join(folder, "index.txt"), encoding="utf-8") as f:
        rows = [l.rstrip("\n").split("|", 3) for l in f if l.count("|") >= 3]
    seen = set()
    for vid, date, dur, title in rows:
        if vid in seen:
            continue
        seen.add(vid)
        vtt = os.path.join(folder, vid + ".en-orig.vtt")
        desc_path = os.path.join(folder, vid + ".description")
        desc = ""
        if os.path.exists(desc_path):
            with open(desc_path, encoding="utf-8") as f:
                desc = f.read().strip()
        try:
            dur = int(float(dur))
        except ValueError:
            dur = 0
        videos.append({
            "id": vid,
            "d": date,
            "t": html.unescape(title),
            "s": dur,
            "short": dur <= 180,
            "desc": desc,
            "l": caption_lines(vtt) if os.path.exists(vtt) else [],
        })
    videos.sort(key=lambda v: v["d"], reverse=True)
    data = {"v": 1, "built": max(v["d"] for v in videos), "videos": videos}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    lines = sum(len(v["l"]) for v in videos)
    print("%d videos, %d caption lines, %.1f KB" % (len(videos), lines, os.path.getsize(out_path) / 1024))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
