# Signal Bus

O Signal Bus oferece um mecanismo de publicação/assinatura para comunicação desacoplada. Um sistema pode inscrever um callback em um identificador de sinal, e outra parte do jogo pode emitir esse sinal sem conhecer diretamente quem está inscrito.

A implementação fica em `engine/signalbus/`. O barramento padrão utilizado pelo runtime é compartilhado no nível do módulo e recebe o `ResourceStringManager` do jogo ativo.

## Inscrever e emitir

```python
from engine.signalbus import signalbus

def on_player_died(context):
    print("Player died", context)

signalbus.subscribe(
    "signal@pyk::player.died",
    on_player_died,
    order=100,
)

signalbus.emit("signal@pyk::player.died", {"cause": "fall"})
```

Cada callback recebe um único objeto de contexto com acesso por atributos (um payload semelhante a dicionário convertido pela engine). Por exemplo, um payload como `{"cause": "fall"}` pode ser lido como `context.cause`. O callback não recebe o nome bruto do sinal nem um argumento `Game` separado.

## Opções de inscrição

`subscribe(signal, function, origin=None, order=9999, once=False, enabled=True)` registra um listener.

- `signal`: identificador do sinal; Resource Strings são aceitas quando um gerenciador de recursos está associado.
- `function`: callback a ser chamado.
- `origin`: metadado opcional de origem/proprietário utilizado pelo sistema de inscrições.
- `order`: valor de ordenação da distribuição; valores menores são processados primeiro na coleção ordenada de inscrições.
- `once`: quando verdadeiro, a inscrição é removida depois de ser chamada.
- `enabled`: define se a inscrição começa habilitada.

A API de inscrições também oferece suporte à remoção de uma inscrição, de todas as inscrições de um sinal, de inscrições por string ou de inscrições associadas a um listener. Consulte os métodos públicos em `engine/signalbus/subscription.py` para conhecer exatamente os comportamentos e sobrecargas.

## Distribuição enfileirada e imediata

- `emit(signal, context)` coloca um evento na fila; não chama os callbacks imediatamente.
- `process(max_events=None)` processa os eventos enfileirados; opcionalmente limita a quantidade tratada em uma chamada. O loop do jogo em `main.py` não chama automaticamente `signalbus.process()`, portanto um jogo que utilize sinais enfileirados deve chamá-lo em um ponto apropriado de seu próprio fluxo de atualização.
- `immediate_emit(signal, context)` distribui o sinal imediatamente, sem aguardar a fila.

Utilize a distribuição enfileirada quando quiser evitar chamar listeners arbitrários no meio de uma operação sensível. Utilize a distribuição imediata somente quando a execução síncrona dos callbacks for intencional.

## Auxiliares de listener

O pacote expõe auxiliares de listener/emissor e um decorator para facilitar a organização do código de inscrições. São APIs de conveniência em torno do mesmo barramento; não criam um sistema de eventos separado.

## Recomendações práticas

- Utilize identificadores de sinal estáveis e com namespace, como `signal@game::player.died`.
- Mantenha os payloads pequenos e documente sua estrutura.
- Evite depender da ordem de execução dos listeners, a menos que defina explicitamente `order`.
- Cancele inscrições temporárias quando o proprietário delas for removido.
- Tenha cuidado com sinais recursivos e distribuição imediata.

O Signal Bus não é um transporte de rede ou de multiplayer. Ele distribui callbacks apenas dentro do processo Python em execução.
