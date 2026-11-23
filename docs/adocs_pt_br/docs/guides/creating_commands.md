# Criando comandos para o console

O console de desenvolvimento pode disponibilizar ações selecionadas do jogo por meio de callbacks Python registrados explicitamente. Essa abordagem é mais segura e fácil de documentar do que permitir a avaliação arbitrária de código Python.

## Registrando um comando

```python
def add_coins(context, amount):
    context.game.player.coins += amount
    return f"Added {amount} coins"

game.console.register(
    "game.coins.add",
    add_coins,
    "Add coins to the player",
    {"amount": int},
    category="cheat",
    aliases=("coins.add",),
)
```

O callback recebe primeiro um objeto `CommandContext`. Ele fornece acesso ao `game` ativo, ao `console` e ao objeto/nome atualmente selecionado. Os argumentos declarados são convertidos e passados como argumentos nomeados.

Execute o comando no console:

```text
game.coins.add 250
coins.add amount=250
```

## Esquemas de argumentos

Um esquema simples associa nomes de parâmetros a tipos Python:

```python
{"amount": int, "reason": str}
```

Um parâmetro também pode ser descrito por um dicionário:

```python
{
    "amount": {"type": int, "required": True},
    "reason": {"type": str, "default": "debug"},
    "silent": {"type": bool, "default": False}
}
```

As conversões nativas suportadas são `str`, `int`, `float` e `bool`. Textos booleanos aceitos: `true/1/yes/on` e `false/0/no/off`. Outros conversores chamáveis também são aceitos.

Os argumentos podem ser posicionais ou nomeados. O tokenizer do console aceita strings entre aspas:

```text
game.message "Hello player"
game.message text="Hello player"
```

## Forma com decorator

```python
@game.console.command(
    "game.heal",
    description="Restore player health",
    parameters={"amount": int},
    category="game",
)
def heal(context, amount):
    context.game.player.health = min(
        context.game.player.max_health,
        context.game.player.health + amount,
    )
```

## Registro por Resource String

Um comando pode ser associado a uma Resource String:

```python
game.console.register(
    "game.coins",
    add_coins,
    "Set the player's coins",
    {"amount": int},
    category="cheat",
    resource="command@game::coins",
)
```

O callback é registrado no gerenciador de Resource Strings. O console pode então invocar o comando por meio do identificador do recurso:

```text
command@game::coins 250
```

Se as definições de comandos forem carregadas de JSON, registre primeiro o callback Python. O JSON fornece metadados e uma referência Resource String; ele não implementa o callback.

## Removendo o registro

```python
game.console.unregister("game.coins.add")
```

Remover o registro de um comando elimina seu nome e seus aliases do console. Não presuma que isso desfaça todos os registros externos de Resource Strings; gerencie esses registros separadamente se o jogo precisar disso.

## Segurança

Não adicione comandos que avaliem Python fornecido pelo usuário, comandos de shell ou expressões irrestritas. Registre operações específicas, com tipos de argumentos explícitos, e valide as restrições próprias do jogo dentro do callback.
