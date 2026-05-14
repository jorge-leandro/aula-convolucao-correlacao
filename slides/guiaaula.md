Abaixo está um **guia detalhado de condução da aula**, baseado no seu material “Convolução e Correlação — Da palma ao sismógrafo ao motor” .

# Guia do professor — Aula de Convolução e Correlação

## Objetivo geral da aula

Ao final da aula, o aluno deve conseguir explicar, com exemplos físicos e computacionais:

1. O que é um impulso.
2. O que é resposta ao impulso.
3. Por que convolução representa a ação de um sistema sobre uma entrada.
4. A diferença prática entre convolução e correlação.
5. Como correlação encontra atrasos entre sinais.
6. Como esses conceitos aparecem em áudio, sísmica, imagens, CNNs e sistemas mecânicos.

A mensagem central da aula é:

> Um sinal observado quase nunca é “puro”. Ele é o resultado da interação entre uma fonte, um sistema e ruído.

---

# Antes da aula

## Materiais necessários

Tenha preparados:

* slides em Marp;
* notebook Python com os exemplos;
* arquivos de áudio `.wav`;
* dados sísmicos `.sac`, se for usar ObsPy;
* imagens/figuras já renderizadas;
* caixas de som ou fone, principalmente para o exemplo da palma, áudio e motor;
* quadro ou tablet para desenhar sinais simples.

## Testes antes de entrar em sala

Teste principalmente:

* se os arquivos `figs/*.png` aparecem corretamente nos slides;
* se o notebook roda sem erro;
* se o áudio toca no ambiente da sala;
* se as bibliotecas estão instaladas;
* se o tempo dos exercícios cabe na aula.

Sugestão: tenha também algumas figuras estáticas dos resultados do notebook. Assim, se algo falhar ao vivo, você continua a explicação sem depender da execução.

<!-- ---

# Estrutura geral da aula

Sua aula está organizada assim:

| Tempo         | Bloco                       | Objetivo                               |
| ------------- | --------------------------- | -------------------------------------- |
| 08:30 – 09:00 | Impulso e convolução        | Construir a ideia física               |
| 09:00 – 09:30 | Palma na sala               | Dar intuição acústica                  |
| 09:30 – 10:15 | Sismógrafo, kernels 1D e 2D | Conectar com geofísica e processamento |
| 10:15 – 10:30 | Intervalo                   | Pausa                                  |
| 10:30 – 11:00 | Correlação                  | Diferenciar de convolução              |
| 11:00 – 11:30 | Exercício 1                 | Áudio, FFT e sinais da Terra           |
| 11:30 – 11:50 | Exercício 2                 | Interferometria por ruído              |
| 11:50 – 12:00 | Motor e fechamento          | Amarrar tudo                           | -->

---

# Abertura da aula — 5 minutos

## Slide: título

Comece dizendo algo assim:

> Hoje a aula é sobre convolução e correlação, mas eu não quero começar pela fórmula. Quero começar pela intuição física. A ideia principal é: quando uma fonte passa por um sistema, o que observamos é a fonte modificada por esse sistema.

Depois dê exemplos rápidos:

* uma palma dentro de uma sala;
* uma fonte sísmica atravessando o subsolo;
* um motor passando pelo escapamento;
* uma imagem passando por um filtro;
* uma CNN extraindo bordas e padrões.

Mensagem inicial:

> A matemática que descreve todos esses exemplos é praticamente a mesma.

---

# Bloco 1 — O impulso e a convolução

## 1. O impulso — o menor evento possível

### O que explicar

Diga que o impulso é uma idealização matemática: um evento muito curto, concentrado no tempo.

No tempo discreto:

```text
δ[n] = 1, se n = 0
δ[n] = 0, caso contrário
```

No tempo contínuo, o impulso de Dirac não é uma função comum, mas uma distribuição. Para a aula, você pode evitar formalismo excessivo e dizer:

> Pense no impulso como uma batida infinitamente curta, mas com energia concentrada.

### Intuição física

Use exemplos:

* uma palma;
* uma martelada;
* uma explosão sísmica;
* um clique em áudio;
* uma força muito rápida aplicada a uma estrutura.

Pergunta para a turma:

> Se eu bato palma em uma sala vazia, o som que eu ouço depende só da minha palma ou também da sala?

Resposta esperada:

> Depende da sala.

Aí você introduz o sistema.

---

## 2. Propriedade de sifting

### O que falar

