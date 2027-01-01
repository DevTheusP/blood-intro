# Exemplo em Blood

O programa mostra o título e o estado de uma tarefa. O tipo `Percent` limita o progresso ao intervalo de 0 a 100. A função `title` usa um título padrão quando o nome está vazio.

## Como executar

Com a [Blood](https://github.com/anomalyco/blood#readme) instalada, rode os comandos na raiz do projeto. A versão testada foi a 0.0.30.

```sh
blood check
blood test
blood run
```

Os dois testes conferem o estado de uma tarefa concluída e a escolha do título padrão. A saída esperada de `blood run` é `Relatório: pronto`.
