# Criando um jogo de maior porte

Este guia apresenta uma forma recomendada de organizar um jogo maior feito com a PyKaizersEngine. Trata-se de uma convenção de organização do projeto, não de um formato gerado por editor nem de um carregador automático de projetos. A engine continua responsável pelos serviços de runtime que já implementa; o código do jogo é responsável pelos sistemas específicos do jogo e por decidir como seus dados serão carregados.

## Separação recomendada

Em um projeto com várias fases, muitos recursos e diversos módulos de gameplay, mantenha três responsabilidades separadas:

1. **Configurações da engine:** mantenha os arquivos de configuração consumidos pela engine no local esperado pelo runtime atual, normalmente `assets/configs/`.
2. **Assets do jogo:** crie uma pasta pertencente ao jogo dentro de `assets/` e coloque nela texturas, áudio, mapas, fontes e outros dados do jogo.
3. **Código-fonte do jogo:** mantenha os módulos Python específicos do jogo em um pacote/pasta com nome próprio ou reutilize o pacote `game/` existente no repositório, caso queira seguir a organização atual.

Uma estrutura possível:

```text
MeuJogo/
├── assets/
│   ├── configs/
│   │   ├── game.json
│   │   ├── settings.json
│   │   ├── controls.json
│   │   ├── paths.json
│   │   └── resources.json
│   └── meu_jogo/
│       ├── textures/
│       ├── audio/
│       ├── maps/
│       └── fonts/
├── meu_jogo/                # pacote Python específico do jogo
│   ├── __init__.py
│   ├── states/
│   ├── entities/
│   ├── systems/
│   └── data/
├── main.py                  # ponto de entrada do projeto
└── requirements.txt
```

Os nomes `MeuJogo` e `meu_jogo` são exemplos. Escolha um padrão de nomenclatura e mantenha-o. Evite criar várias raízes concorrentes para o mesmo jogo.

## Arquivos de configuração

Utilize `assets/configs/` para os arquivos JSON que o sistema de configurações da engine deve ler. O repositório já utiliza esse local e inclui padrões em `assets/configs/default/`. Entre os arquivos comuns estão:

- `game.json`: identidade do jogo e valores relacionados à janela, além das configurações de introdução quando utilizadas.
- `settings.json`: preferências do runtime, como limite de FPS e exibição de FPS.
- `paths.json`: caminhos utilizados pela configuração de caminhos da engine.
- `controls.json`: associações de ações a entradas.
- `resources.json`: definições/aliases de Resource Strings.
- `commands.json`: definições de comandos do console de desenvolvimento.

Você pode adicionar outros JSON para o seu jogo, mas lembre-se de que a engine **não entende automaticamente** chaves arbitrárias ou esquemas específicos do jogo. Seu código Python precisa carregar e interpretar esses arquivos personalizados, ou você precisa conectá-los deliberadamente ao gerenciador de configurações existente.

### Comportamento importante dos caminhos

O código atual de configuração utiliza caminhos relativos ao diretório de trabalho do processo e possui padrões baseados em `assets/configs/`. Execute o jogo a partir da raiz do projeto, a menos que tenha alterado e testado deliberadamente a configuração de caminhos. Não presuma que mover os arquivos para qualquer pasta fará a engine encontrá-los. Ao modificar esse comportamento, consulte `engine/configs/paths.py`, `engine/configs/__init__.py` e as classes de configuração relevantes.

Se a engine for utilizada como dependência em um repositório separado para o jogo, defina explicitamente onde ficará a pasta `assets/configs/` esperada pelo runtime. A implementação atual não deve ser tratada como se fornecesse automaticamente raízes de configuração isoladas para cada jogo.

## Assets do jogo

Crie uma pasta dedicada, como `assets/meu_jogo/`. Organize-a por categoria de asset ou por funcionalidade. Por exemplo:

```text
assets/meu_jogo/
├── textures/
│   ├── characters/
│   ├── environment/
│   └── interface/
├── audio/
│   ├── music/
│   └── sfx/
├── maps/
└── fonts/
```

Mantenha os assets pertencentes à engine distinguíveis dos assets pertencentes ao jogo. Utilize Resource Strings e o Asset Manifest quando forem compatíveis com a implementação atual. Um alias no manifesto é apenas uma referência conveniente: o jogo ainda precisa fornecer definições e caminhos válidos, e o handler correspondente precisa oferecer suporte ao tipo de recurso.

