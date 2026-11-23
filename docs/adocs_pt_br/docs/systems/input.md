# Sistema de entrada

`InputManager` converte eventos de teclado e mouse do Pygame em ações nomeadas. A lógica do jogo pode consultar essas ações em vez de verificar constantes de teclas diretamente em todo o código.

## Consultando ações

```python
if game.input.is_down("movement.forward"):
    player.move_forward()

if game.input.is_pressed("actions.jump"):
    player.jump()

if game.input.is_released("actions.jump"):
    player.finish_jump()
```

- `is_down(action)` retorna verdadeiro enquanto qualquer tecla/botão associado estiver pressionado.
- `is_pressed(action)` retorna verdadeiro durante o frame em que uma tecla/botão associado passa ao estado pressionado.
- `is_released(action)` retorna verdadeiro durante o frame em que uma tecla/botão associado passa ao estado solto.

Uma ação pode possuir vários vínculos. A consulta retorna verdadeiro se qualquer um deles corresponder ao estado atual.

## Ações padrão

Os padrões de fallback integrados incluem:

| Ação | Vínculos padrão |
|---|---|
| `movement.forward` | `W`, `UP` |
| `movement.backward` | `S`, `DOWN` |
| `movement.left` | `A`, `LEFT` |
| `movement.right` | `D`, `RIGHT` |
| `actions.jump` | `SPACE` |
| `actions.interact` | `E` |
| `engine.toggle_console` | `F2` |
| `mouse.primary` | `BUTTON1` |
| `mouse.secondary` | `BUTTON3` |

O arquivo `assets/configs/default/controls.json` é carregado e combinado com esses padrões de fallback.

## Formato do JSON de controles

As ações são agrupadas em um objeto JSON:

```json
{
  "movement": {
    "forward": ["W", "UP"],
    "backward": ["S", "DOWN"]
  },
  "actions": {
    "jump": ["SPACE"]
  }
}
```

O nome da ação se torna `grupo.acao`, como `movement.forward`.

Uma demonstração pode adicionar ou substituir vínculos:

```python
game.input.add_file("demos/my_game/controls.json")
```

`add_file()` combina as entradas do arquivo com o mapa de vínculos atual. Se a mesma ação já existir, o arquivo posterior substitui a lista de vínculos daquela ação.

## Alterando e salvando vínculos

```python
game.input.set_binding("actions.jump", ["SPACE", "W"], save=True)
```

`set_binding(action, keys, save=False)` aceita um nome de tecla ou uma lista. `save()` grava os vínculos atuais no caminho de controles configurado no gerenciador.

## Momento de processamento dos eventos

O runtime processa os eventos do Pygame antes de atualizar os objetos do jogo. `InputManager.end_frame()` limpa os conjuntos `pressed` e `released`, que duram apenas um frame, após a etapa de atualização. Consulte `is_pressed()` e `is_released()` durante a fase de atualização, não depois de `end_frame()`.

## Dispositivos suportados

A implementação atual suporta teclas do teclado e botões do mouse. Entrada de gamepad/controle não está implementada. Eventos de movimento e roda do mouse são tratados pela camada de eventos do Pygame, mas não são expostos como ações nomeadas de botão pelo `InputManager`.