A propriedade de *sifting* diz que o impulso “pega” o valor de uma função no ponto em que ele está localizado.

Em linguagem simples:

> O impulso funciona como uma agulha que seleciona um ponto do sinal.

Você pode desenhar no quadro:

```text
x[n] = [3, 5, 2, 7]

δ[n - 2] seleciona x[2] = 2
```

Evite entrar pesado na integral se a turma não tiver muita base matemática. Mas você pode mostrar:

```text
∫ x(t) δ(t - t0) dt = x(t0)
```

Explique:

> A integral inteira desaparece, menos o valor de x no instante onde o impulso acontece.

---

## 3. Resposta ao impulso

### O que explicar

Agora diga:

> Todo sistema linear e invariante no tempo pode ser descrito por aquilo que ele faz com um impulso.

Entrada:

```text
δ(t)
```

Sistema:

```text
[ sistema ]
```

Saída:

```text
h(t)
```

Então:

```text
δ(t) → sistema → h(t)
```

Explique que `h(t)` é a **resposta ao impulso**.

### Frase importante

> A resposta ao impulso é a assinatura do sistema.

Exemplos:

| Sistema        | Impulso de entrada  | Resposta              |
| -------------- | ------------------- | --------------------- |
| Sala           | Palma               | Reverberação          |
| Subsolo        | Fonte sísmica curta | Reflexões             |
| Filtro digital | Amostra unitária    | Kernel                |
| Escapamento    | Pulso do motor      | Timbre do escapamento |

---

## 4. Ideia central da convolução

Aqui você deve ser bem didático.

Diga:

> Se uma entrada qualquer pode ser vista como uma soma de vários impulsos deslocados, então a saída será a soma das respostas do sistema a cada um desses impulsos.

Ou seja:

* cada ponto de `x(t)` gera uma cópia de `h(t)`;
* essa cópia é deslocada no tempo;
* a amplitude da cópia depende do valor de `x(t)`;
* a saída final é a soma de todas essas cópias.

### Exemplo simples no quadro

Use este exemplo discreto:

```text
x = [1, 0, 2]
h = [1, 0.5]
```

Explique:

* no primeiro ponto, `x[0] = 1`, então entra uma cópia de `h`;
* no segundo ponto, `x[1] = 0`, então não entra nada;
* no terceiro ponto, `x[2] = 2`, então entra uma cópia de `h` multiplicada por 2 e deslocada.

Desenhe:

```text
1 · h deslocado para n=0: [1, 0.5, 0,   0]
0 · h deslocado para n=1: [0, 0,   0,   0]
2 · h deslocado para n=2: [0, 0,   2, 1.0]
------------------------------------------
y:                         [1, 0.5, 2, 1.0]
```

Mensagem:

> A convolução espalha cada evento da entrada no tempo, de acordo com a resposta do sistema.

### Outra forma de calcular o mesmo exemplo: inversão e deslizamento

Diga que existe uma segunda maneira de chegar ao mesmo resultado — útil para entender a fórmula matemática.

A ideia: **inverta `h`** e **deslize sobre `x`**, somando os produtos ponto a ponto a cada posição `n`.

```text
x = [1, 0, 2]
h = [1, 0.5]   →   h invertido = [0.5, 1]
```

Para cada posição de saída `n`, alinhe `h` invertido sobre `x` e some os produtos:

```text
n=0:  h_inv alinhado: [0.5, 1, ?, ?]   →   x·h_inv = [1×1]          = 1.0
n=1:  h_inv alinhado: [?, 0.5, 1, ?]   →   x·h_inv = [1×0.5 + 0×1]  = 0.5
n=2:  h_inv alinhado: [?, ?, 0.5, 1]   →   x·h_inv = [0×0.5 + 2×1]  = 2.0
n=3:  h_inv alinhado: [?, ?, ?, 0.5]   →   x·h_inv = [2×0.5]         = 1.0
────────────────────────────────────────────────────────────────────────────
y:                                          [1.0, 0.5, 2.0, 1.0]
```

Mostre que o resultado é idêntico. Depois conecte com a fórmula:

$$y[n] = \sum_k x[k] \cdot h[n - k]$$

O índice `n−k` é exatamente a inversão e o deslocamento de `h`.

> **Para a aula:** use a animação `conv_animation.gif` para mostrar as duas visões lado a lado. A coluna da esquerda mostra a inversão e deslizamento; a da direita mostra a soma de cópias.

