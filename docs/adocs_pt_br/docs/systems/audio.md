# Sistema de áudio

`Game.sound_handler` é uma camada sobre o mixer do Pygame para efeitos sonoros e músicas de fundo. Ele resolve caminhos de arquivos comuns e Resource Strings de áudio, além de armazenar efeitos sonoros carregados em cache.

## Efeitos sonoros

```python
game.sound_handler.play("assets/audio/jump.wav", volume=0.8)
```

Um som pode ser carregado explicitamente e reutilizado:

```python
sound = game.sound_handler.load("assets/audio/click.wav", name="ui_click")
game.sound_handler.play(sound)
game.sound_handler.unload("ui_click")
```

`play()` aceita um caminho, uma Resource String ou um `pygame.mixer.Sound` já carregado. As opções de reprodução incluem repetições, tempo máximo de reprodução, duração de fade-in e volume.

## Música

```python
game.sound_handler.play_music(
    "assets/audio/theme.ogg",
    loops=-1,
    fade_ms=500,
)
game.sound_handler.pause_music()
game.sound_handler.resume_music()
game.sound_handler.stop_music(fade_ms=300)
```

A música é gerenciada pelo canal de música do Pygame e carregada a partir de um caminho de arquivo resolvido pelo handler.

## Resolução de Resource Strings

Exemplos:

```text
sound@pyk::sfx.hit
music@pyk::music.theme
```

O namespace `pyk` é resolvido em relação ao diretório de áudio da engine configurado; o namespace do jogo é resolvido em relação ao diretório de áudio do jogo. Quando a extensão é omitida, o handler tenta a extensão configurada e extensões alternativas suportadas.

Utilize `exists(source)` para verificar se uma origem pode ser resolvida para um arquivo existente.

## Volume

O handler permite definir o volume da música e o volume dos efeitos sonoros armazenados em cache. Os valores são limitados ao intervalo válido do mixer do Pygame. Ao utilizar o auxiliar `Manifest`, o volume individual do recurso e os volumes principal/de canal configurados são combinados pela camada do manifesto.

## Inicialização e limpeza

O mixer é inicializado sob demanda, quando o áudio é necessário pela primeira vez. Em uma máquina sem interface gráfica ou sem dispositivo de áudio disponível, a inicialização pode falhar. O handler informa isso como `RuntimeError` quando a reprodução é tentada, em vez de fazer a importação do módulo falhar.

`shutdown()` interrompe a reprodução, limpa os sons em cache e encerra o mixer somente se este handler tiver sido responsável por inicializá-lo. `Game.shutdown()` chama esse método.
