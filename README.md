# 🎙️ Professional Video Audio Enhancer v3.0

> **Human voice always 100% preserved · Studio-quality tone · No ducking · No clipping · Broadcast standard loudness**

---

## 📌 What This Tool Does

This tool takes **any video file** and professionally enhances its audio — like a recording studio.

| Problem in Your Video | What This Tool Does |
|-----------------------|---------------------|
| 🌀 Fan / AC noise in background | ✅ Removes it completely |
| ⚡ Electrical buzz / hum | ✅ Removes 50Hz / 60Hz hum |
| 🔈 Voice sounds too quiet | ✅ Lifts voice to consistent loud level |
| 📉 Volume drops in some parts | ✅ Auto-levels entire video evenly |
| 🎙️ Voice sounds flat / dull | ✅ Adds warm professional studio tone |
| 📢 Audio too loud / clipping | ✅ Broadcast limiter prevents distortion |

---

## 💻 System Requirements

- **Python:** 3.8 or higher
- **OS:** Windows / Mac / Linux
- **RAM:** Minimum 4GB (8GB recommended for long videos)
- **FFmpeg:** Required by moviepy

---

## 📦 Installation — Step by Step

### Step 1 — Check Python is installed
```bash
python --version
# Should show: Python 3.8.x or higher
```

### Step 2 — Install FFmpeg (required for video processing)

**On Ubuntu / Debian Linux:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**On Mac:**
```bash
brew install ffmpeg
```

**On Windows:**
Download from https://ffmpeg.org/download.html and add to PATH.

Verify FFmpeg is installed:
```bash
ffmpeg -version
```

### Step 3 — Install all Python packages

```bash
pip install -r requirements.txt
```

Or install manually one by one:

```bash
pip install noisereduce==3.0.3
pip install librosa==0.11.0
pip install soundfile==0.13.1
pip install moviepy==1.0.3
pip install scipy==1.17.1
pip install numpy==2.4.4
pip install pyloudnorm==0.2.0
pip install tqdm==4.67.3
```

> ⚠️ **Important:** Always use `moviepy==1.0.3` exactly.
> Newer versions of moviepy removed `moviepy.editor` which this project uses.

### Step 4 — Verify installation

```bash
python -c "import noisereduce, librosa, soundfile, moviepy, scipy, numpy, pyloudnorm; print('✅ All packages installed successfully!')"
```

If you see `✅ All packages installed successfully!` — you are ready to go!

---

## 📦 Package Details — What Each Package Does

| Package | Version | Why It's Needed |
|---------|---------|-----------------|
| `noisereduce` | 3.0.3 | **Core noise removal** — removes fan, AC, wind using spectral subtraction |
| `librosa` | 0.11.0 | **Audio loading** — reads WAV files into numpy arrays for processing |
| `soundfile` | 0.13.1 | **Audio saving** — writes processed numpy arrays back to WAV files |
| `moviepy` | **1.0.3** | **Video handling** — extracts audio from video and merges it back |
| `scipy` | 1.17.1 | **Signal processing** — all EQ filters, notch filters, compression logic |
| `numpy` | 2.4.4 | **Math engine** — fast array operations for all audio processing |
| `pyloudnorm` | 0.2.0 | **Loudness measurement** — measures and sets LUFS to broadcast standard |
| `tqdm` | 4.67.3 | **Progress bars** — shows processing progress in terminal |

---

## 📁 Project Structure

```
audio_enhancer/
│
├── enhance_audio.py     ← ▶️  MAIN FILE — run this to process a video
├── config.py            ← ⚙️  ALL settings — customize everything here
├── requirements.txt     ← 📦  all Python packages needed
│
├── noise_removal.py     ← removes electrical hum + background noise
├── voice_protection.py  ← detects voice and locks it at 100% volume
├── eq_tone.py           ← shapes voice tone (warm / bright / radio)
├── dynamics.py          ← controls volume consistency + loudness
├── video_io.py          ← reads video / writes output video
└── utils.py             ← shared helper functions used by all modules
```

