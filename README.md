# FPGA Spectrum Analyzer

I am building a spectrum analyzer on an FPGA. An RTL-SDR picks up radio signals, a Zynq board (ALINX AX7010) does the FFT in hardware, and the spectrum and waterfall are displayed over HDMI. I'm building it in small milestones, starting with a Python model and simulation, then moving onto the board.

![Model output for an FM broadcast capture: raw samples, averaged spectrum, and waterfall](docs/figures/rtl-sdr-output.png)

*Python model output for a 27 ms RTL-SDR capture centered at 106.5 MHz. The peaks are FM broadcast stations.*

## Status

| Stage | State |
|---|---|
| Python reference model | Done |
| Live display in Python | Done |
| Fixed-point model | Next |
| FPGA design (RTL) | Not started |

## How it works

```mermaid
flowchart LR
    A["RTL-SDR or<br/>synthetic signal"] --> B["Split into<br/>1024-sample frames"]
    B --> C["Blackman<br/>window"]
    C --> D["FFT"]
    D --> E["Power"]
    E --> F["Average<br/>over frames"]
    F --> G["Convert to dB"]
    E --> G
    G --> H["Spectrum +<br/>waterfall"]
```

At 2.4 MSPS, a 1024-point FFT covers 2.4 MHz with bins about 2.34 kHz wide. The averaged frames make the spectrum, and the individual frames make the rows of the waterfall.

Today this whole chain runs in Python. The model saves the output of every stage, so each FPGA block can be checked against it as it gets built.

## Running the model

Install the Python dependencies:

```
pip install -r requirements.txt
```

Make some input data. The synthetic signal doesn't need any hardware:

```
python sw/test_synthetic.py    # known test tones plus noise
python sw/capture.py           # real samples, needs an RTL-SDR
```

Then run the model and pick a capture from the list:

```
python sw/ideal_model.py
```

It plots the result and saves each stage to `model/ideal_output/`.

## Live display

`sw/live_spectrum.py` shows the raw I/Q samples, the averaged spectrum, and a waterfall live from an RTL-SDR:

```
python sw/live_spectrum.py
```

It is the same code as the standalone [live-spectrum](https://github.com/JasonWD-1/live-spectrum) repo, which has the Windows setup instructions for the RTL-SDR driver and DLLs. `capture.py` needs the same setup.

## Repo layout

| Folder | Contents |
|---|---|
| `sw/` | Python model, capture script, test signal generator, live display |
| `model/` | Captures and saved model outputs (generated locally, not committed) |
| `hw/` | FPGA source, testbenches, constraints, and scripts (empty until the RTL work starts) |
| `docs/` | Figures and write-ups |

## Roadmap

1. Fixed-point model
2. First RTL blocks: window multiplier, power, averaging
3. FFT block, simulated and checked against the model
4. Display path: dB conversion, waterfall buffer, HDMI output
5. System integration: streaming RTL-SDR samples to the FPGA

## License

MIT
