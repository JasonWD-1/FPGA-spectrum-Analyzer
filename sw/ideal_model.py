from rtl_tools import plot_block, compute_spectrum
import numpy as np 
from pathlib import Path
from pynput import keyboard

FFT_SIZE = 1024



DATA_DIR = Path(__file__).resolve().parent.parent / "model" / "data"
captures = sorted(DATA_DIR.glob("*.npz"))

print('Select the file you would like to see the spectrum for ')
for i, capture in enumerate(captures):
    print( f"#{i} {capture.name}") 

choice = input("Enter a number: ")
print(f"You typed: {choice!r}")

selected_capture = np.load(captures[int(choice)])
SAMPLE_RATE = float(selected_capture["sample_rate"])
CENTER_FREQ = float(selected_capture["center_freq"])
GAIN = float(selected_capture["gain"])
samples = selected_capture["samples"]

plot_block(samples,SAMPLE_RATE,len(samples),CENTER_FREQ)


# right now this plots the whole sample, it dosnt average the frames so the 
# signal is unclear. What kind of averaging? 
# Also does not window the samples,
# should add a window  in 'ideal model' so 
# we can see the seperate steps when implimented on the fpga
# - Keep N (1024) 'frame size' as a variable; the ideal model and the FPGA must use the same N,
#   window and scaling.