# PyKaizersEngine

A PyKaizersEngine é uma **engine de jogos 2D em Python**, construída sobre o Pygame. Ela oferece um runtime reutilizável e sistemas de apoio para projetos de jogos:

- **Resource Strings** para identificadores estruturados de recursos e aliases.
- **Signal Bus** para comunicação interna por publicação e assinatura de eventos.
- Carregamento de texturas, spritesheets, ferramentas auxiliares de animação e mapas de cores.
- Reprodução de efeitos sonoros e músicas.
- Configurações baseadas em JSON e ações nomeadas para teclado e mouse.
- Registro de objetos e console de desenvolvimento dentro do jogo.
- Um ciclo simples de eventos, atualização e renderização.

A engine deixa intencionalmente as regras e estruturas específicas de cada jogo — como entidades, colisões, fases e sistemas de gameplay — sob responsabilidade do código do próprio jogo. Atualmente, ela não é uma engine 3D e não inclui motor de física, editor de cenas, sistema universal de entidades-componentes ou suporte a controles/gamepads.

## Requisitos e instalação

Execute os comandos a partir da pasta raiz do repositório:

```bash
python -m pip install -r requirements.txt
```

## Executando uma demonstração

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

Pressione **F2** para abrir o console de desenvolvimento enquanto uma demonstração estiver em execução. Use `help` para consultar os comandos disponíveis.

## Estrutura do repositório

```text
assets/       Configurações padrão e recursos pertencentes à engine
demos/        Exemplos jogáveis e framework compartilhado das demonstrações
engine/       Sistemas e handlers reutilizáveis da engine
game/         Subsistemas do runtime Pygame (eventos, atualização, tela e renderização)
docs/         Guias e documentação dos sistemas
main.py       Ponto de entrada do runtime do jogo
```

## Documentação

Comece pelo [índice da documentação](docs/README.md), depois leia [Primeiros passos](docs/guides/getting_started.md) e [Criando um jogo](docs/guides/creating_a_game.md).

Os documentos desta versão estão em português brasileiro. Salvo indicação em contrário, os comandos devem ser executados a partir da raiz do repositório.
