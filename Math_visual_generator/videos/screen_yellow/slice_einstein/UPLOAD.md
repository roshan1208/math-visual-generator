# Upload: slice_einstein (trend reel, 0:29, 1080×1920)

Two files, same picture:

| File | Sound | Use it for |
|---|---|---|
| `slice_einstein_trendsync.mp4` | only our own quiet knife cuts (−24 LUFS) | **Instagram Reels / YouTube Shorts with the trend sound attached in-app** |
| `slice_einstein.mp4` | our own synthesized beat + cut sounds on the same timing (−14 LUFS) | anywhere you can't or don't want to attach the trend sound (TikTok without it, X, the website, a backup upload) |

The picture's 254 cuts sit on the trend sound's 254 knife hits, counted from **0:00**. Our first cut lands at 0:00.53, the 256-block moment at 0:08.99, and the last cut and reveal at 0:24.19. So the trend sound must start at 0:00 of the video, with no offset.

## Attaching the trend sound in-app

**Instagram (Reels)**
1. New Reel → pick `slice_einstein_trendsync.mp4`. Don't trim it; the full 29 s is the loop.
2. Tap **Audio** (♫) → search for the trend sound, or open any Reel that uses it → **Use audio** → choose this video.
3. When it asks where the song starts, drag the start to the **very beginning of the sound** (0:00), not the suggested hook.
4. **Mix / Controls:** trend sound 100. Set "Camera audio" (our knife cuts) to about 30–50, or 0 if the trend's own chops are enough.
5. **Check sync before posting.** Watch the first 3 s: the knife must hit at the same instant as the first two chops (0:00.5 and 0:01.2). Then watch 0:13–0:16, where the cuts run at 14–16 per second: the counter should tick with every hit. If it drifts, the sound start is off. Set it back to 0:00.
6. Cover: **Edit cover → Add from camera roll → `thumbnail.png`**. Its text sits inside the 3:4 grid crop. If you can't upload one, pick the frame at 0:09 (16×16, counter 256). Never use the reveal frame, because it gives away the answer.

**YouTube Shorts**
1. In the YouTube app: Create → Short → upload `slice_einstein_trendsync.mp4`. Or open the trend Short → **Remix → Use this sound**, then add our video from the gallery.
2. **Sound** → pick the trend sound and set its **start to 0:00**.
3. **Volume:** "Original sound" about 30%, "Added sound" 100%.
4. Check sync with the same two spots as above (0:00–0:03 and 0:13–0:16) before you post.
5. Thumbnail: if your app offers an image upload for the Short's thumbnail, use `thumbnail.png`; otherwise pick the frame at 0:09 (16×16, counter 256).
6. If the sound isn't available in Shorts, upload `slice_einstein.mp4` (self-contained) instead.

## Title
1. **Can you guess who? 🔪 (it's harder than you think)** ← recommended
2. Stop the knife the moment you know who it is
3. 254 cuts. When did you recognise him?

## Description (paste as is)
```
One glass block: the average colour of a famous photo. Every knife cut is one full line across the slab, and every block shows the true average colour of the photo underneath it. The counter is the real number of blocks.

When did you know? Many people get it around 256 blocks (16×16). Studies of block-averaged faces found the same: familiar faces stay recognisable at about 16×16 blocks (Harmon & Julesz; reviewed in Sinha et al., 2006).

Why your screen never shows yellow → full video on the channel.

Photo: Albert Einstein, 1921, by Ferdinand Schmutzer (1870–1928). Public domain, via Wikimedia Commons; restoration by Adam Cuerden.
Source: P. Sinha, B. Balas, Y. Ostrovsky, R. Russell, "Face Recognition by Humans: Nineteen Results All Computer Vision Researchers Should Know About," Proceedings of the IEEE 94(11), 2006. doi:10.1109/JPROC.2006.884093

#guesswho #einstein #pixelart #illusion #brain #perception #math #science #shorts
```

## Hashtags
`#guesswho #einstein #pixelart #illusion #brain #perception #math #science #shorts`
Instagram: add `#reels #guessthepicture #facerecognition`; skip `#shorts`.

## Pinned comment
> At how many blocks did you know?

## Link the full video
- YouTube: set the Short's **Related video** to *Your Screen Has Never Shown You Yellow* (screen_yellow). That makes the end card's "→ full video" true.
- Instagram: put the long video link in the bio or a story link. The end card says "full video", not "link".

## What's checked (`python verify.py`)
254 increasing cut times taken from the trend's knife onsets (timing only: none of its audio, look or assets is used). Blocks = (vertical cuts+1)×(horizontal cuts+1) at every state; 256 = 16×16 after cut 30; 16,384 = 128×128 at the last cut. Block colours are the exact linear-light mean of the photo's pixels (max error 7e-6). Our cut sounds land within 3 ms of the cut times. The last frame matches the first.
