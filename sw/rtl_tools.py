import numpy as np
import matplotlib.pyplot as plt

def sample_rtl(num_samples=1024, sample_rate=2.4e6, center_freq=100e6):
    from rtlsdr import RtlSdr          # imported here so scripts work without a dongle
    sdr = RtlSdr()
    try:
        sdr.sample_rate = sample_rate
        sdr.center_freq = center_freq
        sdr.gain = 'auto'
        sdr.read_samples(4096)          # throw away: tuner/AGC settling
        samples = sdr.read_samples(num_samples)
    finally:
        sdr.close()                     # always release the dongle
    return samples


def compute_spectrum(signal, sample_rate, fft_size=1024):
    block    = signal[:fft_size]
    spectrum = np.fft.fftshift(np.fft.fft(block))
    freqs    = np.fft.fftshift(np.fft.fftfreq(fft_size, 1 / sample_rate))
    mag_db   = 20 * np.log10(np.abs(spectrum) + 1e-12)
    return spectrum, freqs, mag_db


def plot_block(signal, sample_rate, fft_size=1024, center_freq=0.0,unit_scale=1e6, unit_label='MHz'):
    spectrum, freqs, mag_db = compute_spectrum(signal, sample_rate, fft_size)
    time_axis = np.arange(fft_size) / sample_rate
    block = signal[:fft_size]

    fig, (ax_time, ax_freq) = plt.subplots(2, 1, figsize=(10, 8))

    ax_time.plot(time_axis, block.real, 'r', label='I (real)')
    ax_time.plot(time_axis, block.imag, 'b', label='Q (imag)')
    ax_time.set_xlabel('Time (s)')
    ax_time.set_ylabel('Amplitude')
    ax_time.set_title('Before FFT: one block')
    ax_time.legend()

    ax_freq.plot((freqs + center_freq) / 1e6, mag_db)
    ax_freq.set_xlabel('Frequency (MHz)')
    ax_freq.set_ylabel('Magnitude (dB)')
    ax_freq.set_title('After FFT')
    ax_freq.grid(True)

    plt.tight_layout()
    plt.show()