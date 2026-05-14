"""Demonstração audível de convolução usando ronco de carro simulado.

Execute a partir da raiz do repositório:

    python examples/car_engine_sound.py

O script gera WAVs em `outputs/audio/`.
"""

from pathlib import Path
import os
import sys

os.environ.setdefault("MPLCONFIGDIR", "/private/tmp/conv_matplotlib")

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from conv_lab import (  # noqa: E402
    apply_exhaust_system,
    engine_rpm_curve,
    exhaust_impulse_response,
    highpass_emphasis,
    one_pole_lowpass,
    save_wav,
    soft_clip,
    synthesize_engine_source,
)


def main() -> None:
    sample_rate_hz = 44_100
    duration_s = 5.0

    time, rpm = engine_rpm_curve(duration_s, sample_rate_hz, start_rpm=900, end_rpm=5200)
    source = synthesize_engine_source(rpm, sample_rate_hz, cylinders=4)

    ir_time_stock, stock_ir = exhaust_impulse_response(sample_rate_hz, style="stock")
    ir_time_sport, sport_ir = exhaust_impulse_response(sample_rate_hz, style="sport")

    # O stock precisa soar bem mais abafado para o sport ganhar contraste percebido
    stock = apply_exhaust_system(source, stock_ir, drive=0.90, wet=0.02)
    stock = one_pole_lowpass(stock, cutoff_hz=280.0, sample_rate_hz=sample_rate_hz)
    stock = one_pole_lowpass(stock, cutoff_hz=900.0, sample_rate_hz=sample_rate_hz)

    # O sport ganha mais punch com mistura mais alta e realce de transientes
    sport = apply_exhaust_system(source, sport_ir, drive=1.75, wet=0.95)
    sport = highpass_emphasis(sport, amount=0.80)
    sport = soft_clip(sport, drive=2.50)

    output_dir = ROOT / "outputs" / "audio"
    output_dir.mkdir(parents=True, exist_ok=True)
    save_wav(str(output_dir / "motor_fonte_crua.wav"), source, sample_rate_hz)
    save_wav(str(output_dir / "motor_escapamento_original.wav"), stock, sample_rate_hz)
    save_wav(str(output_dir / "motor_escapamento_esportivo.wav"), sport, sample_rate_hz)

    fig, axes = plt.subplots(3, 1, figsize=(12, 7), constrained_layout=True)
    axes[0].plot(time, rpm, color="#0a3d62")
    axes[0].set_title("RPM simulado")
    axes[0].set_xlabel("Tempo [s]")
    axes[0].set_ylabel("RPM")

    axes[1].plot(ir_time_stock, stock_ir, label="original", color="#16a085")
    axes[1].plot(ir_time_sport, sport_ir, label="esportivo", color="#c0392b", alpha=0.85)
    axes[1].set_title("Resposta ao impulso do escapamento")
    axes[1].set_xlabel("Tempo [s]")
    axes[1].legend()

    preview_samples = int(0.08 * sample_rate_hz)
    start = int(2.6 * sample_rate_hz)
    preview_time = np.arange(preview_samples) / sample_rate_hz
    axes[2].plot(preview_time, stock[start : start + preview_samples], label="original", color="#16a085")
    axes[2].plot(preview_time, sport[start : start + preview_samples], label="esportivo", color="#c0392b", alpha=0.85)
    axes[2].set_title("Trecho do áudio após convolução")
    axes[2].set_xlabel("Tempo local [s]")
    axes[2].legend()

    plot_path = output_dir / "motor_simulado.png"
    fig.savefig(plot_path, dpi=150)
    plt.close(fig)

    print("Arquivos gerados:")
    for path in sorted(output_dir.iterdir()):
        print(f"- {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
