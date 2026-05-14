"""Funções auxiliares para a aula de convolução e correlação."""

from __future__ import annotations

import numpy as np
from scipy.io import wavfile


def ricker_wavelet(frequency_hz: float, dt: float, duration_s: float) -> tuple[np.ndarray, np.ndarray]:
    """Retorna uma wavelet de Ricker centrada em zero."""

    half = duration_s / 2.0
    time = np.arange(-half, half + dt, dt)
    pi2_f2_t2 = (np.pi * frequency_hz * time) ** 2
    wavelet = (1.0 - 2.0 * pi2_f2_t2) * np.exp(-pi2_f2_t2)
    return time, wavelet


def reflectivity_series(n_samples: int, spikes: list[tuple[int, float]]) -> np.ndarray:
    """Cria uma série de refletividade esparsa a partir de impulsos discretos."""

    reflectivity = np.zeros(n_samples, dtype=float)
    for index, amplitude in spikes:
        if 0 <= index < n_samples:
            reflectivity[index] += amplitude
    return reflectivity


def synthesize_trace(reflectivity: np.ndarray, wavelet: np.ndarray, noise_level: float = 0.0) -> np.ndarray:
    """Convolui refletividade com wavelet e opcionalmente adiciona ruído gaussiano."""

    trace = np.convolve(reflectivity, wavelet, mode="same")
    if noise_level > 0:
        rng = np.random.default_rng(42)
        trace = trace + rng.normal(scale=noise_level, size=trace.shape)
    return trace


def cross_correlation(signal_a: np.ndarray, signal_b: np.ndarray) -> np.ndarray:
    """Calcula a correlação cruzada discreta entre dois sinais."""

    return np.correlate(signal_a, signal_b, mode="full")


def lag_axis(n_a: int, n_b: int, dt: float) -> np.ndarray:
    """Gera o eixo de atrasos para uma correlação cruzada em modo full."""

    lags = np.arange(-(n_b - 1), n_a)
    return lags * dt


def normalize(signal: np.ndarray) -> np.ndarray:
    """Normaliza um sinal para amplitude máxima unitária."""

    max_abs = np.max(np.abs(signal))
    if max_abs == 0:
        return signal.copy()
    return signal / max_abs


