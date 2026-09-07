# FableFrog

An interactive, child-safe storytelling chatbot that builds a story together with
a kid and narrates it out loud.

**This repository is an early snapshot of the project.** The version that was
actually built and demoed is written up on Devpost:

> **<https://devpost.com/software/storyteller-ai-h7ro1v>** — Storyteller AI:
> OpenAI + Gradio + ElevenLabs, 20+ genres, interactive plot checkpoints, and a
> child-safe narrator persona.

The code here is an earlier prototype and does not implement everything that
writeup describes. This README documents what is in the repository, not what was
planned.

## What is here

| File | What it does |
| --- | --- |
| `openai_chat_stream.py` | A Gradio `ChatInterface` over a streaming `gpt-3.5-turbo-0125` call, driven by the storyteller system prompt. Narrates each finished reply. |
| `Text_to_Speech.py` | ElevenLabs text-to-speech using `eleven_turbo_v2` at `mp3_22050_32`, verified with pydub before it is handed back. |

The substantial piece of work is the storyteller system prompt. It is a 20-rule
persona covering age-appropriate vocabulary, matching the story's mood to the
child's mood, refusing offensive language by explaining why rather than
complying, and keeping character names stable. The interesting part is that it
is told to **stop at plot checkpoints and ask the child what should happen
next**, so the result is a story built with the kid rather than recited at them.
It selects from 16 genres and treats horror as use-with-caution.

## Running it

Requires Python 3.10+, `ffmpeg` and `ffprobe` on your `PATH`, and API keys for
OpenAI and ElevenLabs.

```bash
pip install -r requirements.txt

export OPENAI_API_KEY=sk-...
export ELEVENLABS_API_KEY=...

python openai_chat_stream.py
```

ffmpeg is a system dependency. On Arch, `pacman -S ffmpeg`; on Debian or Ubuntu,
`apt install ffmpeg`; on macOS, `brew install ffmpeg`.

### Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | — | Required. |
| `ELEVENLABS_API_KEY` | — | Required. |
| `ELEVENLABS_VOICE` | `male` | Either `male` or `female`. |
| `GRADIO_SHARE` | unset | Set to `true` to expose a public Gradio tunnel. Off by default. |

Narration plays through `pydub.playback`, which needs a local audio device. On a
headless host the story still streams to the browser and narration is skipped
with a printed warning rather than failing the reply.

## Not implemented

An earlier version of this README claimed the following. None of it is in the
code, so it is stated plainly instead:

- **OpenAI function calling and a structured narration schema.** The model is
  called as a plain streaming chat completion and the reply is used as raw text.
- **20+ configurable emotion controls.** `VoiceSettings` is fixed at
  `stability=0.0`, `similarity_boost=1.0`, `style=0.0` for every request.
- **Usage or engagement metrics.** There is no measurement code, and no data
  behind any such number.

There are also no tests.

## Roadmap toward the Devpost version

1. Collapse the two scripts into one Gradio `app.py` with the prompt and the
   voice layer as separate modules.
2. Return a structured narration plan from the model instead of raw prose, so
   plot checkpoints and per-scene voice settings become real data rather than
   something parsed back out of text.
3. Map story emotion onto actual `VoiceSettings` per scene, so narration changes
   with the tone. That is what "emotion controls" was supposed to mean.
4. Only then consider speech-to-speech input or generated illustrations.

## Credits

Built by [Keshav Jindal](https://github.com/bananatruck) as a hackathon project.
See the [Devpost writeup](https://devpost.com/software/storyteller-ai-h7ro1v)
for the demoed version.

## License

MIT.
