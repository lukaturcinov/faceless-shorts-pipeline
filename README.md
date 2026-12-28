# Faceless Shorts Pipeline

A production system for faceless, educational short-form video: how machines,
science and everyday engineering actually work, explained in under a minute.
No filming, no presenter, no stock footage — every visual is an animated
diagram drawn in code, paired with an AI voiceover and burned-in captions.

**Live example:** [This Oil Lifts 10 Tons](https://www.youtube.com/shorts/e3QPfT6HDbQ)
**Channel:** [FUNFACTS4YOU](https://www.youtube.com/@FUNFACTS4YOU-p6k)

## What the system does

The pipeline turns a topic idea into a finished, ready-to-publish vertical
video (1080×1920) — and, for longer topics, a 16:9 video with chapters —
through a fixed sequence of stages, with a human approval step before
anything is published.

## Pipeline stages

1. **Topic research** — candidate topics in the "how/why the world works"
   space are scored on hook strength, visualisability, search demand and
   originality. Topics already produced are tracked so nothing repeats.
2. **Script** — an original English script is written per video: a hook in
   the first three seconds, one clear mechanism explained, a payoff line.
   Structure and visuals vary per topic; there is no fixed template read
   aloud over generic footage.
3. **Fact-check** — every claim in the script is checked against sources
   (manufacturer documentation, engineering references, primary data) and
   any arithmetic is verified by hand. Sources are recorded per video.
4. **Diagram animation** — scenes are drawn programmatically with
   Python/Pillow: cross-sections, cutaways, gauges, arrows and labels that
   move with the narration. See
   [`examples/render_hydraulics_short.py`](examples/render_hydraulics_short.py).
5. **Voiceover** — an AI voice reads the script in English; scene timings
   are derived from the narration so visuals and captions stay in sync. (The
   included example uses fixed timings.)
6. **Render** — frames are streamed into ffmpeg (H.264 + AAC), captions are
   burned in, a progress bar is added, and an `.srt` subtitle file is
   produced alongside. Output is verified (resolution, duration, audio,
   full decode) before it counts as done.
7. **Approval & publishing** — each finished package (video, exact title,
   description, hashtags, planned publish time) is reviewed and approved
   before upload. Nothing is published automatically without that approval.
8. **Analytics loop** — views, retention and subscriber data feed back into
   topic scoring for the next batch.

## Tech

- **Python** — orchestration and scene logic
- **Pillow (PIL)** — all diagram drawing and frame generation
- **ffmpeg** — encoding, audio muxing, verification
- **AI voiceover** — English narration, disclosed as synthetic where the
  platform asks

## How a Short is produced

Each Short is a list of scenes; a scene is a duration, a caption line and a
drawing function. For every frame, the renderer works out which scene is
active, eases an animation parameter from 0 to 1 across the scene, and draws
the diagram for that instant — for example a piston extending as pressurised
oil fills a cylinder, or a pressure gauge counting up to 300 bar while the
formula `P × A = F` resolves into tons of push. Frames are piped straight
into ffmpeg, so no intermediate image files are needed.

Try the included example (silent render):

```bash
pip install -r requirements.txt
python examples/render_hydraulics_short.py hydraulics.mp4
```

With a voiceover track:

```bash
python examples/render_hydraulics_short.py hydraulics.mp4 --audio voiceover.mp3
```

Requirements: Python 3.10+, Pillow, ffmpeg on PATH, and a TrueType font
(DejaVu Sans, or Arial on macOS and Windows; override with `FONT_BOLD` /
`FONT_REGULAR`). A voiceover shorter than the video is padded with silence;
one more than half a second longer is rejected.

## Content policy

All scripts, diagrams and narration are original work produced for this
channel. No third-party footage, images or text are reused. Facts are
checked against sources before production, and numbers shown on screen are
calculated, not guessed. AI-generated voiceover is disclosed to the
platform where required.

## Get the Starter Kit
Want the full system — 12-chapter guide, templates, 30 topic ideas and production checklist? Get the Faceless Shorts Starter Kit ($19): https://turcinov0.gumroad.com/l/qvsqsp
