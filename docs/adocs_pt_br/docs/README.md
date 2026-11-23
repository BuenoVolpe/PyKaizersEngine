# Documentação da PyKaizersEngine

Bem-vindo à documentação da PyKaizersEngine. Ela descreve a engine conforme implementada neste repositório e diferencia os sistemas existentes das funcionalidades que ainda não são oferecidas.

## Comece por aqui

- [Visão geral do projeto](../README.md)
- [Primeiros passos](guides/getting_started.md)
- [Criando um jogo pequeno](guides/creating_a_game.md)
- [Criando um jogo de maior porte](guides/creating_a_larger_game.md)
- [Demonstrações jogáveis](guides/demos.md)

## Entenda a engine

- [Arquitetura e ciclo de um frame](architecture/overview.md)
- [Sistema de configurações](systems/configuration.md)
- [Resource Strings](systems/resource_strings.md)
- [Referência de Resource Type Marks](systems/resource_type_marks.md)
- [Signal Bus](systems/signal_bus.md)
- [Registro de objetos](systems/object_registry.md)
- [Sistema de entrada](systems/input.md)
- [Sistema de texturas](systems/textures.md)
- [Sistema de áudio](systems/audio.md)
- [Manifesto de recursos](systems/manifest.md)
- [Console de desenvolvimento](systems/developer_console.md)
- [Intro Handler](systems/intro_handler.md)
- [Logs e utilitários](systems/logging_and_utilities.md)

## Amplie a engine

- [Criando comandos para o console](guides/creating_commands.md)
- [Visão geral da API](api/overview.md)

## Convenções da documentação

Os exemplos de código usam caminhos e APIs presentes neste repositório. Salvo indicação explícita, os caminhos são relativos à raiz do repositório. Os exemplos JSON são ilustrativos; consulte os arquivos correspondentes em `assets/configs/default/` para conferir os valores padrão atuais.

A engine é uma engine **2D** em Python/Pygame. O repositório atualmente não implementa renderizador 3D, motor de física, grafo de cenas, sistema de entidades-componentes ou entrada por gamepad. A existência de uma Resource String type mark ou de um campo de configuração não significa que exista um subsistema completo para aquela funcionalidade.
