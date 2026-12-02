# The agent builds a game from one prompt

Entry for the make.fun bounty
[post-x-the-agent-builds-a-game-from-20261202-0800](https://make.fun/bounty/post-x-the-agent-builds-a-game-from-20261202-0800)
($100, top 50 paid).

## The video

A 15-second vertical clip (1080×1920, `video.mp4`):

1. **One prompt** — the prompt is typed out live in a chat bubble:
   "Build me a tiny browser game: catch falling stars, 60 seconds, score counter".
2. **The agent working** — a terminal montage: plan, `game.html` written, build at 100%.
3. **The finished game running** — real gameplay of the tiny browser game below.
4. **make.fun's referral end card** (press pack, 9:16 transparent card, used as-is)
   with referral code `5xh1y1g0` typed into its field.

## The game: Star Catcher

`game.html` is a real, playable browser game built from that one prompt: move the
basket (mouse, touch, or arrow keys) and catch the falling stars. Each catch is
+10 points, the clock runs 60 seconds, and the score is on screen the whole time.
Open `game.html` in any browser to play it.

## Files

- `video.mp4` — the rendered 15s video for the X post.
- `game.html` — the playable game.
- `render_frames.py` — the script that rendered the video's frames (PIL).
- `main.ts` — copies `POST.json` to the output directory (the entry program).
- `POST.json` — the X post address (placeholder until the video is posted).
- `POST_TEXT.txt` — the exact text for the X post.
- `card-9x16.webm` — make.fun's referral end card from the press pack.
