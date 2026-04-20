"""
video_io.py — Video Input / Output
=====================================
Handles reading audio from video files and writing
the enhanced audio back into the final video.

Uses moviepy for video processing and librosa for audio loading.
"""

import os
import numpy as np
import librosa
import soundfile as sf
from moviepy.editor import VideoFileClip, AudioFileClip

import config


def extract_audio(video_path: str, out_wav: str) -> None:
    """
    Extract the audio track from a video file and save as WAV.

    Args:
        video_path : path to input video (mp4, mov, mkv, avi...)
        out_wav    : path to save extracted audio as WAV

    Raises:
        FileNotFoundError : if video_path does not exist
        ValueError        : if video has no audio track
    """
    print("\n[1/9] 🎬 Extracting audio from video...")

    if not os.path.exists(video_path):
        raise FileNotFoundError(f"Video not found: {video_path}")

    clip = VideoFileClip(video_path)

    if clip.audio is None:
        clip.close()
        raise ValueError(f"Video has no audio track: {video_path}")

    clip.audio.write_audiofile(out_wav, fps=config.SAMPLE_RATE, logger=None)
    clip.close()

    print(f"      ✅ Audio extracted at {config.SAMPLE_RATE} Hz → {out_wav}")


def load_audio(wav_path: str):
    """
    Load a WAV file into a numpy array.

    Args:
        wav_path : path to WAV file

    Returns:
        y  : audio signal as float32 numpy array (mono)
        sr : sample rate
    """
    y, sr = librosa.load(wav_path, sr=config.SAMPLE_RATE, mono=True)
    duration = len(y) / sr
    peak = float(np.max(np.abs(y)))
    print(f"  📏 Duration: {duration:.1f}s | Sample Rate: {sr}Hz | Peak: {peak:.3f}")
    return y, sr


def save_audio(y: np.ndarray, sr: int, out_wav: str) -> None:
    """
    Save a numpy audio array to a WAV file.

    Args:
        y       : audio signal
        sr      : sample rate
        out_wav : output WAV file path
    """
    sf.write(out_wav, y, sr)


def merge_audio_into_video(video_path: str, audio_wav: str, output_path: str) -> None:
    """
    Replace the audio track of a video with an enhanced WAV file.

    Args:
        video_path  : original input video
        audio_wav   : path to enhanced WAV audio
        output_path : path to save final output video

    Output uses settings from config.py:
        OUTPUT_VIDEO_CODEC   (default: libx264)
        OUTPUT_AUDIO_CODEC   (default: aac)
        OUTPUT_AUDIO_BITRATE (default: 192k)
    """
    print(f"\n🎬 Merging enhanced audio into video...")

    video = VideoFileClip(video_path)
    audio = AudioFileClip(audio_wav)
    final = video.set_audio(audio)

    final.write_videofile(
        output_path,
        codec=config.OUTPUT_VIDEO_CODEC,
        audio_codec=config.OUTPUT_AUDIO_CODEC,
        audio_bitrate=config.OUTPUT_AUDIO_BITRATE,
        logger=None,
    )

    video.close()
    audio.close()
    print(f"      ✅ Saved → {output_path}")
