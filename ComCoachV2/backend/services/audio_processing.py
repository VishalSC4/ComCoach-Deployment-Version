# backend/services/audio_processing.py
import subprocess
import os
import sys

def get_ffmpeg_path():
    """Get ffmpeg executable path"""
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except:
        # Fallback to system ffmpeg
        return "ffmpeg"

def convert_audio_to_wav(input_path: str, output_path: str) -> str:
    """
    Convert audio to WAV format
    """
    try:
        ffmpeg_exe = get_ffmpeg_path()
        
        cmd = [
            ffmpeg_exe,
            '-i', input_path,
            '-acodec', 'pcm_s16le',
            '-ac', '1',
            '-ar', '16000',
            '-y',
            output_path
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True
        )
        
        return output_path
        
    except subprocess.CalledProcessError as e:
        raise Exception(f"Audio conversion failed: {e.stderr}")
    except Exception as e:
        raise Exception(f"Audio conversion failed: {str(e)}")

def validate_audio_file(file_path: str) -> bool:
    """
    Validate audio file exists and is readable
    """
    return os.path.exists(file_path) and os.path.getsize(file_path) > 0