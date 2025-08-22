from elevenlabs import ElevenLabs
import config

client = ElevenLabs(api_key=config.elevenlabs_api_key)

def get_all_voices():
    voices_response = client.voices.get_all()
    # voices_response — объект, у которого есть поле .voices — список голосов
    voices_list = voices_response.voices  
    return [{"voice_id": v.voice_id, "name": v.name} for v in voices_list]

def generate_voice_audio(voice_id: str, text: str) -> bytes:
    audio_stream = client.text_to_speech.convert(
        voice_id=voice_id,
        output_format="mp3_44100_128",
        text=text,
        model_id="eleven_multilingual_v2",
    )
    audio_bytes = b"".join(audio_stream)
    return audio_bytes


if __name__ == "__main__":
    all_voices = get_all_voices()
    print("Доступные голоса:")
    for voice in all_voices:
        print(f"- {voice['name']} (ID: {voice['voice_id']})")
