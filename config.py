"""
config.py — All Tunable Parameters in One Place
================================================
Every number that affects the sound is here.
Change values here — no need to touch any other file.

HOW TO USE:
  - Open this file
  - Change any value you want
  - Run enhance_audio.py — changes apply automatically
"""

# ──────────────────────────────────────────────
# AUDIO SETTINGS
# ──────────────────────────────────────────────
SAMPLE_RATE = 44100          # Hz — do not change unless you know why

# ──────────────────────────────────────────────
# NOISE REMOVAL SETTINGS
# Adjust how aggressively background noise is removed
# ──────────────────────────────────────────────
NOISE_REDUCTION = {
    "low": {
        "prop_decrease": 0.60,    # 60% noise reduction
        "two_pass": False,        # single pass only
    },
    "medium": {
        "prop_decrease": 0.80,    # 80% noise reduction
        "two_pass": True,         # run a second non-stationary pass
        "pass2_prop": 0.44,       # second pass strength (prop * 0.55)
    },
    "high": {
        "prop_decrease": 0.92,    # 92% noise reduction
        "two_pass": True,
        "pass2_prop": 0.51,       # second pass strength
    },
}

NOISE_PROFILE_SECONDS = 0.8   # seconds of audio used as noise fingerprint
                               # ↑ first N seconds of video must be NOISE ONLY (no talking)

NOISE_FFT_SIZE    = 2048       # FFT window size — larger = better freq resolution
NOISE_WIN_LENGTH  = 2048       # window length
NOISE_HOP_LENGTH  = 256        # hop size — smaller = smoother but slower

# ──────────────────────────────────────────────
# DE-HUM SETTINGS
# Removes electrical buzz from power lines
# ──────────────────────────────────────────────
HUM_NOTCH_Q = 30               # Q factor — higher = narrower notch (more precise)

# 50Hz system (India, Europe, Africa, Asia, Australia)
HUM_50HZ_FREQUENCIES = [50, 100, 150, 200, 250]   # fundamental + harmonics

# 60Hz system (USA, Canada, Mexico, Japan)
HUM_60HZ_FREQUENCIES = [60, 120, 180, 240]         # fundamental + harmonics

# ──────────────────────────────────────────────
# VOICE DETECTION SETTINGS
# Controls how voice regions are detected and protected
# ──────────────────────────────────────────────
VOICE_FREQ_LOW_HZ    = 200     # Hz — lower bound of human voice band
VOICE_FREQ_HIGH_HZ   = 4000    # Hz — upper bound of human voice band
VOICE_FRAME_SEC      = 0.02    # 20ms analysis frames
VOICE_NOISE_PERCENTILE = 20    # bottom 20% of RMS = noise floor estimate
VOICE_THRESHOLD_MULT = 5.0     # voice must be 5x louder than noise floor to be detected

VOICE_LOOKAHEAD_MS   = 80      # ms — protect audio this long BEFORE detected voice
VOICE_TAIL_MS        = 200     # ms — protect audio this long AFTER detected voice
                                # ↑ prevents cutting off ends of words/syllables

VOICE_REGION_GAIN    = 1.0     # gain during voice  → 1.0 = 100% (never change this)
SILENCE_REGION_GAIN  = 0.6     # gain during silence → 0.6 = reduce residual noise 40%
VOICE_SMOOTH_MS      = 30      # ms — fade smoothing at voice/silence boundaries

# ──────────────────────────────────────────────
# EQ TONE PRESETS
# Each tone is a list of EQ bands:
#   (band_type, freq_or_[low,high], gain_multiplier)
#   band_type: 'hp'=highpass, 'lp'=lowpass, 'band'=bandpass
#   gain_multiplier: positive = boost, negative = cut
# ──────────────────────────────────────────────

# Always-applied EQ (runs before tone-specific EQ)
EQ_ALWAYS = [
    # (type,   freq/[low,high],  gain,   filter_order)
    ("hp",     90,              None,    5),    # high-pass: remove all rumble below 90Hz
    ("band",   [120, 999999],   -0.35,   2),    # low-shelf cut: reduce sub-bass mud
]