> 💡 **New to the project?** You only need to work with two files:
> - `enhance_audio.py` — to run the tool
> - `config.py` — to change any settings

---

## ⚡ Quick Start — Run in 1 Command

```bash
# Basic — warm tone, medium noise removal (works for most videos)
python enhance_audio.py --input myvideo.mp4 --output clean.mp4
```

That's it. Your enhanced video will be saved as `clean.mp4`.

---

## 🎛️ All Command Options

```
python enhance_audio.py --input VIDEO --output OUTPUT [options]
```

| Option | Short | Choices | Default | What It Does |
|--------|-------|---------|---------|--------------|
| `--input` | `-i` | any video path | *required* | Your input video file |
| `--output` | `-o` | any file path | *required* | Where to save the enhanced video |
| `--noise-level` | `-n` | `low` `medium` `high` | `medium` | How aggressively to remove noise |
| `--tone` | `-t` | `warm` `bright` `radio` | `warm` | Voice tone / character |
| `--lufs` | `-l` | e.g. `-14.0` | `-14.0` | Target loudness level |

---

## 🎨 Choose Your Voice Tone

| Tone | Best For | How It Sounds |
|------|----------|---------------|
| `--tone warm` | Podcasts, vlogs, storytelling, interviews | Full · Rich · Deep · Broadcast quality |
| `--tone bright` | Tutorials, tech videos, education, demos | Crisp · Clear · Articulate · Present |
| `--tone radio` | News, presentations, announcements | Punchy · Mid-focused · Classic radio |

---

## 🔇 Choose Your Noise Level

| Level | Best For |
|-------|----------|
| `--noise-level low` | Light background noise, good recording conditions |
| `--noise-level medium` | Normal indoor recording with some fan or AC noise *(recommended)* |
| `--noise-level high` | Heavy fan, loud AC unit, traffic noise, outdoor recordings |

---

## 📋 Usage Examples

```bash
# 1. Basic enhancement (default warm tone, medium noise)
python enhance_audio.py --input myvideo.mp4 --output clean.mp4

# 2. Heavy fan noise in background
python enhance_audio.py --input myvideo.mp4 --output clean.mp4 \
    --noise-level high --tone warm

# 3. Tutorial / YouTube tech video
python enhance_audio.py --input tutorial.mp4 --output tutorial_clean.mp4 \
    --tone bright --noise-level medium

# 4. News / presentation style
python enhance_audio.py --input presentation.mp4 --output presentation_clean.mp4 \
    --tone radio --noise-level high

# 5. Podcast — loudness for podcast platforms
python enhance_audio.py --input podcast.mp4 --output podcast_clean.mp4 \
    --tone warm --noise-level medium --lufs -16

# 6. Short form — with all options specified
python enhance_audio.py -i input.mp4 -o output.mp4 -n high -t warm -l -14
```

---

## 🔧 How It Works — Pipeline

Every video goes through these 10 steps in order:

```
Your Video (myvideo.mp4)
        │
        ▼
 ┌─────────────────────────────────────────────────────────────┐
 │ [Step 1]  Extract audio WAV from video          video_io.py │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 2]  Remove 50Hz/60Hz electrical hum  noise_removal.py │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 3]  Remove fan/AC/wind background    noise_removal.py │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 4]  Detect voice → protect at 100%  voice_protect.py  │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 5]  Apply professional studio EQ        eq_tone.py    │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 6]  Harmonic exciter (richness/shine)   eq_tone.py    │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 7]  Upward compression (lift quiet)     dynamics.py   │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 8]  Broadcast limiter (no clipping)     dynamics.py   │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 9]  Loudness normalize (-14 LUFS)       dynamics.py   │
 ├─────────────────────────────────────────────────────────────┤
 │ [Step 10] Merge audio back into video          video_io.py  │
 └─────────────────────────────────────────────────────────────┘
        │
        ▼
Enhanced Video (clean.mp4) ✅
```

---

## ⚙️ Customize Settings — Edit `config.py`

