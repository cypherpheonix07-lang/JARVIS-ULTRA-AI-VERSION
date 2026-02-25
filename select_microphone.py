"""Microphone Device Selector for JARVIS"""
import pyaudio

print("=" * 60)
print("JARVIS Microphone Device Selector")
print("=" * 60)
print()

p = pyaudio.PyAudio()

print(f"Found {p.get_device_count()} audio devices:\n")

# List all input devices
input_devices = []
for i in range(p.get_device_count()):
    device = p.get_device_info_by_index(i)
    if device['maxInputChannels'] > 0:  # Only show input devices
        input_devices.append((i, device))
        is_default = " (DEFAULT)" if i == p.get_default_input_device_info()['index'] else ""
        print(f"[{i}] {device['name']}{is_default}")
        print(f"     Channels: {device['maxInputChannels']}")
        print(f"     Sample Rate: {device['defaultSampleRate']}")
        print()

p.terminate()

print("=" * 60)
print("RECOMMENDATION:")
print("=" * 60)
default_idx = p .get_default_input_device_info()['index'] if input_devices else None
if default_idx is not None:
    print(f"Use device index: {default_idx}")
    print("This is your system's default microphone.")
else:
    print("No default microphone found!")
    if input_devices:
        print(f"Try using device index: {input_devices[0][0]}")

print()
print("To use a specific microphone in JARVIS:")
print("1. Edit main.py")
print("2. Find line: mic.open(rate=16000, channels=1, ...)")
print("3. Add: input_device_index=<number>")
print()

input("Press Enter to exit...")
