# Primeiros passos

## Requisitos

Utilize uma versão do Python compatível com as dependências listadas em `requirements.txt`. Instale as dependências do projeto a partir da raiz do repositório:

```bash
python -m pip install -r requirements.txt
```

Execute os comandos a partir da raiz do repositório. A configuração padrão da engine e os caminhos dos recursos são relativos a esse diretório.

## Execute as demonstrações

```bash
python -m demos.platformer
python -m demos.breakout
python -m demos.pairs
```

O guia de demonstrações descreve cada exemplo. Alguns documentos de demonstrações podem mencionar o comando `demos.arena`, mas o arquivo-fonte enviado não contém um pacote `demos/arena/`. Utilize os três pacotes de demonstração presentes neste arquivo.

## Primeiras experiências

Enquanto uma demonstração estiver em execução:

- Pressione **F2** para abrir o console de desenvolvimento (a menos que o atalho tenha sido alterado).
- Digite `help` para listar os comandos.
- Digite `objects` para inspecionar os objetos de runtime registrados.
- Digite `find player` para procurar um objeto/recurso que contenha esse texto.
- Pressione **F2** ou **Esc** para fechar o console.

## Organização do repositório

```text
assets/
  configs/
    default/       # Definições padrão de engine, jogo, configurações, caminhos e entrada
  engine/          # Texturas e áudios pertencentes à engine
demos/
  framework.py     # Classe-base compartilhada pelas demonstrações
  platformer/
  breakout/
  pairs/
engine/
  configs/
  devtools/
  handlers/
  input/
  object_registry/
  resource_string/
  signalbus/
  utils/
game/
  main/             # Módulos Pygame de eventos, tela, atualização e renderização
main.py
```

## Próximo passo

Leia [Criando um jogo](creating_a_game.md) para adaptar uma demonstração existente ou consulte os guias dos sistemas para entender cada serviço.