---

## 5. Fórmula da convolução

Depois da intuição, mostre a fórmula.

Tempo contínuo:

```text
y(t) = ∫ x(τ) h(t - τ) dτ
```

Tempo discreto:

```text
y[n] = Σ x[k] h[n - k]
```

Explique as variáveis:

| Símbolo    | Significado                               |
| ---------- | ----------------------------------------- |
| `x`        | entrada                                   |
| `h`        | resposta ao impulso / kernel              |
| `y`        | saída                                     |
| `t` ou `n` | instante onde calculamos a saída          |
| `τ` ou `k` | variável auxiliar de soma/integral        |
| `h(t - τ)` | resposta ao impulso invertida e deslocada |

### Como explicar sem assustar

Diga:

> A fórmula parece abstrata, mas ela só está dizendo: para cada posição, multiplique as partes sobrepostas de `x` e `h`, depois some tudo.

---

# Exemplo 1 — A palma na sala

## Objetivo do bloco

Transformar a resposta ao impulso em algo que o aluno sente fisicamente.

## O que falar

Diga:

> A palma é aproximadamente um impulso. Ela é curta, rápida e concentrada. A sala recebe esse impulso e devolve uma resposta: ecos, reflexões e reverberação.

Explique que essa resposta é a **IR**, de *Impulse Response*.

### Tabela didática

Use esta comparação:

| Ambiente        | Resposta ao impulso        |
| --------------- | -------------------------- |
| Câmara anecoica | Quase só a palma, sem ecos |
| Sala pequena    | Reflexões curtas           |
| Auditório       | Reverberação moderada      |
| Catedral        | Reverberação longa         |

Mensagem:

> A fonte pode ser a mesma. O que muda é o sistema.

### Pergunta para a turma

> Se eu gravar a mesma palma em uma sala pequena e em uma igreja, o sinal gravado será igual?

Resposta esperada:

> Não, porque a resposta ao impulso do ambiente é diferente.

### Conexão com convolução

Diga:

> O som gravado é a convolução entre a fonte sonora e a resposta ao impulso da sala.

```text
som gravado = fonte * resposta_da_sala
```

---

# Transição para geofísica

Agora faça a ponte:

| Áudio            | Geofísica                             |
| ---------------- | ------------------------------------- |
| Palma            | Explosivo, vibroseis ou fonte sísmica |
| Sala             | Subsolo                               |
| Resposta da sala | Resposta da Terra                     |
| Microfone        | Geofone/sismômetro                    |
| Som gravado      | Traço sísmico                         |

Fale:

> Em geofísica, a Terra faz o papel da sala. A fonte entra, o meio responde, e o receptor mede o resultado.

---

# Exemplo 2 — O sismógrafo

## 1. Modelo convolucional sísmico

Mostre:

```text
s(t) = w(t) * r(t) + n(t)
```

Explique cada termo:

| Termo  | Nome          | Interpretação                         |
| ------ | ------------- | ------------------------------------- |
| `s(t)` | traço sísmico | sinal observado                       |
| `w(t)` | wavelet       | assinatura da fonte                   |
| `r(t)` | refletividade | resposta do subsolo                   |
| `n(t)` | ruído         | tudo que não pertence ao modelo ideal |
| `*`    | convolução    | interação fonte-meio                  |

Diga:

> O traço sísmico não mostra diretamente a refletividade. Ele mostra a refletividade borrada pela wavelet da fonte.

Essa frase é importante.

## 2. Frequência da wavelet e resolução

Explique:

* wavelet de frequência mais alta é mais curta;
* wavelet mais curta separa melhor eventos próximos;
* wavelet de frequência mais baixa é mais larga;
* eventos próximos começam a se sobrepor.

Use a comparação:

```text
f0 = 30 Hz → melhor resolução temporal
f0 = 15 Hz → reflexões mais sobrepostas
```

Pergunta:

> Se duas interfaces estão muito próximas, qual wavelet separa melhor as duas: uma curta ou uma longa?

Resposta esperada:

> A curta.

Depois complemente:

> Mas em dados reais, frequências altas são mais atenuadas com a profundidade. Então existe sempre um compromisso.

---

# Convolução de kernel — 1D e 2D

## Objetivo do bloco

Mostrar que convolução não é só geofísica. É uma operação geral de processamento.

## 1. Kernel como receita local

Explique:

> Um kernel é uma pequena receita matemática que desliza sobre o sinal.