def engine_rpm_curve(
    duration_s: float,
    sample_rate_hz: int,
    start_rpm: float = 900.0,
    end_rpm: float = 5200.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Gera uma curva suave de RPM para simular um carro acelerando."""

    time = np.arange(int(duration_s * sample_rate_hz)) / sample_rate_hz
    progress = time / max(duration_s, 1 / sample_rate_hz)
    smooth_progress = 3.0 * progress**2 - 2.0 * progress**3
    rpm = start_rpm + (end_rpm - start_rpm) * smooth_progress
    return time, rpm


def synthesize_engine_source(
    rpm: np.ndarray,
    sample_rate_hz: int,
    cylinders: int = 4,
    harmonics: int = 10,
) -> np.ndarray:
    """Sintetiza uma fonte de motor de quatro tempos a partir de pulsos de ignição."""

    firing_frequency_hz = (rpm / 60.0) * (cylinders / 2.0)
    cycles = np.cumsum(firing_frequency_hz) / sample_rate_hz
    fire_index = np.flatnonzero(np.diff(np.floor(cycles), prepend=np.floor(cycles[0])) > 0)

    rng = np.random.default_rng(7)
    impulses = np.zeros_like(rpm, dtype=float)
    for index in fire_index:
        impulses[index] = 0.90 + 0.04 * rng.normal()

    pulse_time = np.arange(int(0.080 * sample_rate_hz)) / sample_rate_hz
    pulse = (
        1.00 * np.exp(-42.0 * pulse_time) * np.sin(2.0 * np.pi * 58.0 * pulse_time)
        + 0.42 * np.exp(-62.0 * pulse_time) * np.sin(2.0 * np.pi * 116.0 * pulse_time)
        + 0.10 * np.exp(-90.0 * pulse_time) * np.sin(2.0 * np.pi * 230.0 * pulse_time)
    )
    attack_samples = max(1, int(0.012 * sample_rate_hz))
    pulse[:attack_samples] *= np.sin(np.linspace(0.0, np.pi / 2.0, attack_samples)) ** 2
    pulse = normalize(pulse)

    source = np.convolve(impulses, pulse, mode="full")[: len(rpm)]

    phase = 2.0 * np.pi * cycles
    tonal = np.zeros_like(rpm, dtype=float)
    for harmonic in range(1, harmonics + 1):
        tonal += (0.05 / harmonic) * np.sin(harmonic * phase)

    rpm_progress = (rpm - rpm.min()) / max(rpm.max() - rpm.min(), 1.0)
    throttle = 0.86 + 0.14 * rpm_progress
    texture = 0.0015 * rng.normal(size=source.shape)
    texture = one_pole_lowpass(texture, cutoff_hz=550.0, sample_rate_hz=sample_rate_hz)
    source = (source + tonal + texture) * throttle
    source = smooth_loudness(source, sample_rate_hz, window_s=0.14, strength=0.45)
    source = source - np.mean(source)
    source = smooth_loudness(source, sample_rate_hz, window_s=0.40, strength=0.40)
    source = one_pole_lowpass(source, cutoff_hz=2400.0, sample_rate_hz=sample_rate_hz)
    source = source - np.mean(source)
    return normalize(source)


def exhaust_impulse_response(
    sample_rate_hz: int,
    style: str = "stock",
    duration_s: float = 0.35,
) -> tuple[np.ndarray, np.ndarray]:
    """Cria uma resposta ao impulso simplificada para um escapamento."""

    time = np.arange(int(duration_s * sample_rate_hz)) / sample_rate_hz

    if style == "sport":
        # Ressonâncias significativamente mais fortes e decaimento mais lento para mais "punch"
        resonances = [(92.0, 0.60, 12.0), (184.0, 0.36, 16.0), (360.0, 0.20, 22.0)]
        reflections = [(0.008, 0.18), (0.020, -0.12), (0.035, 0.09)]
    elif style == "stock":
        # Stock mais suave: ressonâncias menores e decaimento mais rápido (mais abafado)
        resonances = [(110.0, 0.045, 80.0), (220.0, 0.025, 100.0)]
        reflections = [(0.012, 0.020), (0.028, -0.010)]
    else:
        raise ValueError("style must be 'stock' or 'sport'")

    response = np.zeros_like(time)
    response[0] = 1.0
    for frequency_hz, amplitude, decay in resonances:
        response += amplitude * np.exp(-decay * time) * np.sin(2.0 * np.pi * frequency_hz * time)

    for delay_s, amplitude in reflections:
        index = int(delay_s * sample_rate_hz)
        if index < len(response):
            response[index] += amplitude

    fade_start = int(0.75 * len(response))
    response[fade_start:] *= np.linspace(1.0, 0.0, len(response) - fade_start)
    return time, normalize(response)


def soft_clip(signal: np.ndarray, drive: float = 1.5) -> np.ndarray:
    """Aplica saturação suave para acrescentar harmônicos sem clip digital."""

    return normalize(np.tanh(drive * signal))


def apply_exhaust_system(
    source: np.ndarray,
    impulse_response: np.ndarray,
    drive: float = 1.0,
    wet: float = 0.35,
) -> np.ndarray:
    """Mistura a fonte com a versão convoluída pelo escapamento."""

    shaped = np.convolve(source, impulse_response, mode="same")
    source_rms = np.sqrt(np.mean(source**2))
    shaped_rms = np.sqrt(np.mean(shaped**2))
    if shaped_rms > 0:
        shaped = shaped * (source_rms / shaped_rms)

    wet = np.clip(wet, 0.0, 1.0)
    shaped = (1.0 - wet) * source + wet * shaped
    if drive > 1.0:
        shaped = soft_clip(shaped, drive=drive)
    shaped = shaped - np.mean(shaped)
    return normalize(shaped)


def one_pole_lowpass(signal: np.ndarray, cutoff_hz: float, sample_rate_hz: int) -> np.ndarray:
    """Aplica um passa-baixa simples para simular abafamento."""

    alpha = 1.0 - np.exp(-2.0 * np.pi * cutoff_hz / sample_rate_hz)
    filtered = np.empty_like(signal)
    filtered[0] = alpha * signal[0]
    for index in range(1, len(signal)):
        filtered[index] = filtered[index - 1] + alpha * (signal[index] - filtered[index - 1])
    return filtered


def highpass_emphasis(signal: np.ndarray, amount: float = 0.25) -> np.ndarray:
    """Realça transientes subtraindo uma média móvel curta."""

    kernel = np.ones(9) / 9.0
    smoothed = np.convolve(signal, kernel, mode="same")
    return signal + amount * (signal - smoothed)


def smooth_loudness(
    signal: np.ndarray,
    sample_rate_hz: int,
    window_s: float = 0.14,
    strength: float = 0.5,
) -> np.ndarray:
    """Suaviza variações lentas de volume preservando a dinâmica geral."""

    window_size = max(3, int(window_s * sample_rate_hz))
    if window_size % 2 == 0:
        window_size += 1
    # Janela de Hann evita o ripple de bordas abruptas da janela retangular
    kernel = np.hanning(window_size)
    kernel /= kernel.sum()
    envelope = np.sqrt(np.convolve(signal**2, kernel, mode="same"))
    target = np.mean(envelope[envelope > 0])
    if not np.isfinite(target) or target == 0:
        return signal.copy()
    # Floor maior (0.50) reduz a excursão máxima de ganho; clip mais estreito evita bombeamento
    gain = target / np.maximum(envelope, target * 0.50)
    gain = (1.0 - strength) + strength * gain
    # Suaviza a curva de ganho para eliminar variações amostra a amostra (estralos)
    gain_window = max(3, int(0.06 * sample_rate_hz))
    if gain_window % 2 == 0:
        gain_window += 1
    gain_kernel = np.hanning(gain_window)
    gain_kernel /= gain_kernel.sum()
    gain = np.convolve(gain, gain_kernel, mode="same")
    gain = np.clip(gain, 0.72, 1.28)
    return signal * gain


def save_wav(path: str, signal: np.ndarray, sample_rate_hz: int) -> None:
    """Salva um sinal normalizado como WAV de 16 bits."""

    signal = signal - np.mean(signal)
    audio = np.int16(normalize(signal) * 32767)
    wavfile.write(path, sample_rate_hz, audio)
