# 🎙️ Professional Video Audio Enhancer v3.0

> Voice always 100% preserved · Studio tone · No ducking · No clipping

---

## 📁 Project Structure

```
audio_enhancer/
│
├── enhance_audio.py    ← MAIN FILE — run this to process a video
├── config.py           ← ALL settings — customize everything here
│
├── noise_removal.py    ← Step 2-3: removes hum + background noise
├── voice_protection.py ← Step 4:   detects & protects voice at 100%
├── eq_tone.py          ← Step 5-6: studio EQ + harmonic exciter
├── dynamics.py         ← Step 7-9: compression + limiter + loudness
├── video_io.py         ← Step 1+10: extract audio / merge into video
└── utils.py            ← shared DSP helper functions
```

---

## ⚡ Quick Start

```bash
# Install dependencies
pip install noisereduce librosa soundfile moviepy==1.0.3 scipy numpy pyloudnorm

# Run with default settings (warm tone, medium noise removal)
python enhance_audio.py --input myvideo.mp4 --output clean.mp4

# Heavy fan/AC noise
python enhance_audio.py --input myvideo.mp4 --output clean.mp4 --noise-level high --tone warm

# Tutorial / tech video voice
python enhance_audio.py --input myvideo.mp4 --output clean.mp4 --tone bright

# Classic broadcast radio sound
python enhance_audio.py --input myvideo.mp4 --output clean.mp4 --tone radio
```

---

## 🎛️ All Options

| Flag | Options | Default | Description |
|------|---------|---------|-------------|
| `--input` / `-i` | any video path | required | Input video file |
| `--output` / `-o` | any path | required | Output video file |
| `--noise-level` / `-n` | `low` `medium` `high` | `medium` | Noise removal strength |
| `--tone` / `-t` | `warm` `bright` `radio` | `warm` | Voice tone style |
| `--lufs` / `-l` | any float | `-14.0` | Target loudness (LUFS) |

### Tone Guide

| Tone | Best For | Sound Character |
|------|----------|-----------------|
| `warm` | Podcasts, vlogs, storytelling | Full, rich, deep, broadcast-quality |
| `bright` | Tutorials, tech, education | Crisp, clear, articulate, present |
| `radio` | News, presentations, interviews | Classic broadcast punch, mid-focused |

### Noise Level Guide

| Level | Use When |
|-------|----------|
| `low` | Good recording environment, light background noise |
| `medium` | Normal indoor recording with some fan/AC noise |
| `high` | Heavy fan, AC, traffic, or wind noise |

---

## ⚙️ Customization — Edit `config.py`

Everything is customizable in `config.py`. No need to touch any other file.

### Common customizations:

**Make noise removal stronger:**
```python
NOISE_REDUCTION = {
    "high": {
        "prop_decrease": 0.97,   # increase from 0.92
        ...
    }
}
```

**Make voice louder overall:**
```python
UPCOMP_TARGET_RMS = 0.15    # increase from 0.10
UPCOMP_MAX_BOOST  = 6.0     # increase from 4.0
```

**Change loudness target (for podcasts):**
```python
TARGET_LUFS = -16.0    # change from -14.0
```

**Add more harmonic richness to voice:**
```python
EXCITER_AMOUNT = 0.28    # increase from 0.18
EXCITER_DRIVE  = 4.0     # increase from 3.0
```

**Create a custom EQ tone:**
```python
EQ_TONES["myvoice"] = {
    "bands": [
        ("band", [150, 280],  -0.20, 2),   # cut lows
        ("band", [2000, 4000], +0.60, 3),  # boost presence
        ("hp",   8000,         +0.20, 2),  # add air
    ]
}
```
Then use: `python enhance_audio.py --tone myvoice ...`

---

## 🔧 Pipeline Details

```
[1]  video_io.py        extract_audio()         Extract WAV from video
[2]  noise_removal.py   remove_hum()            Remove 50Hz/60Hz buzz
[3]  noise_removal.py   remove_background_noise() Remove fan/AC/wind
[4]  voice_protection.py protect_voice()        Detect & protect voice 100%
[5]  eq_tone.py         studio_eq()             Apply tone-specific EQ
[6]  eq_tone.py         harmonic_exciter()      Add richness and shine
[7]  dynamics.py        upward_compressor()     Lift quiet voice sections
[8]  dynamics.py        broadcast_limiter()     Prevent clipping
[9]  dynamics.py        normalize_loudness()    Set LUFS target
[10] video_io.py        merge_audio_into_video() Write final video
```

---

## ⚠️ Important Note

> **The first 0.8 seconds of your video must be background noise only (no talking).**
> This is used as the noise fingerprint. If you talk at the very start, 
> increase `NOISE_PROFILE_SECONDS` in `config.py` or trim your video.

---

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `noisereduce` | Spectral noise subtraction |
| `librosa` | Audio loading and analysis |
| `soundfile` | WAV read/write |
| `moviepy==1.0.3` | Video processing |
| `scipy` | Signal filtering (EQ, compression) |
| `numpy` | Numerical audio processing |
| `pyloudnorm` | True LUFS loudness measurement |
