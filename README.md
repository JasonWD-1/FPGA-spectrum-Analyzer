# FPGA-spectrum-Analyzer
I am building a spectrum analyzer on an FPGA. An RTL-SDR picks up radio signals, a Zynq board does the FFT in hardware, and we display the spectrum and waterfall over HDMI. We're building it in small milestones, starting with a Python model and simulation, then moving onto the board.

## Live display
`sw/live_spectrum.py` shows the raw I/Q samples and the live averaged spectrum from an RTL-SDR dongle. It is the same code as the standalone [live-spectrum](https://github.com/JasonWD-1/live-spectrum) repo. Usage and Windows setup instructions (including the RTL-SDR driver and DLLs) are there.

Install the Python dependencies with `pip install -r requirements.txt`, then run `python sw/live_spectrum.py`.
