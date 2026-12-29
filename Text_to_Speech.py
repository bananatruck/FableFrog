import os

from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from pydub import AudioSegment

# The voices ElevenLabs suggests in place of Bill and Domi, which it is retiring.
VOICE_IDS = {
    "male": "FrS6cKLB1wg4WYgPa9GW",  # Wyatt
    "female": "WQP7cQUF5aAS6Axh5yaa",  # Elara
}

MODEL_ID = "eleven_flash_v2"  # English only; eleven_flash_v2_5 for other languages


def client() -> ElevenLabs:
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ELEVENLABS_API_KEY is not set. Export it before starting the app."
        )
    return ElevenLabs(api_key=api_key)


def text_to_speech_file(text: str, save_file_path: str = "speech.mp3") -> str:
    """Narrate text to an mp3 and return the path it was written to."""
    voice = os.environ.get("ELEVENLABS_VOICE", "male")

    response = client().text_to_speech.convert(
        voice_id=VOICE_IDS.get(voice, voice),
        output_format="mp3_22050_32",
        text=text,
        model_id=MODEL_ID,
        voice_settings=VoiceSettings(
            stability=0.0,
            similarity_boost=1.0,
            style=0.0,
            use_speaker_boost=True,
        ),
    )

    with open(save_file_path, "wb") as handle:
        for chunk in response:
            if chunk:
                handle.write(chunk)

    # Decoding here means a corrupt download fails now rather than at playback.
    AudioSegment.from_mp3(save_file_path)
    return save_file_path


if __name__ == "__main__":
    path = text_to_speech_file(
        "Hello there, nice seeing you. How have you been doing today?"
    )
    print(f"wrote {path}")
