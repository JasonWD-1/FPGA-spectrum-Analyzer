from datetime import datetime
from pathlib import Path    
import numpy as np
from rtlsdr import RtlSdr

NUM_SAMPLES = 1024 * 64  # 64 frames
SAMPLE_RATE = 2.4e6
CENTER_FREQ = 106.5e6
GAIN = 30
DATA_DIR = Path(__file__).resolve().parent.parent / "model" / "data"

def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)   # create the folder if missing
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    filename = DATA_DIR / f"{timestamp}.npz"

    sdr = RtlSdr()

    try:            # if anything in the sdr throws an error, we still let go of the dongle
        sdr.sample_rate = SAMPLE_RATE
        sdr.center_freq = CENTER_FREQ
        sdr.gain = GAIN
        sdr.read_samples(2048) # discard 
        samples = sdr.read_samples(NUM_SAMPLES)
    finally:    
        sdr.close()

    np.savez(filename,sample_rate = SAMPLE_RATE, center_freq=CENTER_FREQ, gain=GAIN,samples=samples.astype(np.complex64))
    print(f"saved {len(samples)} samples to {filename}")

if __name__ == "__main__":
    main()