Em 1D, o kernel é um vetor:

```text
[1/3, 1/3, 1/3]
```

Em 2D, é uma matriz:

```text
[ 0 -1  0
 -1  5 -1
  0 -1  0 ]
```

Diga:

> A entrada é a mesma. O que muda é o kernel. E mudar o kernel muda completamente o resultado.

---

## 2. Kernel 1D — suavização

Mostre um kernel de média móvel:

```text
h = [1/3, 1/3, 1/3]
```

Explique:

> Esse kernel substitui cada ponto pela média dos seus vizinhos. Ele reduz variações rápidas e preserva tendências lentas.

Mensagem:

> É um filtro passa-baixa.

Pergunta:

> O que acontece com ruído de alta frequência quando aplicamos uma média móvel?

Resposta esperada:

> Ele diminui.

---

## 3. Kernel 1D — derivada

Mostre:

```text
h = [-1, 0, 1]
```

Explique:

> Esse kernel compara o valor da direita com o valor da esquerda. Se o sinal é constante, a resposta é zero. Se o sinal muda rapidamente, a resposta é grande.

Mensagem:

> Esse kernel destaca mudanças. Portanto, funciona como um passa-alta ou detector de bordas em 1D.

---

## 4. Kernel 2D — imagens

Explique:

> Em imagens, a lógica é a mesma, mas agora o kernel desliza em duas direções: horizontal e vertical.

Exemplos:

| Kernel     | Efeito                     |
| ---------- | -------------------------- |
| Média      | Suaviza                    |
| Laplaciano | Destaca bordas             |
| Sharpen    | Realça detalhes            |
| Sobel      | Detecta bordas direcionais |

Conexão com geofísica:

> Detectar borda em imagem é parecido com detectar interface em uma seção sísmica. Nos dois casos, queremos localizar mudanças espaciais.

---

# CNNs — kernels aprendidos

## O que falar

Diga:

> Em uma CNN, os kernels também existem. A diferença é que eles não são escolhidos manualmente. Eles são aprendidos durante o treinamento.

Explique em três níveis:

1. Camadas rasas aprendem bordas, contrastes e texturas.
2. Camadas intermediárias combinam padrões simples.
3. Camadas profundas representam formas ou padrões mais complexos.

Mensagem:

> A operação matemática continua sendo convolução. O que muda é a forma de escolher os pesos do kernel.

Pergunta para a turma:

> Se um kernel manual detecta bordas, o que uma CNN pode aprender se receber muitos exemplos de seções sísmicas?

Respostas possíveis:

* interfaces;
* falhas;
* horizontes;
* ruído;
* padrões estratigráficos.

---

# Bloco 3 — Correlação

## Objetivo do bloco

Diferenciar claramente correlação de convolução.

## 1. Convolução versus correlação

Diga:

> Convolução e correlação são parecidas porque ambas deslizam um sinal sobre outro, multiplicam e somam. A diferença é que na convolução existe espelhamento do segundo sinal. Na correlação, não.

Tabela:

| Operação   | Espelha? | Uso principal                       |
| ---------- | -------- | ----------------------------------- |
| Convolução | Sim      | Modelar sistemas e filtrar          |
| Correlação | Não      | Medir semelhança e encontrar atraso |

Explique de forma simples:

> Convolução pergunta: “qual é a saída de um sistema?”
> Correlação pergunta: “quanto esses sinais se parecem quando eu desloco um em relação ao outro?”

Essa é uma distinção muito boa para a turma guardar.

---

## 2. Por que a correlação não espelha?

Explique:

> Porque na correlação eu quero comparar padrões como eles aparecem. Se eu espelhasse o sinal, estaria comparando o padrão invertido, e não o padrão original.

Exemplo:

Imagine um sinal com uma subida rápida seguida de uma descida lenta.

Na correlação, você quer encontrar esse mesmo formato em outro lugar.

Na convolução, você está aplicando uma resposta de sistema, por isso aparece o termo invertido/deslocado.

---

## 3. Correlação cruzada

Explique:

> A correlação cruzada mede a semelhança entre dois sinais em diferentes deslocamentos, chamados de lags.

Mostre:

```text
xcorr(x, y)
```

Interpretação:

* se o pico aparece em `lag = 0`, os sinais estão alinhados;
* se o pico aparece em `lag = 5`, um sinal está atrasado 5 amostras em relação ao outro;
* se o pico é baixo, os sinais não são muito parecidos.

