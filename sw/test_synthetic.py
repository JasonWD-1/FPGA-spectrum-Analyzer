import numpy as np
from rtl_tools import plot_block

SAMPLE_RATE = 1000             # Hz (arbitrary, this is a fake signal)
FFT_SIZE = 1024
COMPLEX_TONE_FREQ = 56         # Hz


def make_test_signal(time_axis):
    tone_100hz = np.sin(2 * np.pi * 100 * time_axis)
    tone_50hz  = np.sin(2 * np.pi * 50 * time_axis)
    tone_5hz   = np.sin(2 * np.pi * 5 * time_axis)
    complex_tone = np.exp(1j * 2 * np.pi * COMPLEX_TONE_FREQ * time_axis)
    return tone_100hz + tone_50hz + tone_5hz + complex_tone


def main():
    t = np.arange(FFT_SIZE) / SAMPLE_RATE
    signal = make_test_signal(t)
    plot_block(signal, SAMPLE_RATE, FFT_SIZE, unit_scale=1, unit_label='Hz')


if __name__ == "__main__":
    main()