# Arquitetura e ciclo de vida dos frames

## O que é a engine

A PyKaizersEngine é um runtime de jogos em Python construído sobre o Pygame. Seu modelo atual de renderização é 2D: o código do jogo atualiza objetos Python e envia imagens para uma superfície do Pygame. Ao redor desse ciclo, a engine oferece serviços reutilizáveis, incluindo configurações, entrada, busca de recursos, carregamento de texturas e áudio, sinais, localização de objetos e um console de desenvolvimento.

A engine não é um editor completo nem um framework genérico que já inclua todos os subsistemas possíveis. Regras específicas do jogo, entidades, colisões, fases e comportamento da interface são implementados pelo próprio jogo ou demonstração.

## Objeto principal do runtime

`Game` é definido no arquivo `main.py`, na raiz do repositório. Ao instanciá-lo, os serviços do runtime são inicializados e os recursos definidos por configuração são carregados. Entre os principais serviços expostos em uma instância de `Game` estão:

| Atributo | Responsabilidade |
|---|---|
| `object_registry` | Tabela de consulta dos objetos de runtime registrados. |
| `resource_string_manager` | Interpreta, registra, define e resolve Resource Strings. |
| `input` | Acompanha o estado do teclado/mouse e as ações nomeadas. |
| `display` | Cria a janela e a superfície principal de desenho. |
| `pyevents` | Coleta e distribui eventos do Pygame. |
| `updater` | Atualiza os objetos registrados para atualização. |
| `renderer` | Desenha imagens registradas e o console de desenvolvimento. |
| `texture_handler` | Carrega e transforma imagens. |
| `sound_handler` | Carrega e reproduz efeitos sonoros e músicas. |
| `console` | Executa comandos de desenvolvimento registrados explicitamente. |
| `intro_handler` | Abertura opcional, quando habilitada pela configuração do jogo. |

O módulo também utiliza objetos compartilhados expostos por `game.globalclasses` e um Signal Bus no nível do módulo. Esses são serviços compartilhados convenientes, não instâncias isoladas para cada jogo.

## Ciclo de um frame

`Game.run()` executa a abertura opcional e, em seguida, repete estas operações:

1. Mede o tempo decorrido usando `time.perf_counter()`.
2. Acumula o tempo decorrido em `game.time` (milissegundos).
3. Coleta e processa eventos por meio de `PyEvents.handle()`.
4. Encerra o loop se um evento de saída for informado.
5. Atualiza os objetos registrados por meio de `Updater.update()`.
6. Limpa os estados de entrada que duram apenas um frame com `InputManager.end_frame()`.
7. Desenha as imagens registradas no renderer e o console.
8. Atualiza a tela e aplica o limite de frames configurado.

`Game.step(delta_time)` contém a parte de eventos, atualização, reinicialização dos estados de entrada e renderização de um frame. `Game.run()` controla a medição externa de tempo e a atualização da tela.

### Delta time

`delta_time` é medido em segundos. Utilize-o para que movimento e animação não dependam da taxa de frames:

```python
player.x += player.speed * delta_time
```

O acumulador `game.time` está em milissegundos. Não misture essas unidades.

## Objetos de atualização e renderização

`Updater` e `Renderer` mantêm coleções separadas:

- Objetos adicionados ao updater devem oferecer o comportamento de atualização esperado por `Updater.update(delta_time)`.
- Imagens adicionadas ao renderer são desenhadas na superfície principal e depois apresentadas na tela.
- O sistema de eventos possui seu próprio mecanismo de registro para objetos que recebem eventos.

O contrato exato de cada objeto é definido pela implementação correspondente em `game/main/`. Esses registros não criam automaticamente entidades de jogo, não realizam detecção de colisão e não gerenciam o ciclo de vida dos objetos.

## Encerramento

`Game.run()` chama `shutdown()` em um bloco `finally`. O encerramento para e libera o handler de áudio e chama `pygame.quit()`. Se o código do jogo criar outros recursos externos, deverá liberá-los em seu próprio processo de encerramento.

## Limites importantes da implementação

- A renderização utiliza blitting de superfícies 2D do Pygame.
- Não existe solver de física ou colisão integrado.
- Não existe API universal de cenas, fases ou entidades.
- O `InputManager` não oferece suporte a gamepads.
- O console de desenvolvimento não executa Python arbitrário.
- As type marks de Resource Strings classificam identificadores; não criam loaders por conta própria.