Frase didática:

> O pico da correlação indica o deslocamento que melhor alinha os dois sinais.

Aplicações:

* radar;
* GPS;
* sísmica;
* vibroseis;
* alinhamento de sinais;
* matched filter;
* interferometria sísmica.

---

## 4. Autocorrelação

Explique:

> Autocorrelação é correlacionar um sinal com ele mesmo.

```text
autocorr(x) = xcorr(x, x)
```

Ela serve para revelar:

* periodicidade;
* repetição;
* estrutura interna;
* frequência dominante;
* regularidade escondida por ruído.

Mensagem importante:

> Um sinal periódico gera picos periódicos na autocorrelação.

Explique o ruído branco:

> Ruído branco não se parece consigo mesmo quando deslocado. Por isso, sua autocorrelação é forte em lag zero e fraca fora dele.

---

# Exercício 1 — Áudio, FFT e sinais da Terra

## Objetivo

Fazer o aluno perceber que sinais de áudio e sinais geofísicos podem ser tratados com ferramentas parecidas.

## Como conduzir

Diga:

> Agora vamos sair da explicação e olhar sinais reais. O objetivo não é só rodar código, mas interpretar o que acontece no domínio do tempo e da frequência.

Divida a turma em duplas ou trios.

### Parte 1 — Áudio

Peça que eles identifiquem:

* número de amostras `N`;
* intervalo de amostragem `dt`;
* frequência de amostragem `fs`;
* frequência de Nyquist;
* frequência dominante;
* espectro via FFT.

Perguntas para circular pela sala:

> O que muda quando olhamos o sinal no tempo?
> O que muda quando olhamos na frequência?
> Onde está concentrada a energia do áudio?
> O que acontece quando cortamos frequências baixas?
> O que acontece quando cortamos frequências altas?

---

## Explicação importante sobre FFT

Diga:

> A FFT não cria informação nova. Ela só reescreve o mesmo sinal em outra linguagem: em vez de amplitude no tempo, vemos amplitude por frequência.

Analogia:

> É como trocar a partitura: no tempo vemos a música acontecendo; na frequência vemos quais notas participam da música.

---

## Parte 2 — Síntese de notas

Se houver tempo, use como demonstração leve.

Explique:

```text
x(t) = sin(2πft)
```

Cada frequência `f` gera uma nota.

Mostre que:

* senoide pura soa artificial;
* instrumentos reais têm harmônicos;
* timbre depende do conteúdo espectral.

Conexão com convolução:

> O timbre de um instrumento ou sistema pode ser pensado como a forma como ele distribui energia nas frequências.

---

## Parte 3 — Sinais da Terra

Aqui, conecte com sísmica.

Peça que comparem:

| Áudio                   | Sismo                                |
| ----------------------- | ------------------------------------ |
| Alta taxa de amostragem | Muitas vezes menor                   |
| Frequências audíveis    | Muitas vezes abaixo da faixa audível |
| Escutável diretamente   | Pode precisar acelerar ou reamostrar |
| Amplitude normalizada   | Pode ter amplitudes muito diferentes |

Pergunta importante:

> O sinal sísmico está naturalmente na faixa audível humana?

Resposta provável:

> Nem sempre.

Complemento:

> Para ouvir um sismo, muitas vezes precisamos alterar a escala de tempo, normalizar amplitude ou converter frequência.

---

# Exercício 2 — Interferometria sísmica por ruído

## Objetivo

Mostrar um uso poderoso da correlação: recuperar informação entre receptores sem conhecer uma fonte ativa.

## Como explicar

Comece com o problema:

> Temos dois receptores, A e B. Eles registram ruído ambiente. Não sabemos exatamente onde está a fonte. Mesmo assim, queremos estimar o tempo de viagem entre A e B.

Pergunta:

> Parece possível extrair algo útil de ruído?

Depois responda:

> Sim, se o ruído for suficientemente distribuído e registrado por tempo suficiente, a correlação cruzada entre os receptores pode recuperar uma aproximação da resposta entre eles.

---

## Explicação simples da ideia

Diga:

> Cada receptor registra o ruído depois que ele passa pelo meio. Como os dois receptores escutam versões relacionadas do mesmo campo de ruído, a correlação entre os registros revela o atraso relativo entre eles.

Use uma frase bem didática:

> A correlação faz um receptor “conversar” com o outro, como se um deles tivesse virado uma fonte virtual.

