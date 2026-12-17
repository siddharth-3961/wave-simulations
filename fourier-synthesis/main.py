from pathlib import Path
import numpy as np
from matplotlib import pyplot as plt


class Wave:
    def __init__(self, func):
        self.func = func

    def compose(self, wave):
        return Wave(lambda t: self.func(t) + wave.func(t))


def WaveFunc(amplitude=1.0, frequency=1.0, phase=0.0):
    return lambda t: amplitude * np.sin(2 * np.pi * frequency * t + np.pi * phase)


def SumWaves(waves):
    return Wave(lambda t: sum(wave.func(t) for wave in waves))


if __name__ == "__main__":
    Fs = 100  # Hz (dt = 0.01 s)
    t = np.arange(0, 5, 1.0 / Fs)

    # 1. Sawtooth wave: sum_{n=1}^{N} (1/n) sin(2*pi*n*f*t)
    sawtooth = SumWaves([Wave(WaveFunc(amplitude=1.0 / n, frequency=n)) for n in range(1, 10)])

    # 2. Square wave: sum_{k=0}^{N} (1/(2k+1)) sin(2*pi*(2k+1)*f*t)
    square = SumWaves([Wave(WaveFunc(amplitude=1.0 / n, frequency=n)) for n in range(1, 18, 2)])

    # 3. Triangle wave: sum_{k=0}^{N} ((-1)^k / (2k+1)^2) sin(2*pi*(2k+1)*f*t)
    triangle = SumWaves([
        Wave(WaveFunc(amplitude=((-1) ** k) / ((2 * k + 1) ** 2), frequency=2 * k + 1))
        for k in range(6)
    ])

    # 4. Perfect fifth (3:2 frequency ratio)
    perfect_fifth = SumWaves([Wave(WaveFunc(1.0, 2.0)), Wave(WaveFunc(1.0, 3.0))])

    # 5. Harmonic series (equal weights, f = 1..5 Hz)
    harmonic = SumWaves([Wave(WaveFunc(1.0, n)) for n in range(1, 6)])

    # 6. Subharmonic series (f = 6/n Hz)
    subharmonic = SumWaves([Wave(WaveFunc(1.0, 6.0 / n)) for n in range(1, 6)])

    signals = [
        ("Sawtooth Wave (9 harmonics)", sawtooth, "r"),
        ("Square Wave (9 odd harmonics)", square, "g"),
        ("Triangle Wave (6 odd harmonics)", triangle, "y"),
        ("Perfect Fifth (3:2)", perfect_fifth, "b"),
        ("Harmonic Series (1–5 Hz)", harmonic, "c"),
        ("Subharmonic Series (6/n Hz)", subharmonic, "m"),
    ]

    docs_dir = Path(__file__).resolve().parent.parent / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(3, 2, figsize=(10, 7), sharex=True)
    for ax, (title, wave, color) in zip(axes.ravel(), signals):
        ax.plot(t, wave.func(t), color=color)
        ax.set_title(title, fontsize=10)
        ax.set_ylabel("Amplitude")
    axes[-1, 0].set_xlabel("Time (s)")
    axes[-1, 1].set_xlabel("Time (s)")
    fig.tight_layout()
    plt.savefig(docs_dir / "fourier_waves.png", dpi=150)
    plt.close(fig)

    # Spectrogram of the harmonic series with matching Fs=100 Hz
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.specgram(harmonic.func(t), NFFT=128, Fs=Fs, noverlap=64, cmap="plasma")
    ax.set_title("Spectrogram — Harmonic Series (1–5 Hz)")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Frequency (Hz)")
    ax.set_ylim(0, 10)
    fig.tight_layout()
    plt.savefig(docs_dir / "fourier_spectrogram.png", dpi=150)
    plt.close(fig)
    print("Saved Fourier synthesis plots to docs/")