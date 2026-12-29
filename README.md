# FableFrog

A small chat app that makes up a story together with a child and reads it aloud.
The storyteller is told to stop during the story and ask the child what should
happen next.

Website: https://bananatruck.github.io/FableFrog/

![The app before the first story: a note for grown-ups, an empty story area and a text box](docs/app.png)

This is an early version of a hackathon project. The version that was demoed is
described on [Devpost](https://devpost.com/software/storyteller-ai-h7ro1v) as
Storyteller AI, made by four people at the UC Berkeley AI Hackathon 2024. It did
more than the code here. This README describes only this repository.

## Read this first if a child will use it

- An AI writes the stories. The prompt asks for simple, kind, age-appropriate
  words. That is an instruction, not a filter. Nothing checks the replies, and
  the app has not been tested with children. A grown-up should stay and read along.
- What is typed, and the story so far, goes to OpenAI. Each finished reply goes
  to ElevenLabs to be spoken. Do not type a real name, school or address.
- OpenAI [does not allow](https://developers.openai.com/api/docs/guides/safety-checks/under-18-api-guidance)
  sending personal data of children under 13 unless your account has zero data
  retention.
- You pay OpenAI and ElevenLabs for what you use.

## Run it

You need Python 3.10 or later, `ffmpeg` and `ffprobe` on your `PATH`, and API
keys for OpenAI and ElevenLabs.

```bash
git clone https://github.com/bananatruck/FableFrog
cd FableFrog
pip install -r requirements.txt

export OPENAI_API_KEY=your-key
export ELEVENLABS_API_KEY=your-key

python openai_chat_stream.py
```

Then open the address it prints. To install ffmpeg: `pacman -S ffmpeg` on Arch,
`apt install ffmpeg` on Debian or Ubuntu, `brew install ffmpeg` on macOS.

| Variable | Default | Purpose |
| --- | --- | --- |
| `OPENAI_API_KEY` | none | Required. |
| `ELEVENLABS_API_KEY` | none | Needed for speech. Without it the story still appears, unspoken. |
| `ELEVENLABS_VOICE` | `male` | `male`, `female`, or any ElevenLabs voice ID. |
| `OPENAI_MODEL` | `gpt-6.2-sol` | Any OpenAI chat model your account can use. |
| `GRADIO_SHARE` | unset | `true` makes a public link that anyone can open. Off by default. |

## How it works

| File | What it does |
| --- | --- |
| `openai_chat_stream.py` | The chat page, the storyteller prompt, and the streaming call to OpenAI. |
| `Text_to_Speech.py` | Sends a finished reply to ElevenLabs and saves it as `speech.mp3`. |

The prompt has 20 rules and a list of 17 genres, with horror marked "use very
cautiously". It asks the model to pause after the opening, after the characters
have talked, before the ending and at the end. The model decides how closely it
follows that.

Speech plays on the computer that runs the app, not in the browser. If that
computer has no sound device, the story still appears and a warning is printed.

## Limits

- No live story or voice was produced while preparing this version, because that
  needs paid keys. The tests use a local stand-in for OpenAI.
- English narration only. For other languages change `MODEL_ID` in
  `Text_to_Speech.py`.
- The voice settings are the same for every story. The voice does not follow the
  mood.
- Chats are not saved. `speech.mp3` stays on your computer until the next reply
  replaces it.

## Tests

```bash
pip install pytest
python -m pytest tests
```

They need ffmpeg but no keys.

## Ideas for later

1. Get a structured reply from the model, so the pauses are real steps in the app.
2. Change the voice settings with the mood of each scene.

## Credits

Built by [Keshav Jindal](https://github.com/bananatruck), from a hackathon
project by a team of four.

## License

MIT.
