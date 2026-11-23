# Sistema de configurações

As configurações são carregadas pelo objeto `configs`, no nível do módulo, localizado em `engine/configs/`. Ele agrupa os domínios de configuração da engine e disponibiliza seus valores.

## Arquivos de configuração

O repositório contém arquivos JSON padrão em `assets/configs/default/`:

| Arquivo | Finalidade principal |
|---|---|
| `engine.json` | Identidade da engine, separadores/type marks de Resource Strings e configurações de extensões suportadas. |
| `game.json` | Configurações do jogo/janela e configuração opcional da abertura. |
| `settings.json` | Preferências de runtime, como limite de frames e exibição de FPS. |
| `paths.json` | Localização dos recursos e arquivos de configuração da engine/do jogo. |
| `resources.json` | Definições de aliases de Resource Strings. |
| `controls.json` | Ações padrão nomeadas para teclado e mouse. |
| `commands.json` | Metadados de comandos do console associados a callbacks Python. |

Arquivos em `assets/configs/` podem atuar como substituições no nível do projeto. O carregador combina os padrões com os dados de configuração selecionados. A resolução exata dos caminhos depende dos valores configurados e do diretório de trabalho atual.

## Lendo configurações

```python
from engine.configs import configs

window_title = configs.game.window_title
max_fps = configs.settings.max_fps
texture_directory = configs.paths.engine.textures
```

Os dicionários de configuração são expostos por meio de objetos que permitem acesso por atributos. Consulte o arquivo JSON real para confirmar as chaves disponíveis; não presuma que uma chave ausente tenha um valor significativo.

## API de ConfigManager

`ConfigManager` oferece operações para os grupos de configuração nomeados:

```python
from engine.configs import ConfigManager

manager = ConfigManager()
value = manager.get("settings", "max_fps", default_value=60)
manager.set("settings", "max_fps", 120)
manager.save("settings")
manager.reload("settings")
```

Os nomes de grupos aceitos e o comportamento de carregamento são definidos em `engine/configs/__init__.py`. `get_data(config)` retorna o objeto de dados de um grupo. `set(config, key, value)` atualiza uma chave, enquanto `save(config)` persiste os dados daquele grupo.

## Padrões e substituições

`ConfigsBase` gerencia carregamento, valores padrão, mesclagem e salvamento. A mesclagem permite que a configuração do projeto substitua valores padrão, mantendo os padrões que não foram especificados. `set_to_default()` restaura o objeto em memória aos valores padrão; utilize `save()` somente quando realmente quiser gravar alterações no disco.

## A importância dos caminhos

O runtime utiliza diretamente caminhos como `assets/configs/default/controls.json`. Iniciar o jogo a partir de outro diretório de trabalho pode fazer com que os arquivos não sejam encontrados. Para o uso normal, execute os comandos a partir da raiz do repositório.

## Edição segura

- Mantenha o JSON válido.
- Preserve objetos estruturais necessários, como `paths`, `resources` e os grupos de ações.
- Verifique o código que lê uma configuração antes de adicionar ou renomear uma chave.
- Não presuma que todos os campos de `game.json` sejam interpretados pelo núcleo da engine; alguns são lidos apenas pela camada da demonstração/do jogo.
