# Blood, Rust e C++ no mesmo núcleo

Cada compilador gera um executável com as três cargas. Os comandos medem o processo inteiro, incluindo abertura, alocação, leitura e saída. O tempo de compilação fica separado.

## Reprodução em Linux x86-64

Requer Python 3.11 ou superior, cc, G++, Clang++, Rust e Blood. Versões usadas: Blood 0.0.30, Rust 1.100.1, GCC 16.2.1, Clang 23.1.5 e Python 3.14.10. A reprodução grava os detalhes em `results/machine.txt`. Cada execução sobrescreve os resultados locais. A partir da pasta `benchmark`, execute:

```sh
python3 reference.py
CPU=8 python3 run.py
python3 summarize.py
```

Escolha um processador lógico disponível no lugar de 8 se necessário. O diretório temporário `work` é criado localmente. A geração do arquivo e o cálculo de referência em Python ficam fora dos tempos. O código lida apenas com os dados sintéticos que ele próprio gera.

## Cargas

- **N corpos.** Grade de 32 por 32 em duas dimensões, massas unitárias, velocidade inicial zero, 64 passos de 0,01. Cada corpo percorre todos os 1.024 pontos em ordem, inclusive a si próprio (contribuição nula). A distância ao quadrado recebe 0,01 antes da raiz. Primeiro atualizamos as velocidades e depois as posições. São 67.108.864 interações. A saída inclui os bits das quatro componentes finais de cada corpo em precisão dupla.
- **Mandelbrot.** 1.200 por 800 pontos, origem em (-2, -1), passo de 1/400, até 384 iterações, escape quando o módulo ao quadrado supera 4. A soma por linha pondera as contagens pela coluna mais um. A comparação cobre 800 somas. Não prova igualdade pixel a pixel.
- **Filtro NDJSON.** Três milhões de linhas de formato fixo, 91.555.560 bytes. O identificador começa em zero e o valor é (id × 48271 + 12345) mod 1000000. O arquivo é carregado por inteiro. Um laço acumula os dígitos e usa a vírgula e a quebra de linha como delimitadores. Para valores de pelo menos 900 mil, conta registros e soma id mais valor. A referência calcula diretamente a partir dos números gerados. São 300 mil registros e soma 735002700000. O filtro pressupõe campos na ordem exata, sem escapes ou negativos. Não é um parser JSON geral nem uma comparação com jq.

## Protocolo

- Cada saída, incluindo aquecimentos, é comparada byte a byte com a referência em Python. Uma diferença aborta a sessão. As saídas numéricas são intencionais para manter o trabalho observável. A checagem ocorre fora do tempo medido.
- Uma CPU lógica para todo o processo e filhos, sem execução simultânea de variantes. CPU 8 do i5-14400F, irmã SMT 9. Sem reserva exclusiva, sem fixar frequência ou desativar turbo. Cache de arquivos aquecido. A máquina continuou em uso.
- Os quatro alvos principais usam otimização 3 e CPU nativa. C++20 em GCC e Clang usa a mesma fonte e desliga contração de ponto flutuante. Nenhum alvo usa fast-math. A variante Blood principal injeta `@overflow(wrap)` nas três funções medidas. Rust desliga verificações de overflow. A aritmética sem sinal do C++ é modular. Nenhum acumulador deve transbordar nos dados gerados. As variantes BloodCheck e RustCheck mantêm verificações de overflow. Outras diferenças de segurança, alocação e biblioteca permanecem.
- Blood emite um aviso sobre um erro conhecido de vetorização no Clang 23.1.5 local. A validação é específica destas entradas. A segunda compilação do C++ com GCC ajuda a identificar diferenças entre compiladores, mas não certifica a geração de código da Blood.
- Dois aquecimentos por carga e variante, seguidos de 18 blocos, cada um com os seis alvos. A ordem das cargas varia. Dentro de cada carga, três ciclos de seis ordens balanceadas por posição e precedência imediata. Semente 1729. Nenhuma amostra descartada. Cada medição usa processo novo. O auxiliar C cronometra de antes do fork até o wait4 com CLOCK_MONOTONIC_RAW. O pico de RSS vem de ru_maxrss em KiB, incluindo runtime e bibliotecas residentes, não apenas o heap.
- Compilação do executável completo em pasta nova com linkedição. Um aquecimento e quatro medições por alvo principal, uma em cada posição. Banco local novo e cache de objetos desligado em Blood, um worker e LTO off. Rust usa rustc direto. Toolchains e bibliotecas já instaladas, cache do sistema operacional preservado. Esse número não mede recompilação incremental. RSS de build não soma os picos de processos filhos.
- `results/raw.csv` inclui aquecimentos, ordem, tempo, RSS, preempções involuntárias e faltas maiores. `summary.csv` contém medianas, quartis inclusivos e extremos. `paired.csv` mostra medianas de razões de tempo dentro do mesmo bloco. Acima de 1, o numerador levou mais tempo. Limites percentis via 10 mil reamostragens de blocos por carga (semente 2031). São estimativas exploratórias desta sessão, sujeitas a autocorrelação e comparações múltiplas. Não há intervalo para os quatro builds.

