# Gabarito — Trabalho Final: Música e Geofísica

---

## Parte 1 — Áudio `vignesh.wav`

### Parâmetros do sinal

```python
N  = len(Audiodata)   # número de amostras (saída: 136 477)
dt = 1.0 / fs         # intervalo amostral (s)
t  = np.arange(0, N*dt, dt)
```

### Timbre, intensidade e altura

**Timbre:** qualidade que diferencia dois instrumentos tocando a mesma nota. Está relacionado à **forma de onda** — especificamente ao conjunto de harmônicos e suas amplitudes relativas visíveis no espectro.

**Intensidade:** percepção subjetiva de volume. Está relacionada à **energia** do sinal, proporcional ao quadrado da amplitude.

**Altura (pitch):** distingue som grave de agudo. Corresponde à **frequência fundamental** — posição do pico dominante no espectro.

### Respostas numéricas

| Pergunta | Resposta |
|---|---|
| Taxa de amostragem | 44 100 Hz |
| Número de amostras | 136 477 |
| Frequência de Nyquist | **22 050 Hz** (= fs / 2) |
| Frequências dominantes | Verificar os picos do espectro entre 0–4000 Hz |
| Notas correspondentes | Comparar com: Dó=261 Hz, Ré=294 Hz, Mi=330 Hz, Fá=349 Hz, Sol=392 Hz, Lá=440 Hz, Si=494 Hz |

### Filtros

- **Graves (passa-baixa):** zerar `Freqs > 800 Hz`
- **Médios (passa-banda):** manter `800 Hz < Freqs < 3000 Hz`
- **Agudos (passa-alta):** zerar `Freqs < 2000 Hz` ← já dado no enunciado

---

## Parte 2 — Áudios sintéticos

### Notas musicais

| Nota | Frequência |
|------|-----------|
| Dó (C4) | 261.63 Hz |
| Ré (D4) | 293.66 Hz |
| Mi (E4) | 329.63 Hz |
| Fá (F4) | 349.23 Hz |
| Sol (G4) | 392.00 Hz |
| Lá (A4) | 440.00 Hz |
| Si (B4) | 493.88 Hz |
| Dó (C5) | 523.25 Hz |

Variar a intensidade = variar a **amplitude** da senoide.