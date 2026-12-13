# Production guide

## A first run

Use an assistant that can actually see frames and hear audio. Supply a local recording or an authorized source the assistant can open. Ask it to follow `SKILL.md`. On a host that supports installed skills, put the entire `video-close-reading` directory in its skills folder. Some hosts accept the ZIP directly. If a chat cannot install skills, attach the extracted instructions and the evidence guide as context. The method is usable without installing software.

Try this request.

> Use Video Close Reading on this recording. First map the whole arc. Then replay the strongest transition, compare it with a moment that works differently and show how the timing affects the reading. Make me an offline interactive study and suggest a rehearsal. Keep my files local. Tell me what you could actually see and hear.

For a short film, ask which visual detail changes the meaning of the opening. For an interview, ask who takes the floor and how the edit affects that impression. For a demo, ask when the audience can first verify the claim.

## Build locally

Run from the skill folder. Substitute your Python 3 executable and file paths. Use a project working directory for outputs. Python 3.10+ suffices for the HTML builder. No network service is required. Check installed tools first. Use an isolated environment if dependencies need installing.

| Output | Local requirements |
| --- | --- |
| HTML | Python standard library |
| Sound measurements | FFmpeg and ffprobe on PATH, NumPy 1.20+ |
| Pitch as well | Add praat-parselmouth |
| MP4 excerpts | FFmpeg with libx264, ffprobe, Pillow 10+, an existing TrueType or OpenType font |

```sh
python3 scripts/study.py assets/example.json preview.html
```

Open the preview locally. It contains a fictional example with a file picker. There is intentionally no recording in this package. The example is a schema demonstration. Replace it with an authored `notes.json` using the actual source clock.

```sh
python3 scripts/measure.py recording.mp4 sound.json --pitch --span 10 25 --span 50 65
python3 scripts/study.py notes.json study.html --media recording.mp4 --metrics sound.json
python3 scripts/reel.py notes.json recording.mp4 excerpts.mp4 --font "/path/to/font.ttf" --scenes 1 3
```

Use only ranges and scene numbers present in your material. Paths with spaces need quotes. Give outputs distinct names. The HTML and measurement commands replace their named output. The reel command requires a new file. When working with silent footage omit measurement and `--metrics`. If a pitch tracker is unavailable, omit `--pitch`. If no video is available, state exactly what evidence remains. Do not invent a soundtrack, face, measurement, transcript or rendered file.

## Author the study

See [example.json](../assets/example.json) for the exact structure. All times are numeric seconds from the player's zero. Use UTF-8 and plain text. The builder checks boundaries and escapes text. A text editor or a short local script can generate the JSON.

- `title`, `question` and `reading` carry the argument. `coverage` identifies the cut, channels, inspected ranges and unobserved gaps. `method` gives baselines, calculation choices, any edits, limits and a listening test. `duration` is the matching media duration. Optional `focus` gives the first scene to load, counting from one.
- `scenes` begins at 0. Each `start` runs until the next start or the duration. Group consecutive related scenes with the same `act`. Name each `title` for the change. A `clip` is a short replay [start, end] inside the scene. Allow lead-in and release. A study may start with a slate or end with credits. Indicate any unexamined stretch explicitly. For a partial study, identify coverage in the title.
- Add a verified `quote` and `translation` if useful. Give each scene a concrete `observation`, plausible `interpretation`, evidence `limit` and specific `practice`. `cues` are ordered [onset, note] pairs on the source clock. First cue near the start. Use concise, observable directions. A viewer needs enough screen time to follow each one.
- Optional `test` adds a question, 2–6 `takes` and an explanation in `reveal`. Each take needs a `label` and `range` anywhere in the media. Optional `omit` skips one interior interval. Browser seeks are approximate. Use this for large pauses. Use a sample-aligned audio edit with short fades for consonants. The player labels takes A, B and so on in the supplied order. This is a demonstration. The listener can see timings.
- Put the recording in the same folder as the HTML, or in a subfolder, to link it relatively. Otherwise the player asks the viewer to select the file. The page also works as written notes with no media. It can be printed. Duration checking cannot distinguish different edits of equal length. Verify by ear and eye.

## Read the measurements

`measure.py` uses the first audio stream, decoded as 16 kHz mono with timestamps aligned to media zero. Check the mix and any offset against the player. Initial alignment padding is not a performer's pause. Some containers have discontinuities or truncated tails. Use only sound ranges that were decoded. For unusual layouts check the relevant channel separately. The temporary PCM requires about 230 MB per hour.

`windows` contains one record per `--span`, or the whole decoded track by default. `rmsDbfs` is calculated from sample power. `quietRuns` uses a 5-bin median filter on 10 ms RMS levels, by default below −34 dBFS for at least 0.25 s. Adjust `--threshold` and `--min-quiet` for this recording. `sensitivity` lists [threshold, minimum seconds, qualifying seconds] for nearby settings. Inspect the same settings across both spans. This is a measure of low level in a mix. Identify speech pauses separately.

With `--pitch`, Praat autocorrelation runs in overlapping windows at three nearby frequency ranges. The default center band is 70–450 Hz. Change it with `--band LOW HIGH` to fit the voice after listening. The central estimate must agree within 6 Hz with both variants. Each must have strength above 0.55 and the level must exceed the gate. `stableSeconds` and `medianHz` describe retained samples only. Sparse, high, low, noisy or mixed voices can be misrepresented. Inspect the contour and avoid a pitch claim when uncertain. Without pitch the median is null. The compact `grid` stores rounded negative dBFS magnitude and Hz as little-endian unsigned 16-bit pairs every 10 ms. Zero Hz marks missing data. Values are for display. Keep the unrounded window results for comparisons.

## Finish the work

The MP4 exporter assembles each selected `clip` and its active timed notes into a 1280 × 720, 30 fps video. It keeps original playback speed and source sound where present. It re-encodes excerpts. It does not apply the optional test cuts or speak the interpretation. Author the cues as a short essay when video is requested. Include what to notice, its narrative job and a practical takeaway. Add translations in cue text when wanted. Check captions on the rendered file for reading speed, glyphs and clipping. Use a language-appropriate renderer for complex scripts. A full replay needs clips spanning every scene and verified continuity.

Test first, middle and last scene, a small screen, file selection, timed notes, listen-only, mute, slower replay, A/B reveal, print and any exported film. Check cold opening from a fresh folder without the original working files. The HTML includes notes and any analysis grid, while the actual recording remains separate. For a handoff, include only approved materials and preserve relative paths. Keep originals and private notes out of the skill archive.
