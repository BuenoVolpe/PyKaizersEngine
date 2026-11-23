# Sistema de texturas

`TextureHandler` carrega imagens utilizando Resource Strings e pode selecionar frames de spritesheets, aplicar paletas de mapas de cores, inverter, escalar, redimensionar e rotacionar imagens. Ele é construído sobre superfícies do Pygame.

## Carregando uma textura

```python
image = game.texture_handler.get(
    "texture@pyk::characters.dave_sheet",
    {"frame": 17, "color": "blue", "scale": 2},
)
```

Com os caminhos padrão, `texture@pyk::characters.dave_sheet` é resolvida para uma imagem dentro de `assets/engine/textures/`. Recursos pertencentes ao jogo utilizam o namespace do jogo e o diretório de texturas configurado para ele.

Se existir um arquivo JSON de metadados com o mesmo nome-base ao lado da imagem, o carregador de texturas o lê.

## Parâmetros

Os parâmetros podem estar embutidos na Resource String, ser fornecidos nos metadados ou ser passados para `get()`. Os parâmetros explícitos passados para `get()` substituem os parâmetros embutidos na Resource String, que por sua vez substituem os valores dos metadados/padrão.

| Parâmetro | Significado |
|---|---|
| `frame` | Seleciona um frame do spritesheet por índice, nome, `[coluna, linha]` ou `[x, y, largura, altura]`. |
| `rect` | Seleciona uma região utilizando `[x, y, largura, altura]`. |
| `color` | Aplica uma paleta do mapa de cores por nome ou índice de linha. |
| `colorkey` | Solicita a remoção da cor-chave magenta configurada. |
| `flip_x`, `flip_y` | Inverte horizontal ou verticalmente. |
| `scale` | Multiplica as dimensões da imagem. |
| `width`, `height` | Define as dimensões de saída. |
| `angle` | Rotaciona o resultado. |

O fluxo de transformação é: seleção de frame/região, aplicação do mapa de cores, inversão, ajuste de tamanho e, por fim, rotação.

As variantes transformadas são armazenadas em cache. O cache é limitado por entrada de textura; quando o limite de variantes configurado é atingido, uma entrada mais antiga é descartada.

## Metadados de spritesheet

Um arquivo de metadados de textura pode definir um `sheet`:

```json
{
  "convert_alpha": true,
  "sheet": {
    "frame_width": 16,
    "frame_height": 16,
    "frames": {
      "front": 0,
      "jump": 21,
      "bush": [0, 0, 48, 48]
    },
    "animations": {
      "walk_side": {"frames": [16, 17, 18, 17], "fps": 8},
      "walk_front": {"row": 2, "count": 3, "fps": 8}
    }
  }
}
```

Os campos opcionais do spritesheet incluem `columns`, `rows`, `margin` e `spacing`. Índices numéricos de frames seguem a ordem da esquerda para a direita e, depois, de cima para baixo. Frames nomeados podem ser índices ou retângulos explícitos.

```python
sheet = game.texture_handler.get_sheet("texture@pyk::characters.dave_sheet")
from engine.handlers.texture import Animator

animator = Animator(sheet, "walk_side")
animator.update(delta_time)
image = game.texture_handler.get(
    "texture@pyk::characters.dave_sheet",
    {"frame": animator.frame},
)
```

`convert_alpha` é verdadeiro por padrão. Defina-o como falso nos metadados quando desejar uma conversão opaca. Consulte as implementações de `SpriteSheet` e `Animator` para verificar o comportamento preciso de temporização da animação e seleção de frames.

## Mapas de cores

O mapa de cores da engine é configurado por meio das definições de caminhos. Um mapa de cores específico do jogo tem prioridade sobre o mapa da engine quando seu arquivo de imagem existe.

Conceitualmente:

- A linha 0 contém as cores de origem utilizadas pelos sprites.
- As linhas seguintes definem paletas de substituição, com colunas alinhadas à linha 0.
- Células transparentes da paleta podem tornar transparentes as cores de origem correspondentes.
- Cores de origem que não aparecem na linha 0 permanecem inalteradas, preservando detalhes como contornos.
- O JSON do mapa de cores associa nomes de paletas a índices de linha e configura o comportamento para entradas de paleta ausentes.

Exemplo de mapeamento:

```json
{
  "names": {"green": 2, "gray": 3, "yellow": 4},
  "unmapped": "clamp"
}
```

Os metadados da textura também podem especificar `colors` (uma lista de paletas permitidas), `use_colorkey` e `use_colorkey_on_color_map`.

A API do mapa de cores expõe cores de paleta por nome ou linha, por exemplo:

```python
game.texture_handler.color_map.colors("green")
```

## Cache e erros

Os dados de textura são acompanhados no atlas/registro de texturas. Uma textura ausente ou inválida pode gerar a textura de erro da engine em vez de uma imagem utilizável. Verifique os logs, a Resource String, o namespace, o diretório configurado, o caminho da imagem e os metadados.

## Classes relacionadas

O pacote de texturas inclui `TextureAtlas`, `TextureRegistry`, `TextureLoader`, `TextureTransformer`, `TextureData`, `SpriteSheet`, `Animation` e `Animator`. Essas classes separam as responsabilidades de registro, carregamento de arquivos, metadados, transformação e animação.