All numbers and settings are in `config.py`. **You never need to edit any other file.**

### 🔊 Make voice louder overall
```python
# config.py
UPCOMP_TARGET_RMS = 0.15    # default: 0.10 — increase for louder voice
UPCOMP_MAX_BOOST  = 6.0     # default: 4.0  — allow more boosting
```

### 🔇 Make noise removal stronger
```python
# config.py
NOISE_REDUCTION = {
    "high": {
        "prop_decrease": 0.97,   # default: 0.92 — increase for heavier noise
        "two_pass": True,
        "pass2_prop": 0.55,
    }
}
```

### 🎚️ Change loudness target
```python
# config.py
TARGET_LUFS = -14.0   # YouTube / Spotify (default)
TARGET_LUFS = -16.0   # Podcasts
TARGET_LUFS = -23.0   # Broadcast TV (EBU R128)
```

### ✨ Add more harmonic richness to voice
```python
# config.py
EXCITER_AMOUNT = 0.28    # default: 0.18 — range: 0.0 (off) to 0.3 (strong)
EXCITER_DRIVE  = 4.0     # default: 3.0  — higher = more harmonics
```

### 🎨 Create your own custom EQ tone
```python
# config.py — add this to EQ_TONES dictionary
EQ_TONES["myvoice"] = {
    "bands": [
        # (filter_type, frequency,      gain,   order)
        ("band",  [150,  280],   -0.20,  2),   # cut muddiness @ 200Hz
        ("band",  [2000, 4000],  +0.60,  3),   # boost clarity @ 3kHz
        ("hp",    8000,          +0.20,  2),   # add air @ 8kHz+
    ]
}
```
Then run: `python enhance_audio.py --tone myvoice --input video.mp4 --output out.mp4`

---

## ⚠️ Important Notes

> **📍 Note 1 — Noise fingerprint**
> The first **0.8 seconds** of your video must be **background noise only** (no talking).
> The tool uses this to learn what noise to remove.
> If you speak at the very start, increase `NOISE_PROFILE_SECONDS` in `config.py`.

> **📍 Note 2 — Voice is always protected**
> `VOICE_REGION_GAIN = 1.0` is hardcoded. Voice is mathematically impossible to reduce.
> The upward compressor only ever applies `gain >= 1.0` (never cuts voice).

> **📍 Note 3 — moviepy version must be 1.0.3**
> Newer moviepy versions removed the `moviepy.editor` module this project uses.
> Always install: `pip install moviepy==1.0.3`

---

## ❓ Troubleshooting

| Error | Fix |
|-------|-----|
| `No module named 'moviepy.editor'` | Run: `pip install moviepy==1.0.3` |
| `No module named 'noisereduce'` | Run: `pip install -r requirements.txt` |
| `FileNotFoundError: ffmpeg` | Install FFmpeg (see Step 2 above) |
| `Video has no audio track` | Your video file has no audio — check source video |
| Output voice sounds robotic | Switch to `--noise-level medium` or `low` |
| Still hearing background noise | Switch to `--noise-level high` |
| Voice sounds too thin | Use `--tone warm` instead of bright/radio |

---

## 🧑‍💻 For Developers — How to Extend

### Add a new processing step
```python
# 1. Write your function in the right module (e.g. dynamics.py)
def my_new_step(y, sr):
    # your processing here
    return y

# 2. Import it in enhance_audio.py
from dynamics import my_new_step

# 3. Add it to the enhance() pipeline
y = my_new_step(y, sr)

# 4. Add config settings to config.py if needed
MY_SETTING = 0.5
```

### Use just one module independently
```python
# Example: only remove noise from a WAV file
import soundfile as sf
from noise_removal import remove_hum, remove_background_noise

y, sr = sf.read("myaudio.wav")
y = remove_hum(y, sr)
y = remove_background_noise(y, sr, noise_level="high")
sf.write("cleaned.wav", y, sr)
```

---

## 📄 License

Free to use, modify, and distribute for personal and commercial projects.