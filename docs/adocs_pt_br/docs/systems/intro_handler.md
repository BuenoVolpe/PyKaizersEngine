# Intro Handler

`IntroHandler` reproduz um GIF animado em uma superfície do Pygame, opcionalmente com áudio, antes do início do loop normal do jogo. O runtime o cria quando `configs.game.use_intro` está habilitado.

## Configuração do runtime

A configuração do jogo deve fornecer o caminho do GIF de abertura e pode fornecer um caminho de áudio:

```json
{
  "use_intro": true,
  "intro": {
    "gif_path": "assets/game/intro.gif",
    "audio_path": "assets/game/intro.ogg"
  }
}
```

Utilize a estrutura real em `assets/configs/default/game.json` como ponto de partida para a configuração do seu projeto.

## Uso direto

```python
from engine.handlers.intro import IntroHandler

intro = IntroHandler(
    surface=screen,
    gif_path="assets/game/intro.gif",
    sound_path="assets/game/intro.ogg",
    fps=60,
    fade_duration=500,
    background=(0, 0, 0),
)

completed = intro.play(skippable=True, wait_for_audio=True)
```

O GIF é carregado em frames e exibido na taxa de reprodução solicitada. O handler aceita uma duração de fade e uma cor de fundo. `play()` retorna um booleano que indica se a reprodução terminou normalmente ou foi interrompida, de acordo com o comportamento do handler.

## Pular a abertura e áudio

`skippable` define se a entrada do usuário pode interromper a reprodução. `wait_for_audio` define se a abertura deve aguardar o término do áudio, quando aplicável. A disponibilidade de áudio depende do mixer do Pygame e do ambiente de execução.

## Limitações

Este é um reprodutor de abertura inicial, não uma linha do tempo genérica de cutscenes, decodificador de vídeo ou editor de animação. Utilize um GIF e um arquivo de áudio opcional compatíveis com o ambiente Pygame/Pillow instalado.
