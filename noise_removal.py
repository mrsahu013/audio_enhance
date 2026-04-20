"""
noise_removal.py — Background Noise & Hum Removal
===================================================
Handles all noise-related processing:
  - Electrical hum removal (50Hz/60Hz power line buzz)
  - Background noise removal (fan, AC, wind, room noise)

Each function is independent — you can use them separately
or together in any order you like.
"""

import numpy as np
from scipy import signal
import noisereduce as nr

import config


# ══════════════════════════════════════════════════════════════
# DE-HUM: Electrical Buzz Removal
# ══════════════════════════════════════════════════════════════

def remove_hum(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Remove electrical hum from power lines using IIR notch filters.

    Power lines create a constant buzz at their frequency + harmonics:
      - India / Europe / Africa / Asia / Australia: 50Hz system
      - USA / Canada / Mexico / Japan: 60Hz system

    A notch filter cuts a very narrow frequency band — it removes the
    hum precisely without affecting any surrounding audio.

    Args:
        y  : audio signal (numpy float32 array)
        sr : sample rate in Hz

    Returns:
        audio with electrical hum removed
    
    To customize:
        Edit HUM_50HZ_FREQUENCIES and HUM_60HZ_FREQUENCIES in config.py
        Edit HUM_NOTCH_Q in config.py (higher Q = narrower notch)
    """
    print("[2/9] ⚡ Removing electrical hum (50Hz / 60Hz)...")

    # Remove 50Hz system hum + harmonics (India, Europe, etc.)
    for freq in config.HUM_50HZ_FREQUENCIES:
        b, a = signal.iirnotch(freq, Q=config.HUM_NOTCH_Q, fs=sr)
        y = signal.filtfilt(b, a, y)

    # Remove 60Hz system hum + harmonics (USA, Canada, etc.)
    for freq in config.HUM_60HZ_FREQUENCIES:
        b, a = signal.iirnotch(freq, Q=config.HUM_NOTCH_Q, fs=sr)
        y = signal.filtfilt(b, a, y)

    print("      ✅ Electrical hum removed")
    return y


# ══════════════════════════════════════════════════════════════
# NOISE REMOVAL: Fan, AC, Background Noise
# ══════════════════════════════════════════════════════════════

def remove_background_noise(y: np.ndarray, sr: int, noise_level: str = "medium") -> np.ndarray:
    """
    Remove background noise (fan, AC, wind, room tone) from audio.

    HOW IT WORKS:
      1. Takes the first N seconds of audio as a "noise fingerprint"
         (this should be room noise with NO talking)
      2. Uses spectral subtraction to remove that noise pattern
         throughout the entire audio
      3. Optionally runs a second pass for non-stationary noise

    ⚠️  IMPORTANT: The first 0.8 seconds of your video MUST be
        background noise only (no talking). This is how the algorithm
        learns what noise to remove.

    Args:
        y           : audio signal
        sr          : sample rate
        noise_level : "low" / "medium" / "high" — controls strength

    Returns:
        audio with background noise removed

    To customize:
        Edit NOISE_REDUCTION settings in config.py
        Edit NOISE_PROFILE_SECONDS in config.py
    """
    print(f"[3/9] 🔇 Removing background noise (level={noise_level})...")

    # Load settings for chosen noise level from config
    cfg = config.NOISE_REDUCTION[noise_level]
    prop = cfg["prop_decrease"]

    # ── Noise Profile ──────────────────────────────────────────
    # Extract first N seconds as the noise fingerprint
    # These samples teach the algorithm what "noise" sounds like
    noise_samples = min(
        int(sr * config.NOISE_PROFILE_SECONDS),
        len(y) // 10    # never use more than 10% of total audio
    )
    noise_clip = y[:noise_samples]

    # ── Pass 1: Stationary Noise ───────────────────────────────
    # Handles constant noise: fan hum, AC, fridge, TV static
    y = nr.reduce_noise(
        y=y,
        sr=sr,
        y_noise=noise_clip,
        prop_decrease=prop,
        stationary=True,                            # constant noise model
        n_fft=config.NOISE_FFT_SIZE,
        win_length=config.NOISE_WIN_LENGTH,
        hop_length=config.NOISE_HOP_LENGTH,
        freq_mask_smooth_hz=150,                    # smooth freq mask edges
        time_mask_smooth_ms=40,                     # smooth time mask edges
    )
    print(f"      Pass 1 complete (stationary, prop={prop:.0%})")

    # ── Pass 2: Non-Stationary Noise ──────────────────────────
    # Handles variable noise: traffic, crowd, wind gusts
    if cfg["two_pass"]:
        pass2_prop = cfg.get("pass2_prop", prop * 0.55)
        y = nr.reduce_noise(
            y=y,
            sr=sr,
            prop_decrease=pass2_prop,
            stationary=False,                       # adaptive noise model
            n_fft=config.NOISE_FFT_SIZE,
            win_length=config.NOISE_WIN_LENGTH,
            hop_length=config.NOISE_HOP_LENGTH,
            freq_mask_smooth_hz=400,
            time_mask_smooth_ms=60,
        )
        print(f"      Pass 2 complete (non-stationary, prop={pass2_prop:.0%})")

    print("      ✅ Background noise removed")
    return y