Essa frase ajuda muito.

---

## Fórmula conceitual

Mostre:

```text
sA(t) = G(xA, xS, t) * ruído(t)
sB(t) = G(xB, xS, t) * ruído(t)
```

E depois:

```text
xcorr(sA, sB) ≈ G(xB, xA, t) + G(xB, xA, -t)
```

Explique sem formalismo pesado:

> A função de Green representa a resposta do meio entre dois pontos. A correlação tenta recuperar essa resposta a partir dos registros de ruído.

---

## Pergunta-chave

> O que acontece com o pico da correlação quando aumentamos o tempo de gravação do ruído?

Resposta esperada:

> O pico fica mais estável e mais claro.

Explique:

> Com mais tempo de gravação, os componentes aleatórios tendem a se cancelar e a estrutura coerente tende a aparecer.

---

# Demo final — Motor e escapamento

## Objetivo

Fechar a aula com um exemplo intuitivo, memorável e fora da geofísica.

## O que falar

Diga:

> Um motor também pode ser visto como um sistema convolucional em camadas.

Explique a cadeia:

```text
RPM → trem de impulsos → pulso elementar → escapamento → som final
```

Interpretação:

* o RPM define a repetição dos impulsos;
* o pulso elementar define a forma básica de cada explosão;
* o escapamento tem uma resposta ao impulso própria;
* o som final é resultado dessas convoluções.

Mostre:

```python
source = np.convolve(impulses, pulse, mode='full')[:N]
output = np.convolve(source, h_exhaust, mode='same')
```

Explique:

> A fonte pode ser a mesma. Se eu mudar apenas a resposta ao impulso do escapamento, o som muda.

Mensagem:

> O sistema muda a forma como a energia da fonte aparece no tempo e na frequência.

---

# Fechamento final

Use a tabela final:

| Domínio       | Fonte            | Sistema          | Observação      |
| ------------- | ---------------- | ---------------- | --------------- |
| Acústica      | Palma            | Sala             | Som reverberado |
| Sísmica       | Wavelet          | Refletividade    | Traço sísmico   |
| Processamento | Sinal            | Kernel           | Saída filtrada  |
| Motor         | Trem de impulsos | Escapamento      | Som final       |
| CNN           | Imagem           | Kernel aprendido | Feature map     |

Depois diga:

> Em todos esses exemplos, a estrutura é a mesma: uma fonte passa por um sistema e gera uma observação.

Frase de encerramento:

> Convolução modela como sistemas transformam sinais. Correlação mede semelhança e encontra atrasos. Essas duas operações aparecem em praticamente todo processamento de sinais.

---

# Perguntas para fazer durante a aula

Use estas perguntas para manter a turma ativa:

## No começo

> O que muda quando eu bato palma em uma sala pequena e em uma igreja?

## Em resposta ao impulso

> Por que conhecer a resposta ao impulso de um sistema é tão poderoso?

## Em convolução

> Se a resposta ao impulso é longa, o que acontece com a duração da saída?

## Em sísmica

> O traço sísmico mostra diretamente a refletividade do subsolo?

## Em kernels

> O que muda quando eu troco o kernel, mas mantenho a mesma imagem?

## Em correlação

> Se dois sinais são iguais, mas um está atrasado, onde aparece o pico da correlação?

## Em autocorrelação

> Como a autocorrelação ajuda a enxergar periodicidade mesmo com ruído?

## Em interferometria

> Por que gravar ruído por mais tempo melhora a estimativa?

## No fechamento

> Na geofísica, quem faz o papel da sala no exemplo da palma?

Resposta esperada:

> O subsolo.

---

# Pontos que você precisa garantir que a turma entenda

## 1. Convolução não é só fórmula

É a operação que descreve:

> entrada + sistema → saída.

## 2. Resposta ao impulso é a identidade do sistema

Se você conhece `h(t)`, você conhece como o sistema responde a qualquer entrada.

## 3. A saída pode ser mais longa que a entrada

Porque cada ponto da entrada gera uma cópia deslocada da resposta do sistema.

## 4. Correlação não é convolução

Correlação mede semelhança e atraso.

Convolução modela filtragem e sistemas.

## 5. O modelo sísmico é uma convolução

```text
s(t) = w(t) * r(t) + n(t)
```

O dado sísmico observado é uma versão filtrada/borrada da refletividade.

## 6. Kernels são respostas locais