## Controle adicional

Após observar a diferença entre os compiladores C++, rodei `CPU=8 python3 control.py`. Requer objdump e os binários gerados por run.py. Essa comparação exploratória alterna o mesmo GCC com e sem `-fno-tree-vectorize` em 18 pares, nove em cada ordem, depois de dois aquecimentos por configuração. O mesmo comparador valida todas as saídas. Os arquivos `results/control.csv` e `results/instructions.txt` guardam as medições e uma seleção das instruções. A opção afeta a vetorização de todo o binário compilado a partir da fonte. Não isola o custo de uma instrução.

## Resultados locais

Medianas em milissegundos. Os colchetes delimitam os quartis 25% e 75%. Para os builds, as quatro amostras servem só como estimativa. O pico residente é a mediana dos picos em MiB, na ordem corpos, Mandelbrot e filtro. O valor inclui o custo de iniciar o runtime. Não é uma estimativa de alocação do algoritmo isolado.

|Alvo|N corpos|Mandelbrot|NDJSON|Build|Picos em MiB|
|:---|---:|---:|---:|---:|---:|
|Blood|160.1 [156.7, 166.7]|216.5 [209.5, 222.0]|79.0 [78.1, 81.4]|2842.8 [2834.1, 2849.9]|2.02 / 2.02 / 89.27|
|Rust|163.8 [157.7, 166.3]|212.8 [209.4, 220.5]|85.2 [83.5, 88.8]|145.3 [143.5, 153.9]|2.40 / 2.27 / 89.37|
|GCC|75.6 [74.8, 79.7]|216.7 [214.2, 223.3]|66.8 [65.5, 68.2]|834.8 [824.6, 844.5]|4.20 / 3.94 / 90.97|
|Clang|163.7 [158.3, 167.8]|212.7 [210.8, 219.4]|79.5 [77.8, 81.8]|594.8 [592.8, 597.4]|4.16 / 3.93 / 91.03|
|BloodCheck|157.8 [155.7, 160.9]|212.1 [208.3, 216.8]|104.1 [102.2, 107.4]|n/a|2.02 / 2.02 / 89.27|
|RustCheck|163.0 [159.4, 167.2]|214.7 [209.8, 219.0]|82.3 [81.1, 83.4]|n/a|2.40 / 2.27 / 89.38|

Na simulação com GCC, o controle separado deu 78,0 ms com vetorização e 153,7 ms sem ela. A configuração da Blood também importa. O filtro passou de 79,0 ms com aritmética modular para 104,1 ms com verificação de overflow. A versão de Rust com a mesma classe de verificação ficou em 82,3 ms. O sinal da diferença entre as duas implementações depende dessa opção.

Os dados não medem produtividade de agentes, custo de prompts ou tempo de alteração incremental. Os programas são pequenos, executados em uma única thread e usam a mesma estratégia algorítmica, sem bibliotecas especializadas.
