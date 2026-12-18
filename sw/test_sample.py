from rtl_tools import sample_rtl, plot_block

SAMPLE_RATE = 2.4e6
CENTER_FREQ = 105e6         # Fm channel here 
FFT_SIZE = 1024

def main():
    samples = sample_rtl(FFT_SIZE, SAMPLE_RATE, CENTER_FREQ)
    plot_block(samples, SAMPLE_RATE, FFT_SIZE, CENTER_FREQ)


if __name__ == "__main__":
    main()