"""Text-to-Speech Module using Google Cloud"""
from google.cloud import texttospeech
import os
from config import VOICE_GENDER, VOICE_SPEED, VOICE_PITCH


def synthesize_speech(text: str, output_file: str = "speech.mp3") -> str:
    """
    Convert text to speech with natural human voice
    
    Args:
        text: The text to convert to speech
        output_file: Output MP3 file path
        
    Returns:
        Path to the generated audio file
    """
    try:
        client = texttospeech.TextToSpeechClient()
        
        input_text = texttospeech.SynthesisInput(text=text)
        
        # Select natural voice
        voice = texttospeech.VoiceSelectionParams(
            language_code="en-US",
            name="en-US-Neural2-A" if VOICE_GENDER == "FEMALE" else "en-US-Neural2-C",
            ssml_gender=texttospeech.SsmlVoiceGender.FEMALE if VOICE_GENDER == "FEMALE" else texttospeech.SsmlVoiceGender.MALE,
        )
        
        # Set audio config
        audio_config = texttospeech.AudioConfig(
            audio_encoding=texttospeech.AudioEncoding.MP3,
            speaking_rate=VOICE_SPEED,
            pitch=VOICE_PITCH,
        )
        
        response = client.synthesize_speech(
            input=input_text, voice=voice, audio_config=audio_config
        )
        
        # Write audio to file
        with open(output_file, "wb") as out:
            out.write(response.audio_content)
        
        print(f"✓ Audio generated: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"Error generating speech: {e}")
        return None


def get_audio_url(text: str) -> str:
    """
    Generate speech and return file path
    """
    filename = f"audio_{hash(text) % 10000}.mp3"
    return synthesize_speech(text, filename)
