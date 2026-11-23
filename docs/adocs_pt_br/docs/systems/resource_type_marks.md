# Referência de Resource Type Marks

Uma **Resource Type Mark** (marca de tipo de recurso) é o rótulo curto colocado antes do separador de tipo em uma Resource String. Ela informa à engine — e, principalmente, ao subsistema que recebe a string — a que tipo de elemento aquele identificador pretende se referir.

Com os separadores padrão, o formato geral começa assim:

```text
<type-mark>@<namespace>::<resource-name>
```

Por exemplo:

```text
texture@pyk::characters.hero
sound@game::effects.jump
signal@pyk::player.died
object@game::player
```

As marcas configuradas ficam em `resource_type_marks`, no arquivo `assets/configs/default/engine.json`. Elas são rótulos configuráveis, não classes Python nem interruptores automáticos de funcionalidades. Uma marca pode ser interpretada mesmo quando nenhum subsistema sabe carregar ou utilizar aquele recurso.

## Lista padrão completa

A tabela documenta todas as entradas do objeto `resource_type_marks` padrão. A coluna “Uso implementado” descreve o que este repositório realmente faz com a marca, e não um possível uso futuro.

| Chave de configuração / marca padrão | Significado pretendido | Situação atual da implementação |
|---|---|---|
| `signal: "signal"` | Nomeia um evento publicado pelo Signal Bus. | **Implementado.** O Signal Bus reconhece essa marca ao cancelar inscrição por Resource String; sinais também são utilizados em várias partes da engine. |
| `signallistener: "signallistener"` | Nomeia uma inscrição/listener específico associado a um sinal. | **Implementado.** O Signal Bus gera identificadores de listener com essa marca e pode remover um listener pelo identificador. |
| `texture: "texture"` | Nomeia um recurso de imagem/textura. | **Implementado.** `TextureHandler` localiza, carrega, transforma e armazena texturas em cache, incluindo frames de spritesheets e variantes. |
| `object: "object"` | Nomeia um objeto de runtime ou objeto do jogo/engine registrado. | **Implementado.** O `ResourceStringManager` espelha esse tipo no `ObjectRegistry`. |
| `gameobject: "gameobject"` | Nomeia um objeto no nível do jogo. | **Somente integração com o registro.** É espelhado no `ObjectRegistry`; a engine não fornece uma classe `GameObject` separada nem um sistema completo de cenas/entidades por meio dessa marca. |
| `command: "command"` | Identifica um comando do console de desenvolvimento. | **Uso parcial/de metadados.** Comandos do console podem carregar um identificador `resource`, mas essa marca não registra nem executa comandos por si só. Os callbacks Python ainda precisam ser registrados no console. |
| `config: "config"` | Pretende identificar um recurso de configuração. | **Reservado/interpretável.** O sistema de configuração carrega seus arquivos JSON por caminhos configurados; essa marca não carrega uma configuração automaticamente. |
| `sound: "sound"` | Nomeia um efeito sonoro curto. | **Implementado pelo handler de áudio.** `SoundHandler` resolve Resource Strings de som e reproduz/armazena efeitos sonoros em cache. |
| `music: "music"` | Nomeia uma música de fundo. | **Implementado pelo handler de áudio.** A reprodução de música é gerenciada pelo canal de música do Pygame. |
| `scene: "scene"` | Pretende identificar uma cena ou fase do jogo. | **Reservado/interpretável.** Não existe gerenciador de cenas nem fluxo de carregamento de cenas associado a essa marca. |
| `handler: "handler"` | Nomeia um objeto handler/serviço de runtime. | **Somente integração com o registro.** É espelhado no `ObjectRegistry`; a marca não cria nem inicializa um handler. |
| `system: "system"` | Nomeia um objeto de sistema/serviço de runtime. | **Somente integração com o registro.** É espelhado no `ObjectRegistry`; não implica ECS nem agendador formal de sistemas. |
| `input: "input"` | Pretende identificar um recurso de entrada ou definição relacionada à entrada. | **Reservado/interpretável.** O Input Manager processa eventos do Pygame e controles configurados, mas não resolve recursos por meio dessa marca. |
| `variable: "variable"` | Pretende identificar um recurso de variável/valor. | **Reservado/interpretável.** Não existe armazenamento ou resolvedor geral de recursos de variáveis implementado para essa marca. |
| `function: "function"` | Pretende identificar um recurso chamável/função. | **Reservado/interpretável.** Não resolve nem executa funções Python automaticamente. |
| `material: "material"` | Pretende identificar um material ou descrição de superfície visual. | **Reservado/interpretável.** Não existe sistema de materiais na implementação 2D atual. |
| `script: "script"` | Pretende identificar um recurso de script. | **Reservado/interpretável.** A marca não carrega nem executa scripts. O código Python deve ser importado e chamado pelos mecanismos normais do Python. |
| `subclass: true` | Sinalizador de configuração mantido no objeto de configuração de type marks. | **Não é uma Resource Type Mark.** Seu valor é booleano, não um rótulo de string. Não escreva `subclass@...` esperando que identifique um tipo de recurso. |