EQ_TONES = {
    "warm": {
        # Description: Full, rich, deep voice — perfect for podcasts & storytelling
        "bands": [
            ("band",  [140,  270],   +0.45,  2),   # body/warmth boost  @ 160-250Hz
            ("band",  [500,  750],   -0.12,  2),   # boxiness cut       @ 600Hz
            ("band",  [2000, 3500],  +0.45,  3),   # presence boost     @ 2.5kHz
            ("hp",    7000,          +0.15,  2),   # air boost          @ 8kHz+
        ]
    },
    "bright": {
        # Description: Clear, articulate, crisp — perfect for tutorials & tech content
        "bands": [
            ("band",  [150,  280],   -0.20,  2),   # low cut            @ 200Hz
            ("band",  [2800, 5000],  +0.70,  3),   # strong presence    @ 3-5kHz
            ("band",  [5000, 7000],  +0.40,  2),   # definition         @ 5-7kHz
            ("hp",    9000,          +0.30,  2),   # air                @ 10kHz+
        ]
    },
    "radio": {
        # Description: Classic broadcast radio — punchy, mid-focused
        "bands": [
            ("hp",    180,           None,   4),   # hard low cut       @ 180Hz
            ("band",  [900,  3200],  +0.70,  3),   # mid presence boost @ 1-3kHz
            ("band",  [350,  650],   -0.18,  2),   # mud cut            @ 400-600Hz
            ("band",  [5500, 7500],  +0.25,  2),   # soft top           @ 6kHz
        ]
    },
}

EQ_ALWAYS_LOWPASS_HZ = 18000   # final low-pass cutoff — removes harsh ultrasonic noise

# ──────────────────────────────────────────────
# HARMONIC EXCITER SETTINGS
# Adds richness, warmth and "presence" to voice
# ──────────────────────────────────────────────
EXCITER_AMOUNT       = 0.18    # 0.0=off  0.1=subtle  0.2=noticeable  0.3=strong
EXCITER_INPUT_LOW    = 2000    # Hz — excite frequencies above this
EXCITER_INPUT_HIGH   = 8000    # Hz — excite frequencies below this
EXCITER_OUTPUT_LOW   = 3000    # Hz — where to blend the harmonics back in
EXCITER_OUTPUT_HIGH  = 12000   # Hz — upper limit of harmonic blend
EXCITER_DRIVE        = 3.0     # saturation drive — higher = more harmonics generated

# ──────────────────────────────────────────────
# UPWARD COMPRESSOR SETTINGS
# Lifts quiet voice sections — never ducks loud voice
# ──────────────────────────────────────────────
UPCOMP_WINDOW_SEC    = 0.08    # 80ms measurement window
UPCOMP_HOP_SEC       = 0.02    # recalculate every 20ms
UPCOMP_TARGET_RMS    = 0.10    # target RMS level for voice
UPCOMP_MAX_BOOST     = 4.0     # maximum boost = 4x (12 dB) — increase for very quiet voice
UPCOMP_MIN_SIGNAL    = 0.005   # only boost if RMS above this (avoids boosting pure silence)
UPCOMP_SMOOTH_SEC    = 0.30    # 300ms smoothing — prevents pumping artifacts

# ──────────────────────────────────────────────
# BROADCAST LIMITER SETTINGS
# Prevents clipping — transparent, no pumping
# ──────────────────────────────────────────────
LIMITER_CEILING      = 0.95    # peak ceiling (0.95 = -0.45 dBFS — safe headroom)
LIMITER_FRAME_SEC    = 0.005   # 5ms frames — fast enough to catch transients
LIMITER_SMOOTH_MS    = 10      # ms — transition smoothing

# ──────────────────────────────────────────────
# LOUDNESS NORMALIZATION SETTINGS
# ──────────────────────────────────────────────
TARGET_LUFS          = -14.0   # -14 LUFS = YouTube/Spotify standard
                                # -16 LUFS = Podcast standard
                                # -23 LUFS = Broadcast TV standard

# ──────────────────────────────────────────────
# OUTPUT VIDEO SETTINGS
# ──────────────────────────────────────────────
OUTPUT_VIDEO_CODEC   = "libx264"
OUTPUT_AUDIO_CODEC   = "aac"
OUTPUT_AUDIO_BITRATE = "192k"  # increase to "320k" for higher audio quality
