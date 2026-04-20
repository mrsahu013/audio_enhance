"""
utils.py — Shared Helper Functions
====================================
Low-level DSP utilities used across all modules.
Import these in any module that needs signal processing.
"""

import numpy as np
from scipy import signal
from scipy.ndimage import uniform_filter1d


def apply_filter(data: np.ndarray, b: np.ndarray, a: np.ndarray) -> np.ndarray:
    """
    Apply a zero-phase digital filter (no phase distortion).
    Uses forward-backward filtering (filtfilt) for clean results.

    Args:
        data : input audio signal (numpy array)
        b    : filter numerator coefficients
        a    : filter denominator coefficients

    Returns:
        filtered audio signal
    """
    return signal.filtfilt(b, a, data)


def compute_rms_frames(y: np.ndarray, sr: int, frame_sec: float = 0.02):
    """
    Compute RMS (Root Mean Square) energy for each audio frame.
    RMS = measure of loudness per frame.

    Args:
        y         : audio signal
        sr        : sample rate (Hz)
        frame_sec : frame length in seconds (default 20ms)

    Returns:
        rms      : numpy array of RMS values per frame
        frame_len: frame length in samples
        hop      : hop size in samples
    """
    frame_len = int(sr * frame_sec)
    hop = frame_len // 2
    rms_vals = []
    for i in range(0, len(y) - frame_len, hop):
        frame = y[i : i + frame_len]
        rms_vals.append(np.sqrt(np.mean(frame ** 2)))
    return np.array(rms_vals, dtype=np.float32), frame_len, hop


def upsample_envelope(
    env: np.ndarray,
    target_len: int,
    smooth_ms: float,
    sr: int,
    hop: int
) -> np.ndarray:
    """
    Upsample a frame-level gain envelope to sample-level length.
    Applies smoothing to prevent clicks and zipper noise.

    Args:
        env        : frame-level envelope (e.g. gain values per frame)
        target_len : target number of samples (audio length)
        smooth_ms  : smoothing window in milliseconds
        sr         : sample rate
        hop        : hop size used when creating the envelope

    Returns:
        sample-level envelope as float32 numpy array
    """
    smooth_frames = max(1, int(smooth_ms * sr / (1000 * hop)))
    env_smooth = uniform_filter1d(env, size=smooth_frames)
    return np.interp(
        np.linspace(0, len(env_smooth), target_len),
        np.arange(len(env_smooth)),
        env_smooth,
    ).astype(np.float32)


def make_bandpass(sr: int, low_hz: float, high_hz: float, order: int = 4):
    """
    Create a Butterworth bandpass filter.

    Args:
        sr     : sample rate
        low_hz : lower cutoff frequency in Hz
        high_hz: upper cutoff frequency in Hz
        order  : filter order (higher = steeper rolloff)

    Returns:
        b, a filter coefficients
    """
    nyq = sr / 2
    low  = max(0.001, low_hz  / nyq)
    high = min(0.999, high_hz / nyq)
    return signal.butter(order, [low, high], btype="band")


def make_highpass(sr: int, cutoff_hz: float, order: int = 4):
    """
    Create a Butterworth high-pass filter.

    Args:
        sr        : sample rate
        cutoff_hz : cutoff frequency in Hz
        order     : filter order

    Returns:
        b, a filter coefficients
    """
    nyq = sr / 2
    cutoff = max(0.001, min(0.999, cutoff_hz / nyq))
    return signal.butter(order, cutoff, btype="high")


def make_lowpass(sr: int, cutoff_hz: float, order: int = 4):
    """
    Create a Butterworth low-pass filter.

    Args:
        sr        : sample rate
        cutoff_hz : cutoff frequency in Hz
        order     : filter order

    Returns:
        b, a filter coefficients
    """
    nyq = sr / 2
    cutoff = max(0.001, min(0.999, cutoff_hz / nyq))
    return signal.butter(order, cutoff, btype="low")


def safe_clip(y: np.ndarray, ceiling: float = 0.98) -> np.ndarray:
    """
    Clip audio to prevent digital clipping.

    Args:
        y       : audio signal
        ceiling : maximum absolute value (default 0.98 = safe headroom)

    Returns:
        clipped audio signal
    """
    return np.clip(y, -ceiling, ceiling)
