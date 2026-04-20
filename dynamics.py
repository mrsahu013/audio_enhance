"""
dynamics.py — Dynamics Processing
===================================
Controls the VOLUME DYNAMICS of the audio:

  1. upward_compressor()  — Lifts quiet voice, never ducks loud voice
  2. broadcast_limiter()  — Prevents clipping, transparent operation
  3. normalize_loudness() — Sets final loudness to broadcast standard

WHY THIS ORDER MATTERS:
  Upward compress FIRST → ensures even voice level throughout
  Limit SECOND          → catches any peaks created by compression
  Normalize LAST        → sets the final target loudness

UPWARD vs DOWNWARD COMPRESSION:
  Normal (downward) compression: LOWERS peaks above threshold
    → Can make voice sound "ducked" or "pumpy"

  Upward compression (this module): RAISES quiet parts below threshold
    → Voice is NEVER reduced — only boosted when too quiet
    → Result: whispers and normal speech are both fully audible
"""

import numpy as np
from scipy.ndimage import uniform_filter1d

import config
from utils import safe_clip


# ══════════════════════════════════════════════════════════════
# UPWARD COMPRESSOR
# ══════════════════════════════════════════════════════════════

def upward_compressor(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Lift quiet voice sections to a consistent level.

    KEY RULE: gain is ALWAYS >= 1.0 (never reduces signal).
    Only sections quieter than TARGET_RMS get boosted.
    Loud sections pass through at exactly gain=1.0 (untouched).

    Args:
        y  : audio signal
        sr : sample rate

    Returns:
        audio with consistent voice volume throughout

    To customize (in config.py):
        UPCOMP_TARGET_RMS : target level (0.05=quiet, 0.10=normal, 0.15=loud)
        UPCOMP_MAX_BOOST  : max boost allowed (default 4x = 12dB)
        UPCOMP_SMOOTH_SEC : smoothing time — longer = less pumping
    """
    print("[7/9] 📈 Upward compression (lifts quiet voice, never ducks)...")

    frame_len = int(sr * config.UPCOMP_WINDOW_SEC)
    hop       = int(sr * config.UPCOMP_HOP_SEC)

    gains = []
    for i in range(0, len(y) - frame_len, hop):
        chunk = y[i : i + frame_len]
        rms = np.sqrt(np.mean(chunk ** 2))

        if rms > config.UPCOMP_MIN_SIGNAL:
            # Calculate needed gain to reach target RMS
            needed_gain = config.UPCOMP_TARGET_RMS / (rms + 1e-10)
            # ONLY BOOST (min 1.0) — never reduce (no upper duck)
            g = max(1.0, min(config.UPCOMP_MAX_BOOST, needed_gain))
        else:
            g = 1.0   # pure silence: leave as-is

        gains.append(g)

    if not gains:
        return y

    gains = np.array(gains, dtype=np.float32)

    # Heavy smoothing prevents pumping artifacts
    smooth_frames = max(1, int(config.UPCOMP_SMOOTH_SEC * sr / hop))
    gains_smooth  = uniform_filter1d(gains, size=smooth_frames)

    # Upsample gain curve to audio sample length
    gain_full = np.interp(
        np.arange(len(y)),
        np.linspace(0, len(y), len(gains_smooth)),
        gains_smooth,
    ).astype(np.float32)

    y_out = safe_clip(y * gain_full, ceiling=0.98)

    avg_boost = float(np.mean(gains_smooth))
    print(f"      ✅ Upward compression done (avg boost: {avg_boost:.2f}x, max: {config.UPCOMP_MAX_BOOST}x)")
    return y_out


# ══════════════════════════════════════════════════════════════
# BROADCAST LIMITER
# ══════════════════════════════════════════════════════════════

def broadcast_limiter(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Prevent any digital clipping while keeping voice natural.

    HOW IT WORKS:
      - Scans audio in 5ms frames (fast enough to catch transients)
      - If a frame exceeds LIMITER_CEILING, apply gain reduction
      - Smooths the gain curve to prevent distortion clicks

    Unlike hard clipping (which distorts), this smoothly reduces
    the gain — completely transparent, no audible artifacts.

    Args:
        y  : audio signal
        sr : sample rate

    Returns:
        limited audio with no clipping

    To customize (in config.py):
        LIMITER_CEILING   : peak ceiling (default 0.95 = -0.45 dBFS)
        LIMITER_SMOOTH_MS : transition smoothing (default 10ms)
    """
    print("[8/9] 🛡️  Broadcast limiter...")

    frame_len = int(sr * config.LIMITER_FRAME_SEC)
    hop = frame_len

    gains = []
    for i in range(0, len(y) - frame_len, hop):
        peak = np.max(np.abs(y[i : i + frame_len]))
        if peak > config.LIMITER_CEILING:
            gains.append(config.LIMITER_CEILING / (peak + 1e-10))
        else:
            gains.append(1.0)

    if not gains:
        return y

    gains = np.array(gains, dtype=np.float32)

    # Smooth to prevent clicks at gain reduction boundaries
    smooth_size = max(1, int(sr * (config.LIMITER_SMOOTH_MS / 1000) / hop))
    gains_smooth = uniform_filter1d(gains, size=smooth_size)

    gain_full = np.interp(
        np.arange(len(y)),
        np.linspace(0, len(y), len(gains_smooth)),
        gains_smooth,
    ).astype(np.float32)

    y_limited = y * gain_full
    print(f"      ✅ Limiter applied (ceiling={config.LIMITER_CEILING})")
    return y_limited


# ══════════════════════════════════════════════════════════════
# LOUDNESS NORMALIZATION
# ══════════════════════════════════════════════════════════════

def normalize_loudness(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Normalize audio to broadcast loudness standard (LUFS).

    LUFS = Loudness Units relative to Full Scale
    Different platforms have different targets:
      -14 LUFS = YouTube / Spotify / Apple Music
      -16 LUFS = Podcasts
      -23 LUFS = Broadcast TV (EBU R128)

    Uses pyloudnorm for true ITU-R BS.1770 loudness measurement.
    Falls back to RMS normalization if pyloudnorm is unavailable.

    Args:
        y  : audio signal
        sr : sample rate

    Returns:
        loudness-normalized audio

    To customize (in config.py):
        TARGET_LUFS : target loudness (default -14.0)
    """
    target = config.TARGET_LUFS
    print(f"[9/9] 📊 Loudness normalization → {target} LUFS...")

    try:
        import pyloudnorm as pyln
        meter   = pyln.Meter(sr)
        current = meter.integrated_loudness(y)

        if np.isinf(current) or np.isnan(current):
            raise ValueError("Could not measure loudness (audio may be silent)")

        y_norm = pyln.normalize.loudness(y, current, target)
        y_norm = safe_clip(y_norm, ceiling=0.98)
        print(f"      ✅ {current:.1f} LUFS → {target} LUFS  (pyloudnorm)")
        return y_norm

    except ImportError:
        print("      ⚠️  pyloudnorm not found — using RMS fallback")
        print("         Install for accurate LUFS: pip install pyloudnorm")

    except Exception as e:
        print(f"      ⚠️  pyloudnorm error ({e}) — using RMS fallback")

    # ── RMS fallback ──────────────────────────────────────────
    rms = np.sqrt(np.mean(y ** 2))
    target_rms = 10 ** (target / 20)
    if rms > 0:
        y = safe_clip(y * (target_rms / rms), ceiling=0.98)
    print(f"      ✅ RMS normalization applied")
    return y