Em projetos grandes, evite espalhar caminhos de arquivos escritos diretamente pelo código de gameplay. Centralize as referências em um manifesto ou em um pequeno módulo de assets do próprio jogo e mantenha a estrutura de pastas previsível.

## Escolha uma organização para o código-fonte

Existem duas abordagens razoáveis. Escolha uma delas em vez de misturá-las sem uma razão clara.

### Opção A: pacote com nome próprio

Utilize uma pasta com o nome do jogo (por exemplo, `meu_jogo/`) quando o projeto possuir muitos módulos ou quando você quiser separar claramente o código do jogo do pacote da engine. Coloque dentro dela os estados, entidades, sistemas e carregadores de dados do jogo. Mantenha `main.py` na raiz como ponto de entrada, responsável por inicializar e executar o jogo.

### Opção B: reutilizar o pacote `game/` e o `main.py` existentes

Se você estiver trabalhando diretamente neste repositório e preferir a estrutura atual, continue utilizando `game/` para os módulos Python do jogo/runtime e `main.py` como ponto de entrada. Conforme o projeto crescer, expanda `game/` em subpacotes. Essa opção é mais simples e evita introduzir um segundo pacote principal para o jogo.

Não crie simultaneamente `meu_jogo/` e outra hierarquia `game/` sem separar claramente suas responsabilidades. Decida qual pasta será a dona da lógica do jogo e documente essa decisão.

## Organização sugerida dos módulos

Um jogo maior pode dividir o código por responsabilidade:

- `states/`: lógica de tela inicial, gameplay, pausa e fim de jogo.
- `entities/`: personagens, atores e objetos específicos do jogo.
- `systems/`: regras como combate, inventário, missões e progressão.
- `data/`: carregadores e estruturas de dados para fases, itens, diálogos e balanceamento.
- `ui/`: menus e HUD.

Essas pastas são sugestões de organização, não subsistemas internos da PyKaizersEngine. A engine atual não oferece gerenciador universal de cenas, sistema de entidades-componentes, motor de física, sistema de colisão ou editor de fases. Implemente ou integre apenas o que o jogo realmente precisar.

## Ponto de entrada

Mantenha um único ponto de inicialização evidente. Na estrutura deste repositório, normalmente será o `main.py` da raiz. Ele deve coordenar a inicialização e transferir o controle para o código específico do jogo, em vez de concentrar nele todos os sistemas de gameplay.

Exemplo ilustrativo:

```python
# main.py
from game.application import GameApplication

if __name__ == "__main__":
    GameApplication().run()
```

`GameApplication` é uma classe de exemplo que você deve criar; ela não é uma API garantida da engine. Adapte o import à organização de pacotes escolhida.

## Fluxo de trabalho recomendado

1. Comece a partir de uma demonstração funcional ou da estrutura existente do repositório.
2. Decida se o código-fonte ficará em um pacote com nome próprio ou em `game/`.
3. Mantenha as configurações consumidas pela engine em `assets/configs/` e verifique os caminhos a partir da raiz do projeto.
4. Crie uma pasta dedicada aos assets do jogo dentro de `assets/`.
5. Divida o gameplay em módulos somente quando as responsabilidades justificarem isso.
6. Centralize o carregamento de JSON/dados específicos do jogo e as referências de assets.
7. Mantenha `main.py` pequeno e deixe explícita a ordem de inicialização.
8. Teste a execução a partir de uma inicialização limpa, não apenas por uma sessão da IDE com diretório de trabalho diferente.
9. Documente quais arquivos de configuração são lidos pela engine e quais são lidos pelo próprio código do jogo.

## Antes de expandir a arquitetura

Uma estrutura de pastas maior não torna um jogo automaticamente mais fácil de manter. Adicione módulos quando eles representarem limites reais de responsabilidade, mantenha as dependências compreensíveis e evite construir frameworks genéricos antes de o jogo precisar deles. O objetivo é facilitar a navegação e a manutenção do projeto — não criar pastas sem necessidade.

Para um protótipo ou jogo pequeno, consulte [Criando um jogo](creating_a_game.md). Para entender o comportamento real das configurações da engine, consulte [Sistema de configurações](../systems/configuration.md).
