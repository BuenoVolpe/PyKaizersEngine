# Resource Strings

Resource Strings são identificadores estruturados utilizados para nomear e resolver recursos da engine. Elas oferecem um formato consistente de referência para texturas, sons, objetos, comandos, sinais e aliases definidos pela configuração.

São identificadores, não caminhos de sistema de arquivos nem código executável.

## Exemplos comuns

```text
texture@pyk::characters.dave_sheet
sound@pyk::sfx.collect
music@pyk::music.theme
object@pyk::player
command@pyk::help
signal@pyk::player.died
config@game::controls
```

Os tipos de recurso e separadores exatos podem ser configurados na configuração da engine. Os exemplos acima utilizam as convenções padrão deste repositório.

## Estrutura

Uma Resource String contém uma type mark, um namespace e um contexto/caminho de recurso, separados por delimitadores configurados. O parser também aceita parâmetros estruturados e segmentos adicionais. Consulte `engine/resource_string/parser/` para encontrar a gramática e as regras de validação definitivas.

Um modelo mental útil:

- **Tipo:** que tipo de recurso está sendo referenciado (por exemplo, `texture`).
- **Namespace:** qual domínio de recursos é seu proprietário (normalmente `pyk` para recursos da engine e `game` para recursos do jogo).
- **Nome do recurso:** caminho/nome lógico dentro daquele namespace.
- **Parâmetros:** valores opcionais utilizados por sistemas como o handler de texturas.

## Interpretar, registrar e resolver

```python
reference = game.resource_string_manager.parse("object@pyk::player")

game.resource_string_manager.register("object@pyk::player", player)
player = game.resource_string_manager.require("object@pyk::player")
```

Métodos importantes:

| Método | Comportamento |
|---|---|
| `parse(value)` | Interpreta uma string em um `ResourceReference`. |
| `register(identifier, value, replace=False)` | Registra um valor Python concreto. |
| `resolve(identifier, default=None)` | Resolve um valor registrado ou alias; retorna o padrão se não encontrar. |
| `require(identifier)` | Resolve um valor ou lança `KeyError` se estiver ausente. |
| `unregister(identifier)` | Remove um valor registrado. |
| `define(alias, target, replace=False)` | Define um alias de uma Resource String para outra. |
| `load_definitions(path)` | Carrega mapeamentos de aliases a partir de JSON. |
| `items()` | Retorna uma cópia das entradas de recursos concretos registrados. |

Recursos com type marks semelhantes a objetos (atualmente `object`, `gameobject`, `system` e `handler`) também são espelhados no `ObjectRegistry` associado.

## Aliases em JSON

Um arquivo de definições pode conter:

```json
{
  "resources": {
    "texture@game::hero": "texture@pyk::characters.dave_sheet",
    "sound@game::pickup": "sound@pyk::sfx.collect"
  }
}
```

Carregue-o com:

```python
game.resource_string_manager.load_definitions("assets/configs/default/resources.json")
```

Os aliases são resolvidos quando solicitados. Aliases circulares geram `ValueError`.

## Parâmetros e referências

A interpretação retorna um `ResourceReference`. A representação interpretada separa o identificador normalizado do recurso de seus parâmetros temporários. Cada sistema decide quais parâmetros entende. Por exemplo, `TextureHandler.get()` combina parâmetros de metadados/padrão, parâmetros embutidos na Resource String e parâmetros explícitos da chamada; os parâmetros explícitos da chamada têm prioridade.

## Resource Type Marks

Consulte a [referência de Resource Type Marks](resource_type_marks.md) para ver a explicação de cada marca padrão, quais são suportadas ativamente e quais ainda são convenções reservadas.

## Type marks não são loaders

Adicionar uma type mark a `assets/configs/default/engine.json` apenas torna esse tipo reconhecível pelo sistema de identificadores. Isso não implementa automaticamente carregamento, validação, cache ou comportamento para aquele tipo. Um handler precisa oferecer suporte explícito a ele.
