# YouTube upload: wagon_wheel

> **Quick upload (thumbnail overhaul 2026-12-13).** Use these when you upload.
> - **Title:** Car Wheels Spin Backwards on Camera. They Never Do.
> - **Thumbnail to upload first:** `thumbnail_v2_A.jpg` ("WHICH WAY?": red car moving forward, alloy wheel turning backwards)
> - **Add in Test & compare:** `thumbnail_v2_B.jpg` ("NOT SPINNING?": helicopter in flight, blades frozen)
> - Why this title: it is the phrase people search, it contradicts itself without naming the cause (the old pick, "The Wheel Isn't Lying. The Camera Is.", gave the answer away). A asks the direction question; B brings the second surprise.
> - Old `thumbnail_A/B.jpg` are kept but superseded. The files are in this folder. Leave the test running 1–2 weeks.

- **File:** `wagon_wheel.mp4` (5:52, 1920×1080 landscape: a regular video, not a Short)
- **Playlist:** Everyday Physics, Explained
- **Trailer:** `wagon_wheel_vertical.mp4`: upload it as a Short and set its **Related video** to the full video.

## Title (pick one)
1. **Car Wheels Spin Backwards on Camera. They Never Do.** ← recommended (thumbnail overhaul 2026-12-13)
2. The Wheel Isn't Lying. The Camera Is.
3. How to Freeze a Helicopter Rotor With a Camera

## Description (paste as is)
```
The car is driving forward. Its wheels are spinning backwards. Both are on camera, and both can't be true.

A camera doesn't film motion, it takes photos. Between two photos it sees nothing, and that one gap explains backwards wheels, frozen helicopter rotors, strobe lights, the dots on old record players, and why flickering lights near spinning machines can be dangerous.

Chapters
0:00 A car goes forwards, its wheels go backwards
0:41 Clue one: a camera only takes photos
1:07 Five identical spokes
1:21 Guess: one gap per photo
1:48 Guess: almost one gap
2:21 The rule (and the coin toss)
2:41 When a real car does it
3:20 Freezing a helicopter on purpose
4:00 Strobe lights: flash = photo
4:30 The dots on a record player
4:50 The dark side: a lathe that looks still
5:20 It's called aliasing
5:37 The camera blinked

The math in this video
• A five-spoke wheel has a gap of 72° between spokes. Turn exactly one gap per photo and every photo is the same: it looks frozen.
• Just short of one gap per photo, the nearest match is behind, so it looks like it turns backwards; just past one gap, slowly forwards.
• At half a gap per photo, forwards and backwards are equally close: you need at least 2 photos per gap to tell the direction.
• With 24 photos a second, a five-spoke wheel freezes at 4.8 turns a second: roughly 35 km/h for a typical 2 m car tyre, and again near 70 km/h.
• Five blades, 25 photos a second, 300 rpm: one blade gap per photo, so the rotor looks frozen.
• 50 Hz lights flicker 100 times a second; at 33⅓ rpm, a ring of 180 dots moves exactly one dot per flicker and stands still.
This is the wagon-wheel effect, a kind of aliasing.

HOW THIS VIDEO WAS MADE
• My part: I choose the topic, check the facts against the sources above, review and approve the script, and review every scene before it goes out.
• Visuals: every animation is made by me for this video. No AI-generated images or video.
• Maths: every number on screen is calculated and double-checked before it's animated.
• Where AI helps: drafting the script and assisting with production, all reviewed by me. The narration is a synthetic voice.

Music: Vibe Tracks – Beat Your Competition

#physics #math #wagonwheeleffect
```

## Tags (Tags field)
wagon wheel effect, why wheels spin backwards, car wheels backwards on camera, stroboscopic effect, aliasing, frame rate, helicopter rotor frozen, rolling shutter vs frame rate, strobe light, turntable strobe dots, nyquist, camera illusion, physics explained, math explained, math animation

## Thumbnail (A/B test)
- **`thumbnail_A.jpg`**: "WRONG WAY?" (frame at 0:01, the backwards wheel close up)
- **`thumbnail_B.jpg`**: "SPINNING. FROZEN." (frame at 1:39, the frozen wheel and its identical photos)
- **Start with B** (CTR review 2026-12-10: adds a second surprise to the title), then click **Test & compare** and add A. Remake: edit `thumbs.json`, run `python core/thumbnail.py videos/wagon_wheel`.

## Pinned comment
`Ever seen wheels or fan blades stand still under LED lights? Same idea, with the light doing the blinking instead of the camera.`

## Settings
Category **Education** · Audience **No, not made for kids** · Language English · Altered/synthetic content: **No**
(animated graphics, not realistic people or events) · Licence Standard · End screen: subscribe + `infinite_hotel`
or `card_shuffle` · Add a card at 3:20 pointing to the playlist.

## Ready replies (likely comments)
- *"My eyes see it too, under street lights."* Yes: some lights flicker with the mains, which turns your eyes into a camera. In daylight, eyes don't sample like that.
- *"Isn't this the rolling shutter?"* No. Rolling shutter bends fast blades into curves; the wagon-wheel effect is about timing between whole photos, and happens even with a perfect shutter.
- *"Why 35 km/h? My car is different."* It depends on the number of spokes and the tyre size; the video uses a five-spoke wheel and a common 205/55 R16 tyre (about 2 m round).
- *"Most cameras are 30 or 60 fps."* Same idea, different speeds: the wheel freezes whenever it turns a whole number of gaps per photo.
