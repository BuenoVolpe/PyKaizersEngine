# Registro de objetos (Object Registry)

`ObjectRegistry` é uma tabela de consulta thread-safe para objetos Python. Ela permite que sistemas localizem objetos de runtime registrados por identificadores de texto estáveis.

Ele não instancia, atualiza, renderiza, controla a propriedade nem destrói automaticamente os objetos armazenados.

## Uso básico

```python
from engine.object_registry import ObjectRegistry

registry = ObjectRegistry()
registry.register("object@game::player", player)

player = registry.require("object@game::player")
registry.unregister("object@game::player")
```

## API

| Método | Comportamento |
|---|---|
| `register(identifier, obj, replace=False)` | Armazena um objeto. Rejeita um objeto diferente sob um identificador existente, a menos que `replace=True`. |
| `get(identifier, default=None)` | Retorna o objeto ou o valor padrão fornecido. |
| `require(identifier)` | Retorna o objeto ou lança `KeyError`. |
| `unregister(identifier)` | Remove uma entrada e retorna se ela existia. |
| `contains(identifier)` | Verifica se um identificador está registrado. |
| `items()` | Retorna uma cópia estável em forma de tupla das entradas. |
| `clear()` | Remove todas as entradas. |
| `len(registry)` | Retorna o número de entradas registradas. |

Os identificadores devem ser strings não vazias após a remoção de espaços nas extremidades. `None` não pode ser registrado como objeto.

## Integração com Resource Strings

`ResourceStringManager` utiliza um `ObjectRegistry` para tipos de recursos semelhantes a objetos, incluindo `object`, `gameobject`, `system` e `handler`. Registrar um desses tipos pelo gerenciador também o registra no registro associado.

O runtime cria seu próprio registro e expõe serviços importantes por identificadores como `object@pyk::game`, `object@pyk::renderer` e `object@pyk::console`.

## Ciclo de vida

O registro armazena referências. Remover o registro de um objeto elimina a entrada de consulta, mas não chama um destrutor nem libera o objeto de outra forma. O jogo continua responsável pelo ciclo de vida dos objetos.
