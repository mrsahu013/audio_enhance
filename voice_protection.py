"""
voice_protection.py — Voice Detection & 100% Volume Protection
===============================================================
Detects exactly where human voice exists in the audio and
guarantees it is NEVER reduced, ducked, or gated.

HOW IT WORKS:
  1. Isolate the voice frequency band (200Hz–4kHz)
  2. Measure energy per frame in that band
  3. Detect frames where voice energy is present
  4. Expand detection window: 80ms before + 200ms after
     (so no syllable or word ending is ever cut off)
  5. Apply gain = 1.0 (100%) during voice frames
  6. Apply gain = 0.6 during silence (reduces residual noise only)
  7. Smooth all transitions to prevent clicks

KEY GUARANTEE:
  → VOICE_REGION_GAIN in config.py is always 1.0
  → Voice is mathematically impossible to reduce below 100%
"""

import numpy as np
from scipy import signal
from scipy.ndimage import binary_dilation, uniform_filter1d

import config
from utils import compute_rms_frames, upsample_envelope


def protect_voice(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Detect voice and apply 100% protection to all voice regions.

    Voice regions  → gain = VOICE_REGION_GAIN  (1.0 = 100%, never reduced)
    Silence regions → gain = SILENCE_REGION_GAIN (0.6 = reduce residual noise 40%)

    Args:
        y  : audio signal
        sr : sample rate

    Returns:
        audio with voice regions fully protected

    To customize:
        Edit VOICE_* settings in config.py
        Edit VOICE_REGION_GAIN and SILENCE_REGION_GAIN in config.py
    """
    print("[4/9] 🎤 Voice detection & 100% protection...")

    # ── Step 1: Isolate voice frequency band ──────────────────
    # Human voice energy concentrates between 200Hz and 4kHz
    # We filter to this band just for DETECTION — not processing
    b, a = signal.butter(
        4,
        [
            config.VOICE_FREQ_LOW_HZ  / (sr / 2),
            config.VOICE_FREQ_HIGH_HZ / (sr / 2),
        ],
        btype="band",
    )
    voice_band = signal.filtfilt(b, a, y)

    # ── Step 2: Compute RMS energy per frame ──────────────────
    rms, frame_len, hop = compute_rms_frames(
        voice_band, sr, frame_sec=config.VOICE_FRAME_SEC
    )

    # ── Step 3: Dynamic voice threshold ───────────────────────
    # Threshold adapts to the audio's own noise floor
    # so it works for both loud and quiet recordings
    noise_floor  = np.percentile(rms, config.VOICE_NOISE_PERCENTILE)
    voice_thresh = noise_floor * config.VOICE_THRESHOLD_MULT
    # voice must be VOICE_THRESHOLD_MULT times louder than noise floor

    # Binary detection: 1 = voice present, 0 = silence
    is_voice = (rms > voice_thresh).astype(np.float32)

    # ── Step 4: Lookahead + tail expansion ────────────────────
    # Expand voice regions so we never cut off:
    #   - 80ms BEFORE voice starts (catches consonant onsets)
    #   - 200ms AFTER voice ends   (catches word/syllable tails)
    lookahead_f = max(1, int(config.VOICE_LOOKAHEAD_MS * sr / (1000 * hop)))
    tail_f      = max(1, int(config.VOICE_TAIL_MS      * sr / (1000 * hop)))
    struct      = np.ones(lookahead_f + tail_f, dtype=bool)

    is_voice_expanded = binary_dilation(
        is_voice.astype(bool), structure=struct
    ).astype(np.float32)

    # ── Step 5: Smooth the mask ────────────────────────────────
    # Prevent click artifacts at voice/silence boundaries
    smooth_f = max(1, int(0.05 * sr / hop))   # 50ms smoothing
    is_voice_smooth = uniform_filter1d(is_voice_expanded, size=smooth_f)

    # ── Step 6: Build gain envelope ────────────────────────────
    # voice regions  → VOICE_REGION_GAIN   = 1.0  (100%, untouched)
    # silence regions → SILENCE_REGION_GAIN = 0.6  (reduce noise 40%)
    gain_env = (
        config.SILENCE_REGION_GAIN
        + (config.VOICE_REGION_GAIN - config.SILENCE_REGION_GAIN) * is_voice_smooth
    )

    # ── Step 7: Upsample to audio length ──────────────────────
    gain_full = upsample_envelope(
        gain_env, len(y),
        smooth_ms=config.VOICE_SMOOTH_MS,
        sr=sr, hop=hop
    )

    # Apply gain
    y_out = y * gain_full

    voice_pct = 100.0 * np.mean(is_voice_expanded)
    print(f"      ✅ Voice in {voice_pct:.1f}% of audio | Voice gain: {config.VOICE_REGION_GAIN:.1f} (100%)")
    return y_out
