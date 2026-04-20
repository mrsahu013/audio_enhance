"""
enhance_audio.py — Main Pipeline Entry Point
=============================================
This is the ONLY file you need to run.
It imports from all other modules and runs the full pipeline.

PROJECT STRUCTURE:
  enhance_audio.py   ← YOU ARE HERE (run this)
  config.py          ← ALL settings/parameters (customize here)
  noise_removal.py   ← Step 2-3: hum removal + noise removal
  voice_protection.py← Step 4:   voice detection + 100% protection
  eq_tone.py         ← Step 5-6: studio EQ + harmonic exciter
  dynamics.py        ← Step 7-9: compression + limiter + loudness
  video_io.py        ← Step 1+10: extract audio, merge into video
  utils.py           ← shared DSP helper functions

PIPELINE ORDER:
  [1]  Extract audio from video
  [2]  Remove electrical hum (50Hz/60Hz)
  [3]  Remove background noise (fan, AC, wind)
  [4]  Detect voice → protect at 100% volume
  [5]  Apply professional studio EQ + tone
  [6]  Harmonic exciter (add richness/shine)
  [7]  Upward compression (lift quiet voice)
  [8]  Broadcast limiter (prevent clipping)
  [9]  Loudness normalization (LUFS standard)
  [10] Merge enhanced audio back into video

USAGE:
  python enhance_audio.py --input video.mp4 --output clean.mp4
  python enhance_audio.py --input video.mp4 --output clean.mp4 --noise-level high
  python enhance_audio.py --input video.mp4 --output clean.mp4 --tone warm
  python enhance_audio.py --input video.mp4 --output clean.mp4 --tone bright
  python enhance_audio.py --input video.mp4 --output clean.mp4 --tone radio
  python enhance_audio.py --input video.mp4 --output clean.mp4 --tone warm --noise-level high --lufs -14
"""

import argparse
import os
import sys
import tempfile
import warnings
warnings.filterwarnings("ignore")

# ── Check all dependencies are installed ──────────────────────
try:
    import numpy as np
    import librosa
    import soundfile
    from moviepy.editor import VideoFileClip
    from scipy import signal
    import noisereduce
    print("✅ All libraries loaded successfully.")
except ImportError as e:
    print(f"❌ Missing library: {e}")
    print("\nInstall everything with:")
    print("  pip install noisereduce librosa soundfile moviepy==1.0.3 scipy numpy pyloudnorm")
    sys.exit(1)

# ── Import project modules ────────────────────────────────────
from video_io          import extract_audio, load_audio, save_audio, merge_audio_into_video
from noise_removal     import remove_hum, remove_background_noise
from voice_protection  import protect_voice
from eq_tone           import studio_eq, harmonic_exciter
from dynamics          import upward_compressor, broadcast_limiter, normalize_loudness
import config


# ══════════════════════════════════════════════════════════════
# MAIN ENHANCEMENT PIPELINE
# ══════════════════════════════════════════════════════════════

def enhance(
    input_video:  str,
    output_video: str,
    noise_level:  str   = "medium",
    tone:         str   = "warm",
    target_lufs:  float = None,
) -> None:
    """
    Run the full audio enhancement pipeline on a video file.

    Args:
        input_video  : path to input video
        output_video : path for enhanced output video
        noise_level  : "low" / "medium" / "high"
        tone         : "warm" / "bright" / "radio"
        target_lufs  : loudness target (None = use config.TARGET_LUFS)
    """

    # Override config LUFS if passed via CLI
    if target_lufs is not None:
        config.TARGET_LUFS = target_lufs

    # ── Print banner ──────────────────────────────────────────
    print("\n" + "=" * 62)
    print("  🎙️  Professional Audio Enhancer v3.0")
    print("      Voice always 100% · Studio Tone · No Ducking")
    print("=" * 62)
    print(f"  Input        : {input_video}")
    print(f"  Output       : {output_video}")
    print(f"  Noise Level  : {noise_level}   (low / medium / high)")
    print(f"  Voice Tone   : {tone}    (warm / bright / radio)")
    print(f"  Target LUFS  : {config.TARGET_LUFS}")
    print("=" * 62)

    # ── Run pipeline in a temp directory ──────────────────────
    with tempfile.TemporaryDirectory() as tmp:
        raw_wav   = os.path.join(tmp, "raw.wav")
        final_wav = os.path.join(tmp, "final.wav")

        # [1] Extract audio from video
        extract_audio(input_video, raw_wav)
        y, sr = load_audio(raw_wav)

        # [2] Remove electrical hum (50Hz/60Hz buzz)
        y = remove_hum(y, sr)

        # [3] Remove background noise (fan, AC, wind)
        y = remove_background_noise(y, sr, noise_level)

        # [4] Detect voice regions → protect at 100%
        y = protect_voice(y, sr)

        # [5] Professional studio EQ + tone shaping
        y = studio_eq(y, sr, tone)

        # [6] Harmonic exciter — adds richness and shine
        y = harmonic_exciter(y, sr)

        # [7] Upward compression — lifts quiet voice sections
        y = upward_compressor(y, sr)

        # [8] Broadcast limiter — prevents any clipping
        y = broadcast_limiter(y, sr)

        # [9] Loudness normalization to LUFS standard
        y = normalize_loudness(y, sr)

        # [10] Save enhanced audio and merge into video
        save_audio(y, sr, final_wav)
        merge_audio_into_video(input_video, final_wav, output_video)

    print("\n" + "=" * 62)
    print("  🎉 Enhancement Complete!")
    print(f"  ✅ Output: {output_video}")
    print("=" * 62)


# ══════════════════════════════════════════════════════════════
# COMMAND LINE INTERFACE
# ══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description=(
            "Professional Video Audio Enhancer v3.0\n"
            "Voice always 100% preserved · Studio tone · No ducking\n\n"
            "Example:\n"
            "  python enhance_audio.py --input video.mp4 --output clean.mp4 --tone warm --noise-level high"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )

    parser.add_argument(
        "--input", "-i",
        required=True,
        help="Path to input video file (mp4, mov, mkv, avi...)"
    )
    parser.add_argument(
        "--output", "-o",
        required=True,
        help="Path for enhanced output video"
    )
    parser.add_argument(
        "--noise-level", "-n",
        choices=["low", "medium", "high"],
        default="medium",
        help=(
            "Noise removal strength:\n"
            "  low    = gentle (good recording, light noise)\n"
            "  medium = standard (default — works for most videos)\n"
            "  high   = aggressive (heavy fan/AC noise)\n"
        )
    )
    parser.add_argument(
        "--tone", "-t",
        choices=["warm", "bright", "radio"],
        default="warm",
        help=(
            "Voice tone style:\n"
            "  warm   = full, rich, deep (podcasts, vlogs)\n"
            "  bright = crisp, clear, articulate (tutorials, tech)\n"
            "  radio  = classic broadcast punch (news, presentations)\n"
        )
    )
    parser.add_argument(
        "--lufs", "-l",
        type=float,
        default=None,
        help=(
            "Target loudness in LUFS (overrides config.py):\n"
            "  -14 = YouTube / Spotify (default)\n"
            "  -16 = Podcasts\n"
            "  -23 = Broadcast TV\n"
        )
    )

    args = parser.parse_args()

    enhance(
        input_video  = args.input,
        output_video = args.output,
        noise_level  = args.noise_level,
        tone         = args.tone,
        target_lufs  = args.lufs,
    )
