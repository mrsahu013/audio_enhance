"""
eq_tone.py — Professional Studio EQ & Harmonic Exciter
========================================================
Shapes the TONE of the voice to sound professional and broadcast-quality.

TWO MODULES:
  1. studio_eq()        — Multi-band EQ with 3 voice tone presets
  2. harmonic_exciter() — Adds richness, warmth and "presence" to voice

EQ TONE PRESETS (selectable via --tone flag):
  warm   → Full, rich, deep voice (podcasts, storytelling, vlogs)
  bright → Clear, crisp, articulate (tutorials, tech, education)
  radio  → Classic broadcast punch (news, presentations, interviews)

HOW EQ WORKS:
  Each "band" is a frequency range with a boost (+) or cut (-).
  Example: boosting 2-4kHz makes voice sound clearer and more present.
  All bands are defined in config.py — change values there freely.

HOW EXCITER WORKS:
  The exciter adds subtle harmonic distortion in the 2-8kHz range.
  This is what gives professional studio voices their "shine" and
  "presence" — it's used in virtually every broadcast recording.
"""

import numpy as np
from scipy import signal

import config
from utils import apply_filter, make_highpass, make_lowpass, make_bandpass, safe_clip


# ══════════════════════════════════════════════════════════════
# STUDIO EQ
# ══════════════════════════════════════════════════════════════

def studio_eq(y: np.ndarray, sr: int, tone: str = "warm") -> np.ndarray:
    """
    Apply professional multi-band EQ to shape voice tone.

    The EQ runs in two stages:
      1. Always-applied filters (high-pass, low-shelf cut)
      2. Tone-specific filters (warm / bright / radio)

    Args:
        y    : audio signal
        sr   : sample rate
        tone : "warm" / "bright" / "radio"  (defined in config.py)

    Returns:
        tone-shaped audio signal

    To customize:
        Edit EQ_TONES in config.py to change any EQ band
        Add new tones by adding a new key to EQ_TONES dict
    """
    print(f"[5/9] 🎚️  Studio EQ — tone: {tone}")

    # ── Stage 1: Always-applied EQ ────────────────────────────
    # High-pass @ 90Hz: cuts ALL rumble/wind below human voice range
    b, a = make_highpass(sr, 90, order=5)
    y = apply_filter(y, b, a)

    # Low-shelf cut: reduce sub-bass mud (below 120Hz, -35%)
    b, a = make_highpass(sr, 120, order=2)
    lf_mud = y - apply_filter(y, b, a)
    y = y - 0.35 * lf_mud

    # ── Stage 2: Tone-specific EQ ─────────────────────────────
    if tone not in config.EQ_TONES:
        print(f"      ⚠️  Unknown tone '{tone}', using 'warm'")
        tone = "warm"

    bands = config.EQ_TONES[tone]["bands"]

    for band_type, freq, gain_mult, order in bands:
        if band_type == "hp":
            # High-pass: used to cut below a frequency
            b, a = make_highpass(sr, freq, order=order)
            if gain_mult is None:
                # Pure high-pass cut (remove everything below)
                y = apply_filter(y, b, a)
            else:
                # Shelf-style: extract the band and scale it
                band_signal = y - apply_filter(y, b, a)
                y = y + gain_mult * band_signal

        elif band_type == "band":
            low_hz, high_hz = freq
            b, a = make_bandpass(sr, low_hz, high_hz, order=order)
            band_signal = apply_filter(y, b, a)
            y = y + gain_mult * band_signal

        elif band_type == "lp":
            b, a = make_lowpass(sr, freq, order=order)
            band_signal = y - apply_filter(y, b, a)
            y = y + gain_mult * band_signal

    # ── Final: Low-pass @ 18kHz ───────────────────────────────
    # Remove ultrasonic harshness above human hearing range
    b, a = make_lowpass(sr, config.EQ_ALWAYS_LOWPASS_HZ, order=4)
    y = apply_filter(y, b, a)

    y = safe_clip(y, ceiling=1.0)
    print(f"      ✅ EQ applied ({len(bands)} tone bands)")
    return y


# ══════════════════════════════════════════════════════════════
# HARMONIC EXCITER
# ══════════════════════════════════════════════════════════════

def harmonic_exciter(y: np.ndarray, sr: int) -> np.ndarray:
    """
    Add harmonic richness and shine to the voice.

    HOW IT WORKS:
      1. Extract the 2-8kHz band (where voice "presence" lives)
      2. Apply soft saturation (tanh) to generate harmonics
      3. Filter harmonics to stay in the 3-12kHz "air" range
      4. Mix back into original audio at a subtle level

    This is the secret behind why professional studio voices sound
    "alive" and "present" rather than flat and thin.

    Args:
        y  : audio signal
        sr : sample rate

    Returns:
        audio with added harmonic richness

    To customize:
        Edit EXCITER_* settings in config.py
        EXCITER_AMOUNT: 0.0=off, 0.1=subtle, 0.2=noticeable, 0.3=strong
        EXCITER_DRIVE:  higher = more harmonics (try 2.0–5.0)
    """
    print(f"[6/9] ✨ Harmonic exciter (amount={config.EXCITER_AMOUNT})...")

    # ── Step 1: Extract the presence band ──────────────────────
    b, a = make_bandpass(
        sr,
        config.EXCITER_INPUT_LOW,
        config.EXCITER_INPUT_HIGH,
        order=3
    )
    presence_band = apply_filter(y, b, a)

    # ── Step 2: Soft saturation → generates harmonics ──────────
    # tanh() clips signal softly, producing 2nd + 3rd harmonics
    # Unlike hard clipping, tanh sounds musical and warm
    harmonics = np.tanh(presence_band * config.EXCITER_DRIVE) * 0.5

    # ── Step 3: Filter harmonics to useful range ───────────────
    # Keep only the harmonics in the "air" band (3-12kHz)
    b2, a2 = make_bandpass(
        sr,
        config.EXCITER_OUTPUT_LOW,
        config.EXCITER_OUTPUT_HIGH,
        order=2
    )
    harmonics_filtered = apply_filter(harmonics, b2, a2)

    # ── Step 4: Mix back subtly ────────────────────────────────
    y_excited = y + config.EXCITER_AMOUNT * harmonics_filtered
    y_excited = safe_clip(y_excited, ceiling=1.0)

    print(f"      ✅ Harmonics added (drive={config.EXCITER_DRIVE}, amount={config.EXCITER_AMOUNT})")
    return y_excited
