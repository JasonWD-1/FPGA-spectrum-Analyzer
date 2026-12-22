from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

FFT_SIZE = 1024

DATA_DIR = Path(__file__).resolve().parent.parent / "model" / "data"
captures = sorted(DATA_DIR.glob("*.npz"))

if not captures:
    raise SystemExit(f"No .npz captures in {DATA_DIR}. Run sw/capture.py first.")

# choose a capture
print("Select the file you would like to see the spectrum for")
for i, capture in enumerate(captures):
    print(f"#{i} {capture.name}")
choice = input("Enter a number: ").strip()
if not choice.isdigit() or int(choice) >= len(captures):
    raise SystemExit(f"Error: enter a number from 0 to {len(captures) - 1}")

with np.load(captures[int(choice)]) as data:
    sample_rate = float(data["sample_rate"])
    center_freq = float(data["center_freq"])
    samples = data["samples"]

# frame the samples: one row per frame
num_frames = len(samples) // FFT_SIZE
frames = samples[: num_frames * FFT_SIZE].reshape(num_frames, FFT_SIZE)

# window and FFT each frame; bins stay in natural order (0 to N-1) to match the FPGA
window = np.blackman(FFT_SIZE)
windowed_samples = window * frames
spectra = np.fft.fft(windowed_samples, axis=1)

# power per frame, then average over frames; dB is taken last
power = np.abs(spectra) ** 2                       # (num_frames, FFT_SIZE)
averaged_power = power.mean(axis=0)                # (FFT_SIZE,)
scale = np.sum(window) ** 2                        # window normalization (power)
waterfall_db = 10 * np.log10(power / scale + 1e-12)
averaged_db = 10 * np.log10(averaged_power / scale + 1e-12)

# frequency axis: RF frequency = center + baseband offset
offsets_hz = np.fft.fftshift(np.fft.fftfreq(FFT_SIZE, 1 / sample_rate))
freqs_mhz = (offsets_hz + center_freq) / 1e6
time_axis_s = np.arange(FFT_SIZE) / sample_rate
total_ms = num_frames * FFT_SIZE / sample_rate * 1e3

print(f"{num_frames} frames of {FFT_SIZE} samples, fs = {sample_rate:.0f} Hz, fc = {center_freq:.0f} Hz")

# save every stage so each FPGA block can be checked on its own
SAVE_DIR = Path(__file__).resolve().parent.parent / "model" / "ideal_output"
SAVE_DIR.mkdir(parents=True, exist_ok=True)   # create the folder if missing
filename = SAVE_DIR / f"{captures[int(choice)].stem}_ideal_model_output.npz"

np.savez(filename, frames=frames, window=window, windowed_samples=windowed_samples,spectra=spectra, power=power, averaged_power=averaged_power,averaged_db=averaged_db, sample_rate=sample_rate, center_freq=center_freq)
print(f"saved model output to {filename}")

# for display only: reorder bins so frequency runs low -> high
waterfall_db = np.fft.fftshift(waterfall_db, axes=1)   # shift frequency, not time
averaged_db = np.fft.fftshift(averaged_db)


# figure 1: the golden model (raw block, averaged spectrum, waterfall)
fig = plt.figure(figsize=(10, 11), constrained_layout=True)
grid = fig.add_gridspec(3, 2, width_ratios=[40, 1])      # narrow right column holds the colorbar
ax_time = fig.add_subplot(grid[0, 0])
ax_freq = fig.add_subplot(grid[1, 0])
ax_wf = fig.add_subplot(grid[2, 0], sharex=ax_freq)       # waterfall shares the spectrum's frequency axis
ax_cbar = fig.add_subplot(grid[2, 1])

ax_time.plot(time_axis_s * 1e6, frames[0].real, 'r', label='I (real)')
ax_time.plot(time_axis_s * 1e6, frames[0].imag, 'b', label='Q (imag)')
ax_time.set_xlabel('Time (µs)')
ax_time.set_ylabel('Amplitude')
ax_time.set_title('Before FFT: first frame')
ax_time.legend()

ax_freq.plot(freqs_mhz, averaged_db)
ax_freq.set_xlim(freqs_mhz[0], freqs_mhz[-1])
ax_freq.set_ylabel('Power (dBFS)')
ax_freq.set_title(f'Averaged spectrum ({num_frames} frames, Blackman window)')
ax_freq.grid(True)
ax_freq.tick_params(labelbottom=False)                    # frequency labels live on the waterfall below

floor = np.median(averaged_db)                     # color range follows the noise floor
im = ax_wf.imshow(waterfall_db, aspect='auto', cmap='viridis',extent=[freqs_mhz[0], freqs_mhz[-1], total_ms, 0],vmin=floor - 5, vmax=floor + 25)
ax_wf.set_xlabel('Frequency (MHz)')
ax_wf.set_ylabel('Time (ms)')
ax_wf.set_title('Waterfall')
fig.colorbar(im, cax=ax_cbar, label='Power (dBFS)')

# figure 2: for comparison, one FFT of the whole capture (no window, no averaging)
big = np.fft.fftshift(np.fft.fft(samples))
big_db = 20 * np.log10(np.abs(big) / len(samples) + 1e-12)
big_freqs_mhz = (np.fft.fftshift(np.fft.fftfreq(len(samples), 1 / sample_rate)) + center_freq) / 1e6
fig2, ax_big = plt.subplots(figsize=(10, 4))
ax_big.plot(big_freqs_mhz, big_db)
ax_big.set_xlabel('Frequency (MHz)')
ax_big.set_ylabel('Power (dBFS)')
ax_big.set_title(f'One FFT of the whole capture ({len(samples)} samples, no window, no averaging)')
ax_big.grid(True)
fig2.tight_layout()
plt.show()