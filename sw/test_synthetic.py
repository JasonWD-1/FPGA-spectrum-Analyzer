import numpy as np
from datetime import datetime
from pathlib import Path    

NUM_SAMPLES = 1024 * 64  #matches capture.py
SAMPLE_RATE = 2.4e6
FFT_SIZE = 1024
COMPLEX_TONE_FREQ = 28e3         # Hz

DATA_DIR = Path(__file__).resolve().parent.parent / "model" / "data"

def make_test_signal(time_axis):
    tone_230khz = .1*np.sin(2 * np.pi * 2.3e5 * time_axis)
    tone_14khz  = .3*np.sin(2 * np.pi * 14e3 * time_axis)
    tone_70khz   = .2*np.sin(2 * np.pi * 7e4 * time_axis)
    tone_offbin = 0.2 * np.exp(1j * 2 * np.pi * 95000 * time_axis)
    complex_tone = .5*np.exp(1j * 2 * np.pi * COMPLEX_TONE_FREQ * time_axis)
    rng = np.random.default_rng(0)
    noise = 0.01 * (rng.normal(size=len(time_axis)) + 1j * rng.normal(size=len(time_axis)))
    return tone_230khz + tone_14khz + tone_70khz + complex_tone+ tone_offbin+noise

def main():
    t = np.arange(NUM_SAMPLES) / SAMPLE_RATE      # time axis in seconds
    DATA_DIR.mkdir(parents=True, exist_ok=True)   # create the folder if missing
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = DATA_DIR / f"{timestamp}_synthetic.npz"

    samples = make_test_signal(t)

    np.savez(filename,sample_rate = SAMPLE_RATE, center_freq=0, gain=0,samples=samples.astype(np.complex64))
    print(f"saved {len(samples)} samples to {filename}")

if __name__ == "__main__":
    main()