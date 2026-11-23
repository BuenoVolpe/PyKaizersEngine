# Console de desenvolvimento

O console de desenvolvimento dentro do jogo é uma interface de depuração do runtime. Por padrão, ele é aberto com **F2**; a tecla é lida do vínculo de entrada `engine.toggle_console`. Pressione **Esc** ou a tecla de alternância novamente para fechá-lo.

O console **não** avalia código Python arbitrário e não utiliza `eval()` nem `exec()`.

## Interação

O console oferece:

- Histórico de comandos com as setas para cima/baixo.
- Autocompletar com Tab para nomes de comandos.
- Strings entre aspas.
- Argumentos posicionais.
- Argumentos nomeados no formato `key=value`.
- Aliases e categorias de comandos.

Exemplos:

```text
help
help texture
objects
find player
info
fps
```

## Comandos integrados

| Comando | Exemplo | Finalidade |
|---|---|---|
| `help` | `help texture` | Lista comandos ou mostra a ajuda de um comando. |
| `clear` | `clear` | Limpa a saída do console. |
| `echo` | `echo "hello world"` | Imprime texto. |
| `print` | `print "hello world"` | Imprime texto. |
| `info` | `info` | Mostra informações do runtime. |
| `objects` | `objects` | Lista objetos registrados para atualização/renderização. |
| `find` | `find player` | Pesquisa objetos/recursos registrados. |
| `debug` | `debug false` | Ativa ou desativa o modo de depuração do runtime. |
| `select` | `select object@pyk::player` | Seleciona um objeto pelo nome no registro. |
| `get` | `get selected.score` | Lê um caminho de atributo. |
| `inspect` | `inspect selected.score` | Inspeciona um caminho de atributo. |
| `set` | `set selected.score 250` | Define um caminho de atributo. |
| `signal` | `signal signal@pyk::player.died "{}"` | Emite um sinal com um payload. |
| `sound` | `sound play sound@pyk::sfx.hit` | Reproduz ou interrompe um som. |
| `texture` | `texture texture@pyk::characters.dave 20 40 preview.dave` | Carrega e renderiza uma textura. |
| `render` | `render texture@pyk::characters.dave 20 40 preview.dave` | Alias/handler alternativo para pré-visualização de textura. |
| `render_remove` | `render_remove preview.dave` | Remove uma pré-visualização renderizada. |
| `fps` | `fps` | Mostra informações de tempo. |

Utilize `help <comando>` na engine em execução para consultar o esquema de argumentos e o uso oficial daquele comando.

## Caminhos de atributos

`get`, `inspect` e `set` resolvem caminhos de atributos públicos a partir da instância de `Game`. O prefixo `selected` refere-se ao objeto selecionado com `select`. Nomes iniciados por `_` são bloqueados. O resolvedor aceita chaves de dicionários e índices numéricos de listas. O comando `set` tenta converter o novo valor utilizando o tipo do valor existente.

Esses comandos são conveniências de depuração. Evite expor estados sensíveis ou inseguros por meio deles em um jogo distribuído ao público.

## Registrando um comando

```python
def heal_player(context, amount):
    player = context.game.player
    player.health = min(player.max_health, player.health + amount)
    return f"Player healed by {amount}"

game.console.register(
    "game.heal",
    heal_player,
    "Restore player health",
    {"amount": int},
    category="game",
    aliases=("heal",),
)
```

Os callbacks recebem primeiro um `CommandContext`, seguido pelos argumentos nomeados validados. As declarações aceitas incluem `str`, `int`, `float` e `bool`, ou dicionários contendo `type`, `default` e `required`.

## Categorias e metadados JSON

Os comandos podem receber categorias como `engine`, `debug`, `development`, `cheat`, `easteregg`, `game` ou `custom`. As categorias podem ser ativadas/desativadas pela API do console. Desativar uma categoria não remove o registro dos comandos.

`assets/configs/default/commands.json` armazena metadados de comandos cujos callbacks Python já foram registrados. O JSON não contém código de callback executável. O campo `resource` de um comando pode associar uma Resource String ao callback registrado.

Consulte [Criando comandos para o console](../guides/creating_commands.md) para mais exemplos.
