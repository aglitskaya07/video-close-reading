# Video Close Reading

**English** · [По-русски](README.ru.md)

[**Open the live demo**](https://aglitskaya07.github.io/video-close-reading/) · [Демо на русском](https://aglitskaya07.github.io/video-close-reading/ru/)

Which part of a talk gave you goosebumps? When did you stop following a demo? Did the pause matter, or had the slide already given the answer away?

Video Close Reading is a skill for an AI assistant that can see and hear video. It follows the whole story, then slows down at the moments that change how you read it. You get a passage to replay, a way to challenge the explanation and something concrete to try in your own work.

[**Download the English skill**](downloads/video-close-reading-en.zip?raw=true) · [**Скачать скилл на русском**](downloads/video-close-reading-ru.zip?raw=true)

## Try a 12-second example

[Open the interactive demo](https://aglitskaya07.github.io/video-close-reading/). The silent animation is ready to play. Play A and B in the second scene. At what point did you have enough information to choose a line? Reveal the edit, then see what the next hold is doing.

[![Scene two in the offline player, with two versions of the same reveal](docs/preview-en.png)](https://aglitskaya07.github.io/video-close-reading/)

[Download a copy for offline use](downloads/demo-en.html?raw=true)

This small example isolates a timing decision. A spoken video adds the sound of the words, the speaker’s movement and any response from the room.

## Use it with your video

1. Download one language above. The two archives install under the same name. Pick one.
2. On a host that accepts skill ZIPs, import the archive. For a folder-based setup, extract the `video-close-reading` folder into your personal skills directory. Common locations are `~/.codex/skills/` and `~/.claude/skills/`. Open a fresh session. If the assistant supports files without skill installation, attach the extracted [instructions](SKILL.md) and [evidence guide](references/evidence.md).
3. Give the assistant a recording it can access. Paste this request, replacing the first sentence with what you actually noticed.

> I felt unexpectedly hopeful at the end of this video. Use Video Close Reading to find where that change begins. Map the whole arc, then show me the strongest transition in detail. Let me hear one difference for myself. Find a counterexample and give me a rehearsal exercise. Build an offline interactive replay. Tell me which parts you could see and hear.

For a film, try asking which late image changes the meaning of the opening. For an interview, ask who gets the floor after a long pause. For a product demo, ask when the audience can first verify the promise.

## What to expect

- A map of the story, with scene boundaries drawn at changes in the viewer’s question.
- Timecoded observations of voice, articulation, silence, gaze, gesture, camera, music, graphics and audience, wherever the recording supports them.
- One comparison you can replay. Compare two real takes or shorten a pause and see what changes. Separate what the recording shows from what a viewer might feel.
- An exercise you can use in your own talk, lesson or edit, with a way to judge the result.

The assistant does the close reading. Local helpers build an HTML player, measure recorded sound and render annotated MP4 excerpts from the notes. For an MP4, ask for it explicitly. The helpers do not transcribe speech or generate a voice-over.

## What you need

The method works with notes and a player. An assistant needs access to the relevant media channels to make claims about them. A transcript alone supports a reading of the words. It cannot establish a breath, a glance or a pause length.

The HTML builder needs Python 3.10+ and the standard library. Sound measurements use FFmpeg, ffprobe and NumPy. Pitch is optional and uses Praat via praat-parselmouth. Video export uses FFmpeg, ffprobe, Pillow and a local font. The included scripts run locally with no API key. The host assistant may process files remotely. Check its settings before using a private recording.

[Production guide](references/production.md) · [Evidence guide](references/evidence.md) · [Example notes](assets/example.json) · [Russian source](locales/ru/guide.md)

## Rebuild the downloads

The root skill is in English. Russian instructions, examples and player strings live under `locales/ru/`. Both archives use the same Python helpers. Run these commands from the repository root.

```sh
python3 tools/package.py
python3 tools/check.py
```

To regenerate the standalone teaching examples, run `python3 tools/demo.py --font "/path/to/font.ttf"` with FFmpeg, Pillow and a font that includes Latin and Cyrillic. The examples use an original animation. No speaker footage, credentials or private notes are included.

After refreshing the examples, run `python3 tools/site.py` to rebuild both live pages. GitHub Pages serves only `docs/` from `main`.
