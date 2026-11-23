# Visão geral da API

Esta página apresenta os principais módulos voltados ao uso pelos projetos. Ela não é uma referência de API gerada e exaustiva; os arquivos de implementação continuam sendo a fonte definitiva para as assinaturas exatas.

## Runtime

| Módulo | Classe/objeto principal | Finalidade |
|---|---|---|
| `main.py` | `Game` | Inicializa os serviços e controla o loop principal. |
| `engine.core` | `EngineContext`, `EngineLifecycle` | Utilitários leves de contexto e ciclo de vida. |
| `game.main.display` | `Display` | Cria a janela e a superfície principal. |
| `game.main.pyevents` | `PyEvents` | Coleta e distribui eventos do Pygame. |
| `game.main.updater` | `Updater` | Atualiza os objetos registrados para atualização. |
| `game.main.renderer` | `Renderer` | Desenha imagens registradas e a interface do console. |

## Serviços da engine

| Módulo | API principal | Finalidade |
|---|---|---|
| `engine.configs` | `configs`, `ConfigManager` | Carrega e acessa grupos de configuração. |
| `engine.resource_string` | `ResourceStringManager` | Interpreta, registra, define e resolve identificadores. |
| `engine.object_registry` | `ObjectRegistry` | Armazena e localiza objetos Python. |
| `engine.signalbus` | `signalbus`, `SignalBus`, `SignalEmitter` | Distribui eventos por publicação/assinatura. |
| `engine.input` | `InputManager` | Ações nomeadas de teclado e mouse. |
| `engine.devtools` | `DeveloperConsole` | Comandos de runtime registrados explicitamente. |

## Handlers de recursos

| Módulo | API principal | Finalidade |
|---|---|---|
| `engine.handlers.texture` | `TextureHandler` | Carrega, transforma e armazena em cache imagens do Pygame. |
| `engine.handlers.texture.sheet` | `SpriteSheet`, `Animation`, `Animator` | Metadados de spritesheets e estado de animação. |
| `engine.handlers.sound` | `SoundHandler` | Reprodução de efeitos sonoros e música. |
| `engine.handlers.manifest` | `Manifest` | Aliases nomeados para recursos do jogo. |
| `engine.handlers.intro` | `IntroHandler` | Reprodução de GIF de abertura. |

## Fluxo de dados importante

- Os eventos do Pygame são coletados por `PyEvents`.
- Os eventos de teclado e mouse são encaminhados ao `InputManager`.
- Os objetos do jogo são atualizados pelo `Updater`.
- O `Renderer` desenha os elementos registrados na superfície principal e a apresenta na tela.
- O `ResourceStringManager` resolve objetos Python registrados e aliases configurados.
- Os handlers de textura e áudio interpretam Resource Strings de recursos e carregam arquivos dos diretórios configurados.
- O Signal Bus distribui callbacks; ele não envia eventos pela rede.

## Recomendações para a API pública

Prefira utilizar, no código do jogo, os serviços expostos pela instância de `Game`. Evite depender de membros privados iniciados por `_`; eles são detalhes de implementação e podem mudar.

Para exemplos e comportamentos específicos, consulte os guias individuais de cada sistema, listados no [índice da documentação](../README.md).
