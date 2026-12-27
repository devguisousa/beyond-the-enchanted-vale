# Beyond the Enchanted Vale

> Nome provisório.

RPG 2D top-down em pixel art, feito em Unity e C#. Uma família se muda para a casa herdada em um vale isolado. O que começa como uma vida tranquila, com horta, pesca e vizinhos, aos poucos revela um segredo que o vilarejo esconde há décadas.

![Cena de teste](Arte/pixellab/png/cena_dia.png)

## Situação

Em pré-produção. O estilo visual está definido, e a primeira cena roda na Unity: o herói anda, corre, conversa com a Morgana cuida da horta e percorre o caminho da casa até a entrada do vilarejo. O dia passa, anoitece, e dormir leva à manhã seguinte.

## Abrir o projeto

1. Instale a **Unity 6.3 LTS** (6000.3.31f1).
2. Abra a pasta `Jogo/`.
3. Abra a cena `Assets/_Project/Scenes/MainMenu` e aperte Play. A `ValleyRoad` também roda sozinha.

| Tecla | Ação |
|---|---|
| WASD ou setas | Andar |
| Shift | Correr |
| E | Agir: conversar, ler, plantar, regar, colher, entrar, dormir |
| 1 a 8, roda do mouse ou clique na barra | Escolher o item na mão |
| Clique esquerdo ou J | Atacar com a arma da mão. Com cajado ou grimório, toque lança um dardo e segurar carrega a orbe |
| Q | Círculo de runas, com cajado ou grimório na mão |
| R | Especial da arma, com a barra cheia |
| Clique direito ou K | Defender, com o escudo na mochila |
| Espaço | Esquivar |
| F | Comer o item da mão |
| G | Dar o item da mão de presente |
| Tab ou I | Mochila e página de pessoas |
| Esc | Pausa e configurações |
| N | Adiantar uma hora (provisório, para testes) |

O jogo salva ao dormir, em `~/.config/unity3d/EnchantedVale/Beyond the Enchanted Vale/saves` no Linux.

O menu **Enchanted Vale** reconstrói o mapa e gera o jogo para Linux. Reconstruir desfaz mudanças feitas à mão na cena; os textos em `ScriptableObjects/Dialogue` são preservados.

## Documentação

| Arquivo | Conteúdo |
|---|---|
| [GDD.md](GDD.md) | Design do jogo: decisões aprovadas, propostas e questões em aberto. **Contém spoilers.** |
| [ROTEIRO.md](ROTEIRO.md) | Roteiro geral da história, base para o trabalho futuro |
| [DECISIONS.md](DECISIONS.md) | Histórico das decisões aprovadas |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Organização do código e da cena |
| [CHANGELOG.md](CHANGELOG.md) | O que mudou em cada etapa |
| [ART_GUIDELINES.md](ART_GUIDELINES.md) | Escala, cores, luz, animação e produção de arte |

## Pastas

| Pasta | Conteúdo |
|---|---|
| `Jogo/` | Projeto da Unity |
| `Arte/pixellab/original/` | Imagens como saíram do PixelLab |
| `Arte/pixellab/png/` | Versão ajustada, usada na cena de teste |
| `Arte/teste-visual/` | Primeira versão, desenhada só por código |

## Recriar a arte montada

Precisa de Python 3 e Pillow.

```bash
cd Arte/pixellab
python3 montar.py           # ajusta e monta a arte
python3 mapa.py previa.png   # desenha uma prévia do mapa
python3 exportar_unity.py   # leva arte e mapa para o projeto da Unity
```

## Direitos

Projeto privado. Todos os direitos reservados.
