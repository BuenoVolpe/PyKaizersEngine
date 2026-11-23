# Logs e utilitários

O pacote `engine.utils` contém pequenos auxiliares compartilhados utilizados pelo runtime e pelos handlers. Esses auxiliares dão suporte à engine; não são sistemas de jogo independentes.

## Logs

Utilize o auxiliar `printlog`, de `engine.utils.log`, para emitir mensagens no formato de log da engine:

```python
from engine.utils.log import printlog

printlog.info("Game initialized")
printlog.warning("Optional asset was not found")
printlog.error("Could not load level")
```

O módulo de logs define uma saída formatada e métodos por nível de severidade. Consulte sua implementação para verificar os métodos e opções de formatação exatos.

## Auxiliares JSON

`engine.utils.json` contém funções de leitura e escrita de JSON utilizadas pelos sistemas de configuração e recursos. Prefira o auxiliar da engine quando o subsistema ao redor já o utilizar; para dados comuns e específicos do jogo, o módulo padrão `json` do Python pode ser mais claro.

## Outros utilitários

O pacote também inclui auxiliares para:

- Converter dicionários em objetos que permitem acesso por atributos (`dict_to_class`).
- Ordenar listas utilizando o auxiliar de ordenação da engine.
- Inspecionar informações sobre a origem da compilação/execução (`build_origin`).

Esses utilitários não substituem validação. Valide JSON externo e dados do jogo antes de depender deles.
