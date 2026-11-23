# Manifesto de recursos (Asset Manifest)

`Manifest` é uma camada de conveniência para acessar recursos nomeados a partir do manifesto JSON de um jogo. Ele conecta nomes amigáveis utilizados pelo jogo aos handlers de textura e som.

A classe está implementada em `engine/handlers/manifest/`.

## Estrutura do manifesto

O caminho do manifesto aponta para um arquivo JSON com seções opcionais `textures`, `sounds` e `music`:

```json
{
  "textures": {
    "hero": {
      "texture": "texture@pyk::characters.dave_sheet",
      "color": "blue"
    }
  },
  "sounds": {
    "pickup": {
      "sound": "sound@pyk::sfx.collect",
      "volume": 0.7,
      "channel": "sfx"
    }
  },
  "music": {
    "theme": {
      "music": "music@pyk::music.theme",
      "volume": 0.4
    }
  }
}
```

O manifesto não contém os bytes de imagem/áudio. Ele armazena referências e opções que serão utilizadas pelos handlers.

## Utilizando o manifesto

O framework de demonstrações disponibiliza um manifesto por meio de `self.assets`:

```python
hero_image = self.assets.texture("hero", frame=2)
sheet = self.assets.sheet("hero")
animator = self.assets.animator("hero", "walk_side")

self.assets.play("pickup")
self.assets.play_music("theme")
self.assets.stop_music(fade_ms=250)
```

O auxiliar de textura aceita substituições por argumentos nomeados, permitindo que o jogo escolha um frame, uma paleta ou outro parâmetro de textura suportado sem duplicar a entrada do manifesto.

## Comportamento do volume

Entradas de som e música podem definir um volume-base (`volume`) e um canal (`channel`). O cálculo de volume do manifesto combina o volume do recurso com os níveis principal e do canal configurados. Consulte a implementação do manifesto e o JSON de configurações ativo para verificar as chaves exatas suportadas.

## Tratamento de erros

Se um recurso nomeado não existir ou sua entrada estiver malformada, o manifesto informa a falha por meio do auxiliar de logs da engine e retorna/não faz nada conforme o contrato do auxiliar específico. Verifique o nome da entrada, sua Resource String `texture`/`sound`/`music` e o arquivo de recurso correspondente.
