from rtl_tools import plot_block, compute_spectrum
import numpy as np 
from pathlib import Path
from pynput import keyboard
import matplotlib.pyplot as plt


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

window=np.hanning(FFT_SIZE)
time_axis = np.arange(FFT_SIZE) / SAMPLE_RATE
frame_count=0
total_windowed_frame=0
total_spectrum=0
for n in range(0,len(selected_capture["samples"])-FFT_SIZE+1,FFT_SIZE):
    frame_count=frame_count+1
    frame = samples[n : n+FFT_SIZE]
    windowed_frame=frame*window
    total_windowed_frame=total_windowed_frame+windowed_frame
    frame_spectrum, freqs, _ = compute_spectrum(windowed_frame, SAMPLE_RATE, FFT_SIZE)    
    total_spectrum = total_spectrum+(np.abs(frame_spectrum)**2) 


averaged_windowed_frame = total_windowed_frame/frame_count
averaged_spectrum = total_spectrum/frame_count
averaged_magnititude_dec = (20*np.log10(np.abs(averaged_spectrum)/np.sum(window)**2+1e-12))

#plot samples and spectrum 
fig, (ax_time, ax_freq) = plt.subplots(2, 1, figsize=(10, 8))

ax_time.plot(time_axis, averaged_windowed_frame.real, 'r', label='I (real)')
ax_time.plot(time_axis, averaged_windowed_frame.imag, 'b', label='Q (imag)')
ax_time.set_xlabel('Time (s)')
ax_time.set_ylabel('Amplitude')
ax_time.set_title('Before FFT: one block')
ax_time.legend()

ax_freq.plot((freqs + CENTER_FREQ) / 1e6, averaged_magnititude_dec)
ax_freq.set_xlabel('Frequency (MHz)')
ax_freq.set_ylabel('Magnitude (dB)')
ax_freq.set_title('After FFT')
ax_freq.grid(True)
plot_block(samples,SAMPLE_RATE,len(samples),CENTER_FREQ)
plt.show()


# right now this plots the whole sample, it dosnt average the frames so the 
# signal is unclear. What kind of averaging? 
# Also does not window the samples,
# should add a window  in 'ideal model' so 
# we can see the seperate steps when implimented on the fpga
# - Keep N (1024) 'frame size' as a variable; the ideal model and the FPGA must use the same N,
#   window and scaling.36