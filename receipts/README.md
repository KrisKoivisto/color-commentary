# Receipts

v1.4 · Dec 17, 2026 · CURRENT

Color Commentary's on-air search. Live at https://receipts.kriskoivisto.com (Netlify site `receipts-kk`).

- **Our show:** searches every caption, title and description from all YouTube videos on @ColorCommentaryPod. Each hit plays the exact moment in a clean player with the date, "X years ago", live captions and stamps (Freezing cold, Aged like milk, Called it).
- **YouTube:** searches all of YouTube (or takes a pasted link) and plays it in the same clean player, no rails or banners.
- **Reels:** add any moment to a reel and play them back to back. `?reel=scoot` opens the Scoot receipts.

Cold-take chips with more than one word search the exact phrase.

`?clip=VIDEOID,start,end` plays one moment once.

Clipper (v1.4): tap Arm clipper once per session (Chrome asks you to pick This tab and Share, one time). After that every Clip button on a search result plays the moment, records the branded stage in real time, saves an MP4 named like "Receipt Nov 10, 2026 on record 1533.mp4" and closes. Clip length is a dropdown (10 to 45 seconds). In the player, Save MP4 or S records the In to Out range. Chrome on a computer only. No downloader.

Keys on air: Space play/pause, Left/Right 5 seconds, I/O set start/end, R add to reel, C/M/K stamps, N next, F full screen, Esc close.

## Files
- `public/` the app (static), `public/data/transcripts.json` the search data
- `netlify/functions/yt.js` YouTube search proxy (served at `/api/yt`)
- `tools/build_data.py` builds the data from yt-dlp caption files
- `tools/deploy.py` deploys to Netlify through the API

## Refresh with new episodes
YouTube blocks caption downloads from cloud servers, so this runs on the Mac (a chat with the Mac's Downloads folder attached):
1. Pull captions: `yt-dlp --extractor-args "youtube:player_client=ios" --ignore-no-formats-error --skip-download --write-auto-subs --sub-langs en-orig --sub-format vtt --write-description --print-to-file "%(id)s|%(upload_date)s|%(duration)s|%(title)s" index.txt -o "%(id)s.%(ext)s"` on the channel's /videos and /shorts tabs, into `~/Downloads/Color Commentary transcripts` (start from a fresh index.txt).
2. `python3 tools/build_data.py "~/Downloads/Color Commentary transcripts" public/data/transcripts.json`
3. Commit, then `python3 tools/deploy.py "data refresh"`.
