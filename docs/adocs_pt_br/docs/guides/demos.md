# Demonstrações jogáveis

Execute os comandos a partir da raiz do repositório.

| Demonstração | Gênero | O que demonstra |
|---|---|---|
| `demos/platformer` | Jogo de plataforma | Spritesheet animado, paletas por mapa de cores, dados JSON de tiles/fases e comportamento de câmera implementado pela própria demonstração. |
| `demos/breakout` | Arcade | Paletas de blocos, fases definidas em JSON e lógica de pontuação/colisão específica do jogo. |
| `demos/pairs` | Jogo de memória | Interação com mouse, ícones de spritesheet e tonalização de imagens. |

## Comandos para iniciar

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

## Estrutura típica de uma demonstração

Uma demonstração pode conter:

- `game.json`: título da janela, identificador da classe de cena, resolução, cor de fundo, regras do jogo, textos de interface e script opcional de eventos para testes rápidos.
- `assets.json`: aliases nomeados para texturas, efeitos sonoros e músicas.
- `controls.json`: vínculos adicionais combinados aos vínculos padrão da engine.
- `levels.json`: dados de fases ou mapas de tiles utilizados pela demonstração.
- `game.py`: lógica da demonstração, normalmente implementada como subclasse de `demos.framework.Demo`.
- `__main__.py`: ponto de entrada do módulo.

Esses arquivos são interpretados pelo framework de demonstrações e por cada demonstração individual. Eles não são todos esquemas universais no nível da engine.

## Exemplo de recursos

```json
{
  "textures": {
    "hero": {"texture": "texture@pyk::characters.dave_sheet", "color": "blue", "colorkey": true},
    "coin": {"texture": "texture@pyk::items.generic_survival", "frame": "star", "color": "yellow"}
  },
  "sounds": {
    "coin": {"sound": "sound@pyk::sfx.collect", "volume": 0.6, "channel": "sfx"}
  },
  "music": {
    "theme": {"music": "music@pyk::music.minecraft-theme", "volume": 0.35}
  }
}
```

Auxiliares normalmente utilizados por uma demonstração:

```python
self.assets.texture("hero", frame=3)
self.assets.animator("hero", "walk_side")
self.sfx("coin")
```

O manifesto combina o volume definido em cada recurso com os níveis de volume principal e de canal, quando essas configurações são suportadas pela implementação do manifesto.

## Comandos específicos das demonstrações

A demonstração ativa pode registrar seus próprios comandos. Os comandos disponíveis dependem do código Python daquela demonstração; eles não são comandos universais da engine. Abra o console com **F2** e utilize `help`.

## Testes rápidos sem janela

`demos/smoke_test.py` inicia demonstrações configuradas em processos separados usando `SDL_VIDEODRIVER=dummy`. Ele lê scripts de eventos da entrada `smoke_test` de `game.json` de cada demonstração e envia eventos de teclado/mouse.

```bash
python demos/smoke_test.py
python demos/smoke_test.py --shots out
```

Também é possível informar o nome de uma demonstração para selecionar apenas uma:

```bash
python demos/smoke_test.py platformer
```

O modo sem janela é destinado a verificações automatizadas. Recursos dependentes de áudio ou de tela podem não estar disponíveis nesse ambiente.