## Como a engine utiliza uma marca

O parser de Resource Strings separa tipo, namespace, contexto, caminho e parâmetros opcionais. Ele não verifica se o tipo está listado em `resource_type_marks` e não instancia um recurso com base no tipo. Na prática, o subsistema que recebe a string interpretada decide o significado daquele tipo.

Atualmente existem três grupos importantes:

1. **Tipos de recursos específicos de subsistemas** — `texture`, `sound`, `music`, `signal` e `signallistener` possuem comportamentos concretos em seus respectivos handlers/gerenciadores.
2. **Tipos integrados ao Object Registry** — `object`, `gameobject`, `system` e `handler` são espelhados no `ObjectRegistry` pelo `ResourceStringManager`.
3. **Tipos reservados ou orientados a metadados** — `command`, `config`, `scene`, `input`, `variable`, `function`, `material` e `script` estão presentes na configuração padrão, mas não possuem implementação própria e completa de carregamento de recursos.

Esses grupos podem se sobrepor em uma extensão específica de projeto, mas adicionar uma marca ao arquivo JSON, por si só, não implementa essa extensão.

## O fallback especial `audio`

`Engine.set_essential_values()` adiciona `resource_type_marks.audio = "audio"` quando a configuração carregada não define uma entrada `audio`. Esse é um valor de compatibilidade/padrão, não uma entrada na lista padrão de `engine.json` mostrada acima. A documentação e o handler de áudio atuais utilizam as marcas mais específicas `sound` e `music` para Resource Strings. Prefira essas marcas específicas nos recursos do jogo.

## Marcas semelhantes a objetos e Object Registry

O `ResourceStringManager` possui um conjunto interno fixo:

```python
OBJECT_TYPES = {"object", "gameobject", "system", "handler"}
```

Quando uma Resource String utiliza um desses tipos, `register()` também registra seu identificador/valor no `ObjectRegistry`. `resolve()` pode recorrer a esse registro, e `unregister()` também remove a entrada correspondente. Isso é apenas uma integração de armazenamento/consulta; não adiciona gerenciamento de ciclo de vida, comportamento de componentes, associação a cenas ou herança.

## Adicionando uma type mark personalizada

Um projeto pode adicionar uma entrada de string personalizada a `resource_type_marks` na configuração da engine:

```json
{
  "resource_type_marks": {
    "texture": "texture",
    "sound": "sound",
    "music": "music",
    "dialogue": "dialogue"
  }
}
```

Então poderá escrever identificadores como:

```text
dialogue@game::chapter_one.introduction
```

Isso torna o rótulo disponível como dado de configuração e permite que a string seja interpretada estruturalmente. **Isso não cria um carregador de diálogos.** Para tornar o tipo útil, implemente um subsistema que defina como os identificadores desse tipo serão validados, localizados, carregados, armazenados em cache e utilizados. Se o subsistema precisar do comportamento do Object Registry, atualize deliberadamente a política de tipos de objeto do gerenciador, em vez de presumir que um tipo personalizado será espelhado automaticamente.

## Recomendações práticas

- Utilize `texture` para imagens e spritesheets.
- Utilize `sound` para efeitos sonoros e `music` para faixas de fundo.
- Utilize `signal` para identificar um evento e `signallistener` para identificar uma inscrição específica.
- Utilize `object`, `gameobject`, `system` ou `handler` somente quando quiser que o identificador/valor seja espelhado no Object Registry.
- Trate os demais rótulos configurados como convenções reservadas até que um subsistema ofereça suporte explícito a eles.
- Mantenha os valores das marcas configuradas consistentes com o código. Vários sistemas comparam o tipo interpretado com o valor configurado; portanto, alterar uma marca pode quebrar identificadores existentes, a menos que todos os recursos e trechos de código afetados sejam atualizados em conjunto.

## Documentação relacionada

- [Resource Strings](resource_strings.md) — sintaxe, interpretação, aliases, registro e resolução.
- [Sistema de texturas](textures.md) — recursos `texture`.
- [Sistema de áudio](audio.md) — recursos `sound` e `music`.
- [Signal Bus](signal_bus.md) — recursos `signal` e `signallistener`.
- [Object Registry](object_registry.md) — integração dos tipos semelhantes a objetos.