Em sinais e imagens, kernels são pequenas respostas ao impulso aplicadas localmente.

## 7. CNNs aprendem kernels

A CNN não abandona a convolução. Ela aprende quais kernels são úteis.

---

# Possíveis dificuldades dos alunos

## Dificuldade 1: “Por que espelha na convolução?”

Resposta curta:

> O espelhamento aparece da definição matemática da resposta de sistemas lineares invariantes no tempo. Na prática, pense que a convolução calcula quanto da resposta ao impulso contribui para cada instante da saída.

Resposta mais didática:

> Na correlação, eu deslizo um padrão para procurar semelhança. Na convolução, eu estou somando respostas causadas por eventos anteriores. Por isso aparece `h(t - τ)`.

---

## Dificuldade 2: “Correlação e convolução parecem iguais”

Resposta:

> Elas são parecidas operacionalmente, mas respondem perguntas diferentes. Convolução pergunta “qual é a saída do sistema?”. Correlação pergunta “em qual deslocamento esses sinais mais se parecem?”.

---

## Dificuldade 3: “O que é quasi-impulso?”

Resposta:

> É algo que não é um impulso perfeito, mas é curto o suficiente para se comportar como um impulso na prática.

Exemplos:

* palma;
* clique;
* martelada;
* explosão sísmica curta.

---

## Dificuldade 4: “O que é IR?”

Resposta:

> IR significa *Impulse Response*, ou resposta ao impulso. É o sinal que um sistema gera quando recebe um impulso como entrada.

---

## Dificuldade 5: “Por que a deconvolução é difícil?”

Resposta:

> Porque tentamos desfazer o efeito da convolução, mas os dados têm ruído, perdas de frequência e limitações de resolução. Nem toda informação perdida pode ser perfeitamente recuperada.

---

# Roteiro de fala resumido por slide

## Slide “O impulso”

Fale:

> O impulso é o menor evento possível. Ele é uma idealização, mas aparece como aproximação em palmas, cliques, marteladas e fontes sísmicas curtas.

## Slide “Resposta ao impulso”

Fale:

> Quando eu aplico um impulso em um sistema, a saída revela a assinatura desse sistema. Essa assinatura é `h(t)`.

## Slide “Palma na sala”

Fale:

> A palma é a fonte. A sala é o sistema. O microfone registra a fonte modificada pela resposta da sala.

## Slide “Áudio para geofísica”

Fale:

> A mesma lógica vale para geofísica: fonte sísmica, Terra e receptor.

## Slide “Modelo sísmico”

Fale:

> O traço sísmico é a convolução da wavelet com a refletividade, somada ao ruído.

## Slide “Kernel”

Fale:

> Um kernel é uma pequena resposta ao impulso que aplicamos localmente ao sinal.

## Slide “Kernel 2D”

Fale:

> Em imagens, os kernels destacam padrões espaciais, como bordas. Em sísmica, podemos pensar em interfaces e descontinuidades.

## Slide “CNN”

Fale:

> A CNN aprende os kernels. A operação continua sendo convolução.

## Slide “Convolução vs correlação”

Fale:

> A diferença operacional é o espelhamento. A diferença conceitual é ainda mais importante: convolução modela sistema; correlação mede semelhança.

## Slide “Correlação cruzada”

Fale:

> O pico da correlação indica o atraso que melhor alinha os dois sinais.

## Slide “Autocorrelação”

Fale:

> A autocorrelação mostra a estrutura interna do sinal. Se existe periodicidade, ela aparece como picos repetidos.

## Slide “Interferometria”

Fale:

> A correlação entre ruídos registrados em dois receptores pode recuperar a resposta entre eles. É como transformar um receptor em fonte virtual.

## Slide “Motor”

Fale:

> O motor fecha a aula porque mostra a mesma estrutura em outro domínio: impulsos, sistema, resposta e som observado.

---

# Sugestão de encerramento com participação

No último slide, peça que cada aluno complete:

> Na geofísica, a ______ faz o papel do ______ no exemplo da palma.

Respostas possíveis:

> A Terra faz o papel da sala.
> A wavelet faz o papel da fonte.
> O geofone faz o papel do microfone.
> O traço sísmico faz o papel do som gravado.

Finalize com:

> Quando vocês olharem para qualquer sinal medido, tentem separar três coisas: fonte, sistema e observação. Essa separação é a base para entender convolução, correlação e boa parte do processamento de sinais.
