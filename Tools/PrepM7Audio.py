"""Convert and trim CC0 firearm wavs into Unreal-ready 48 kHz 16-bit files."""
import array
import math
import wave
from pathlib import Path

SRC = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\sfx")
DST = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\AssetDownloads\sfx_ready")
DST.mkdir(parents=True, exist_ok=True)

JOBS = [
    ("A_42P.wav", "SW_M1911_Fire_Near.wav", 2.2, 0.02),
    ("A_34P.wav", "SW_M1911_Fire_Far.wav", 2.4, 0.02),
    ("V_27P.wav", "SW_Revolver_Fire_Near.wav", 2.2, 0.02),
    ("V_22P.wav", "SW_Revolver_Fire_Far.wav", 2.4, 0.02),
    ("K_22P.wav", "SW_Shotgun_Fire_Near.wav", 2.4, 0.02),
    ("K_17P.wav", "SW_Shotgun_Fire_Far.wav", 2.6, 0.02),
    ("C_28P.wav", "SW_Rifle_Fire_Near.wav", 2.2, 0.02),
    ("C_31P.wav", "SW_Rifle_Fire_Far.wav", 2.4, 0.02),
    ("A_5.wav", "SW_M1911_ReloadOut.wav", 0.9, 0.01),
    ("A_4.wav", "SW_M1911_ReloadIn.wav", 1.4, 0.01),
    ("A_9.wav", "SW_M1911_ReloadSlide.wav", 1.1, 0.01),
    ("A_24.wav", "SW_M1911_Reload.wav", 0.78, 0.01),
    ("A_19.wav", "SW_M1911_Empty.wav", 0.7, 0.01),
    ("A_31.wav", "SW_M1911_Equip.wav", 0.9, 0.01),
    ("A_30.wav", "SW_M1911_Holster.wav", 0.8, 0.01),
    ("V_0.wav", "SW_Revolver_ReloadOpen.wav", 1.2, 0.01),
    ("V_2.wav", "SW_Revolver_Reload.wav", 2.2, 0.01),
    ("V_1.wav", "SW_Revolver_ReloadClose.wav", 1.1, 0.01),
    ("V_5.wav", "SW_Revolver_Empty.wav", 0.8, 0.01),
    ("V_4.wav", "SW_Revolver_Equip.wav", 0.9, 0.01),
    ("K_13.wav", "SW_Shotgun_ReloadShell.wav", 1.3, 0.01),
    ("K_3.wav", "SW_Shotgun_Reload.wav", 2.4, 0.01),
    ("K_6.wav", "SW_Shotgun_ReloadPump.wav", 1.4, 0.01),
    ("K_7.wav", "SW_Shotgun_Empty.wav", 0.8, 0.01),
    ("C_11.wav", "SW_Rifle_ReloadOut.wav", 0.9, 0.01),
    ("C_10.wav", "SW_Rifle_ReloadIn.wav", 0.9, 0.01),
    ("C_2.wav", "SW_Rifle_Reload.wav", 1.6, 0.01),
    ("C_7.wav", "SW_Rifle_Empty.wav", 0.7, 0.01),
]


def read_wav(path):
    with wave.open(str(path), "rb") as wav:
        channels = wav.getnchannels()
        rate = wav.getframerate()
        width = wav.getsampwidth()
        frames = wav.readframes(wav.getnframes())
    if width == 2:
        samples = array.array("h")
        samples.frombytes(frames)
        scale = 32768.0
        data = [s / scale for s in samples]
    elif width == 3:
        data = []
        for i in range(0, len(frames), 3):
            value = frames[i] | (frames[i + 1] << 8) | (frames[i + 2] << 16)
            if value >= 0x800000:
                value -= 0x1000000
            data.append(value / 8388608.0)
    elif width == 4:
        samples = array.array("i")
        samples.frombytes(frames)
        data = [s / 2147483648.0 for s in samples]
    else:
        raise RuntimeError("unsupported width " + str(width) + " for " + path.name)
    if channels == 2:
        mono = [(data[i] + data[i + 1]) * 0.5 for i in range(0, len(data), 2)]
    else:
        mono = data
    return mono, rate


def resample(samples, src_rate, dst_rate=48000):
    if src_rate == dst_rate:
        return samples
    ratio = src_rate / float(dst_rate)
    out_len = int(len(samples) / ratio)
    out = []
    last = len(samples) - 1
    for i in range(out_len):
        pos = i * ratio
        left = int(pos)
        right = min(left + 1, last)
        frac = pos - left
        out.append(samples[left] * (1.0 - frac) + samples[right] * frac)
    return out


def onset_index(samples, rate, threshold):
    window = max(1, int(rate * 0.004))
    for i in range(0, len(samples) - window, window):
        peak = max(abs(v) for v in samples[i:i + window])
        if peak >= threshold:
            return max(0, i - int(rate * 0.012))
    return 0


def fade(samples, rate, fade_in=0.004, fade_out=0.08):
    n_in = min(len(samples), int(rate * fade_in))
    n_out = min(len(samples), int(rate * fade_out))
    for i in range(n_in):
        samples[i] *= i / float(n_in)
    for i in range(n_out):
        samples[-1 - i] *= i / float(n_out)
    return samples


def normalize(samples, peak=0.89):
    current = max((abs(v) for v in samples), default=0.0)
    if current <= 1e-6:
        return samples
    gain = peak / current
    return [max(-1.0, min(1.0, v * gain)) for v in samples]


def write_wav(path, samples, rate=48000):
    pcm = array.array("h", [int(max(-1.0, min(1.0, v)) * 32767.0) for v in samples])
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(pcm.tobytes())


def process(src_name, dst_name, keep_seconds, threshold):
    src = SRC / src_name
    samples, rate = read_wav(src)
    samples = resample(samples, rate, 48000)
    start = onset_index(samples, 48000, threshold)
    end = min(len(samples), start + int(48000 * keep_seconds))
    clip = samples[start:end]
    clip = fade(clip, 48000)
    clip = normalize(clip)
    write_wav(DST / dst_name, clip)
    print(dst_name, "from", src_name, "dur", round(len(clip) / 48000.0, 3), "start", round(start / 48000.0, 3))


if __name__ == "__main__":
    for job in JOBS:
        process(*job)
    print("ready", len(list(DST.glob("*.wav"))))
