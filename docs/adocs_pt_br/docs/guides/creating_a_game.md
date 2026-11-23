# Criando um jogo pequeno

Este guia é voltado a protótipos, game jams, experimentos e jogos pequenos, com poucas telas, assets e sistemas de gameplay. Mantenha o projeto simples até que suas necessidades justifiquem uma estrutura maior.

## Comece por um exemplo funcional

A maneira mais simples de começar neste repositório é copiar uma pasta adequada de `demos/` e adaptar sua classe Python de jogo e suas configurações. As demonstrações mostram como o runtime atual é utilizado; são exemplos, não um formato formal de projeto gerado por editor.

Um projeto pequeno pode começar com uma estrutura como esta:

```text
MeuJogoPequeno/
├── assets/
│   ├── configs/
│   └── game_assets/
├── game/
│   └── game.py
└── main.py
```

Esta é uma organização ilustrativa. Se você estiver copiando uma demonstração, preserve a estrutura de ponto de entrada e módulos utilizada por ela até entender como é executada.

## Arquivos comuns

Um jogo baseado em uma demonstração pode utilizar:

- `__main__.py`: ponto de entrada do módulo, utilizado com `python -m demos.<nome>`.
- `game.py`: lógica específica do jogo, geralmente uma subclasse de `demos.framework.Demo`.
- `game.json`: configurações do jogo/janela e valores lidos pela demonstração.
- `assets.json`: aliases amigáveis para texturas, sons e músicas.
- `controls.json`: vínculos de entrada adicionais ou substitutos.
- `levels.json`: dados opcionais de fases lidos pelo próprio código do jogo.

Nem todo projeto precisa de todos esses arquivos. A engine não interpreta automaticamente chaves JSON arbitrárias; o framework da demonstração ou o código do seu jogo precisa lê-las.

## Fluxo de trabalho recomendado

1. Escolha a demonstração jogável mais próxima e execute-a antes de alterar qualquer coisa.
2. Copie-a para um novo pacote/pasta e renomeie os módulos Python relevantes.
3. Mantenha apenas os arquivos de configuração realmente necessários para o jogo.
4. Coloque os assets do jogo em uma subpasta claramente identificada dentro de `assets/`.
5. Enquanto o projeto for pequeno, mantenha a lógica em um ou poucos arquivos Python.
6. Execute o jogo a partir da raiz do repositório e verifique se os caminhos relativos de assets/configurações são resolvidos.
7. Adicione módulos somente quando um arquivo ficar difícil de entender ou acumular responsabilidades sem relação entre si.

## Aliases de assets

O `assets.json` de uma demonstração pode fornecer nomes amigáveis para Resource Strings da engine:

```json
{
  "textures": {
    "hero": {
      "texture": "texture@pyk::characters.hero",
      "color": "blue"
    }
  },
  "sounds": {
    "jump": {
      "sound": "sound@pyk::sfx.jump",
      "volume": 0.7,
      "channel": "sfx"
    }
  }
}
```

Utilize o `Manifest` disponibilizado pelo framework da demonstração para recuperar assets pelo nome. Consulte [Manifesto de recursos](../systems/manifest.md).

## Mantenha o escopo realista

A engine atual não oferece sistema universal de entidades, motor de colisão, gerenciador de cenas ou editor de fases. Um jogo pequeno deve implementar apenas as regras de que precisa. Por exemplo, um jogo arcade simples pode precisar apenas de um objeto de jogador, algumas funções de atualização, verificações de colisão e uma variável de pontuação.

Quando o projeto crescer e passar a ter várias fases, muitos assets ou diversos sistemas independentes de gameplay, migre para a estrutura descrita em [Criando um jogo de maior porte](creating_a_larger_game.md). Para detalhes das configurações, consulte [Sistema de configurações](../systems/configuration.md).
