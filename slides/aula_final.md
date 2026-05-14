---
marp: true
title: Convolução e Correlação — Da palma ao sismógrafo ao motor
paginate: true
theme: default
style: |
  section {
    font-family: "Aptos", "Segoe UI", sans-serif;
    background: linear-gradient(135deg, #f7f9fc 0%, #eef3f9 100%);
    color: #10233d;
    font-size: 1.05em;
  }
  h1 { color: #0a3d62; font-size: 1.6em; }
  h2 { color: #0a3d62; font-size: 1.3em; margin-bottom: 0.4em; }
  h3 { color: #1a5276; font-size: 1.05em; margin-bottom: 0.3em; }
  strong { color: #c0392b; }
  em { color: #1a5276; }
  code { color: #0a3d62; background: #e8eef5; padding: 0.1em 0.3em; border-radius: 3px; }
  pre { background: #e8eef5; border-left: 4px solid #0a3d62; }
  blockquote { border-left: 4px solid #c0392b; padding-left: 1em; color: #555; }
  .columns { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5em; }
  section.break {
    background: linear-gradient(135deg, #0a3d62 0%, #1a5276 100%);
    color: #fff;
    text-align: center;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  section.break h1, section.break h2 { color: #fff; }
---

# Convolução e Correlação


Disciplina Processamento de Sinais | UnB | Jorge Leandro

<!-- ---

## Roteiro da aula

| Horário | Bloco |
|---------|-------|
| 08:30 – 09:00 | O que é um impulso? O que é convolução? |
| 09:00 – 09:30 | Exemplo 1: a palma na sala |
| 09:30 – 10:15 | Exemplo 2: sismógrafo · kernels 1D e 2D |
| 10:15 – 10:30 | ☕ Intervalo |
| 10:30 – 11:00 | Correlação, autocorrelação e correlação cruzada |
| 11:00 – 11:30 | Exercício 1: áudio, FFT e sinais da Terra |
| 11:30 – 11:50 | Exercício 2: interferometria sísmica por ruído |
| 11:50 – 12:00 | Motor, escapamento e fechamento | -->


---

<!-- _class: break -->

# Bloco 1
## O impulso e a convolução

---

## O impulso — o menor evento possível

Vale **1 em n = 0**, zero em todo o resto. Propriedade de *sifting*: coleta o valor de qualquer função no instante em que ocorre.

![w:1050](figs/impulso.png)

**Pergunta de abertura:** o que acontece quando você bate palma em uma sala vazia?

---

## A resposta ao impulso

Injetar δ(t) em um sistema revela sua **assinatura completa** `h(t)` — tudo que ele faz.

![w:1050](figs/resposta_impulso.png)

> Se você sabe o que o sistema faz com um impulso, sabe o que faz com **qualquer sinal**.

---

## Convolução: a ideia central

Para cada impulso da entrada, o sistema responde com uma **cópia de h deslocada**. A saída é a soma de todas essas cópias.

```text
y(t) = ∫ x(τ) · h(t − τ) dτ
```

![w:1050](figs/convolucao_passo.png)

> A saída é sempre **mais longa** que a entrada: o sistema “espalha” o sinal no tempo.

---

## Convolução: duas formas de calcular

![h:480](conv_animation.gif)

---

<!-- _class: break -->

# Exemplo 1
## A palma na sala

---

## Você bate palma — o que acontece?

A palma ≈ impulso. A sala responde com ecos e reflexões — essa é a IR (`h_sala`).

![w:1050](figs/palma_sala.png)

| Ambiente | IR |
|----------|----|
| Câmara anecoica | quasi-impulso |
| Sala pequena | reflexões curtas |
| Catedral | reverberação >5 s |

> A diferença *não está na fonte* — está no sistema.

---

## Do áudio para a geofísica: mesma estrutura

| Áudio | Geofísica |
|-------|-----------|
| Palma (impulso) | Explosivo (fonte sísmica) |
| Sala (IR) | Subsolo (refletividade) |
| Som gravado | Traço sísmico |
| Ruído ambiente | Ruído de aquisição |

**A fórmula é idêntica nos dois domínios.**

---

<!-- _class: break -->

# Exemplo 2
## O sismógrafo

---

## O modelo convolucional sísmico

```text
s(t) = w(t) * r(t) + n(t)
```

`w(t)` wavelet · `r(t)` refletividade · `n(t)` ruído

![w:1080](figs/modelo_sismico.png)

- wavelet **f₀ = 30 Hz** → interfaces separadas; **f₀ = 15 Hz** → reflexões sobrepostas;
- **deconvolução** tenta recuperar `r(t)` a partir de `s(t)`.

---

<!-- ## A wavelet de Ricker

Wavelet sintética clássica — `f₀` controla a largura (e a resolução).

![w:1050](figs/ricker.png)

- `f₀` baixa → wavelet longa → pior resolução temporal
- `f₀` alta → wavelet curta → melhor resolução, mas mais atenuada em profundidade

**Pergunta:** o que é mais fácil de recuperar — um sinal curto convoluído por uma wavelet longa, ou um sinal longo pela mesma wavelet?

--- -->

<!-- _class: break -->

# Convolução de kernel
## 1D e 2D

---

## O kernel como receita de operação local

Um **kernel** é um vetor (1D) ou matriz (2D) pequeno que desliza sobre o sinal.

Em cada posição `n`:

```text
y[n] = Σ  x[n−k] · h[k]
        k
```

Isso é exatamente a convolução — mas agora pensamos no kernel como uma **receita** que transforma vizinhanças locais.

> Cada kernel diferente extrai uma propriedade diferente do sinal.

---

## Kernel 1D: suavização e derivada

Mesmo sinal — dois kernels — dois resultados completamente diferentes.

![w:1100](figs/kernels_1d.png)

> **Esquerda:** média móvel — apaga ruído, revela tendência (passa-baixa).
> **Centro:** derivada `[−1, 0, 1]` — cancela constante, amplifica mudança (passa-alta).
> **Direita:** saída = soma das respostas deslocadas em cada impulso.

---

## Kernel 2D: os valores que deslizam

Cada kernel é uma pequena matriz de pesos. Trocar a matriz muda o que se extrai.

![w:950](figs/kernels_valores.png)

- **azul:** pesos positivos — amplificam o pixel central;
- **vermelho:** pesos negativos — subtraem os vizinhos;
- a soma dos pesos define se o kernel preserva (blur) ou destaca diferenças (borda).

---

## Kernel 2D: resultado na imagem

![w:1100](figs/kernels_2d.png)

**Conexão geofísica:** detecção de bordas em imagens ↔ detecção de interfaces em seções sísmicas.

> *Mudou apenas o kernel — a imagem de entrada é sempre a mesma.*

---

## CNN aprende os kernels

Redes convolucionais (CNNs) **aprendem os kernels** durante o treinamento.

- cada filtro da camada conv é um kernel inicializado aleatoriamente;
- o gradiente ajusta os pesos para extrair features úteis;
- camadas rasas → bordas e texturas; camadas profundas → padrões semânticos.

> A operação matemática é **idêntica** ao que acabamos de ver.
> O que muda é que os kernels são aprendidos, não desenhados à mão.

---

<!-- _class: break -->

# ☕ Intervalo
## 15 minutos

---

<!-- _class: break -->

# Bloco 3
## Correlação

---

## Convolução vs Correlação

A única diferença é o **espelhamento** do segundo sinal antes de deslizar.

![h:360](figs/conv_vs_corr.png)

| | Espelha h? | Para que serve |
|-|-----------|----------------|
| Convolução `x*h` | sim | modelar sistemas, filtrar |
| Correlação `x⋆y` | não | medir semelhança, achar atraso |

---

## Correlação cruzada: encontrando o atraso

O pico de `xcorr(x, y)` aparece no **lag igual ao deslocamento entre os sinais**.

![w:1050](figs/xcorr_demo.png)

**Aplicações:** vibrosseis · radar · GPS · match filter · interferometria sísmica

---

## Autocorrelação: revelando periodicidade

Correlacionar um sinal consigo mesmo expõe sua estrutura interna — mesmo com ruído intenso.

![w:1050](figs/autocorr_demo.png)

> Ruído branco só contribui em lag = 0. Fora disso, apenas o sinal periódico aparece.

---

<!-- _class: break -->

# Exercício 1
## Música e Geofísica — áudio, FFT e sinais da Terra

---

## Exercício 1: o que você vai fazer

O notebook `Trabalho Final - estudante.ipynb` cobre três partes:

**Parte 1 — Áudio**
- ler um arquivo `.wav` e medir: `N`, `dt`, `fs`, frequência dominante
- plotar no domínio do tempo e da frequência
- aplicar filtro passa-alta/baixa **no domínio da frequência** e escutar o resultado
- alterar a taxa de amostragem e prever o que você vai ouvir

**Parte 2 — Síntese**
- criar notas musicais como senoides puras (`sin(2π·f·t)`)
- escala cromática: você está afinado?

---

## Perguntas-guia do Exercício 1

1. Qual a **frequência de Nyquist** do áudio? E do sinal sísmico?

2. Ao cortar frequências < 2000 Hz, o que você perde perceptivelmente?

3. O sinal sísmico está em Hz audíveis pelo ouvido humano? O que fazer para ouvi-lo?

4. Antes de salvar o áudio do terremoto: compare as amplitudes do sismo com as do `.wav`. O que pode acontecer se você não normalizar?

5. **Conexão com a aula:** um filtro no domínio da frequência equivale a uma convolução com que kernel no domínio do tempo?

> Tempo sugerido: **30 minutos**. Priorizem Partes 1 e 3; a Parte 2 é opcional se o tempo apertar.

---

<!-- _class: break -->

# Exercício 2
## Interferometria sísmica por ruído

---

## O problema: dois receptores, sem fonte conhecida

Temos dois sismômetros A e B registrando **ruído sísmico ambiente** (sem fonte controlada).

```
fonte de ruído (xₛ)
       │
       ▼
  ──────────────────────────────
  rA = 100 m    rB = 1300 m
   [A]           [B]
```

**Pergunta:** dá para estimar o tempo de viagem entre A e B sem conhecer a fonte?

> Sim — via **correlação cruzada** dos traços registrados.

---

## A ideia da interferometria sísmica

O sinal registrado em cada receptor é:

```text
sA(t) = G(xA, xS, t) * ruído(t)
sB(t) = G(xB, xS, t) * ruído(t)
```

A correlação cruzada de `sA` e `sB` converge para:

```text
xcorr(sA, sB) ≈ G(xB, xA, t) + G(xB, xA, −t)
```

O pico da correlação aparece no **atraso** `t = |rB − rA| / c` — que é exatamente o tempo de viagem entre A e B.

> O ruído ambiente age como uma fonte distribuída; a correlação "extrai" a resposta entre os dois receptores como se um deles fosse a fonte.

---

## O que o notebook mostra

**Passo 1 — caso simples:** impulso em xₛ, dois receptores; correlação devolve o atraso correto.

**Passo 2 — com ruído real:** sinal aleatório de 160 s; recorta janelas em `rA/c` e `rB/c`; correlação ainda recupera o atraso.

**Passo 3 — duas fontes simultâneas:** a correlação agora tem múltiplos picos — cada par fonte-receptor gera um atraso.

```python
sismoCorr = np.correlate(seismo_B, seismo_A, 'full')
# pico em t = (rB − rA) / c
```

**Pergunta-guia:** o que acontece com o pico da correlação conforme você aumenta a duração do ruído gravado?

---

## Conexão com a aula de hoje

| Conceito da aula | Papel na interferometria |
|-----------------|--------------------------|
| Correlação cruzada | Operação central — extrai atraso |
| Resposta ao impulso | Função de Green `G(xB, xA, t)` — o que queremos recuperar |
| Ruído branco | Autocorrelação quasi-impulsiva → permite deconvolução |
| Modelo convolucional | `sismograma = G * ruído` — mesmo `s(t) = w(t) * r(t)` |

> Tempo sugerido: **20 minutos**. Rodem o notebook, observem os picos e discutam por que o ruído longo ajuda.

---

<!-- _class: break -->

# Demo final
## Motor, escapamento e síntese

---

## O que muda e o que não muda

A **fonte é idêntica** nos dois casos. Só a resposta ao impulso do escapamento muda.

| Escapamento | IR | Caráter percebido |
|------------|-----|------------------|
| Original | Longa, graves | Abafado, veludo |
| Esportivo | Curta, picos agudos | Punch, snap, agressivo |

> O sistema **redistribui** a energia da fonte — não cria energia nova.


---

## Conexão final: tudo é a mesma história

| Domínio | Fonte | Sistema | Observação |
|---------|-------|---------|-----------|
| Acústica | Palma | Sala | Som reverberado |
| Sísmica | Wavelet `w(t)` | Refletividade `r(t)` | Traço `s(t)` |
| Processamento | Sinal `x` | Kernel `h` | Saída `y` |
| Motor | Trem de impulsos | Pulso + escapamento | Som final |
| CNN | Imagem | Kernel aprendido | Feature map |

**Em todos os casos:** `saída = entrada * resposta_ao_impulso + ruído`

---

## Resumo

- **Impulso:** o evento mínimo; a resposta ao impulso descreve o sistema completamente.
- **Convolução:** repetir a resposta do sistema em cada evento da entrada; o resultado é mais longo.
- **Kernel:** um convolução local que extrai uma propriedade do sinal (suavização, borda, etc.).
- **Correlação:** mede similaridade e encontra atraso — não espelha o segundo sinal.
- **Autocorrelação:** revela periodicidade e é robusta ao ruído.

