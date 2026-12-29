---
name: level-design
description: Ferramenta do designer de mapas de Beyond the Enchanted Vale. Usar para avaliar, planejar, melhorar ou criar qualquer mapa, região, interior ou caverna, e para conferir se um mapa está pronto.
---

# Level design

Pedido do diretor em 29/12/2026. O problema é a sensação de vazio e de repetição. A resposta **não é pôr mais objetos**: é projetar melhor. Seguir também `evoluir-mundo`, `CLAUDE.md` e `ART_GUIDELINES.md`.

## Como os mapas funcionam aqui
- Regiões: `Arte/pixellab/regioes.py` (lugares, trilhas, objetos, textos, criaturas, baús) gera `regions_layout.json`. Vilarejo: `vila_mapa.py`. Vale: `mapa.py`. Interiores: `interior.py`, `salas.py` e um arquivo por lugar (`capela.py`, `serraria.py`, `casas_de_cura.py`).
- As cenas `.unity` são geradas pelo `ValleyRoadBuilder`. Nunca editar à mão.
- O chão é plano: altura só existe como desenho, colisão e escada (`InnerStairs`, `HidesHero`). Nada pode parecer alcançável e não ser.

## Método
1. **Auditar** com a vista aérea e medida: área andável, distância até a coisa mais próxima, objetos repetidos.
2. **Planejar** dizendo o quê, onde (coluna e linha), por quê e o que o jogador vai sentir. Recomendação genérica não serve.
3. **Prototipar uma região só** e comparar antes e depois.
4. **Validar** com o diretor: visual, densidade, exploração, navegação, interação, desempenho e colisão.
5. **Expandir** só depois de aprovado.

## Princípios
- **Ritmo:** alguma coisa a cada 20 ou 30 segundos de caminhada, alternando denso e respiro. Vazio tem de ser escolha.
- **Ponto focal:** cada tela importante puxa o olhar para um lugar. Marcos se veem de longe.
- **Caminhos:** principal, secundário e secreto. Atalho que se abre pelo outro lado. Guiar por luz, trilha, cor e forma, e não por seta.
- **Identidade:** cada região tem construção, vegetação, luz, objeto, criatura e atividade só dela. **Um conjunto marcante aparece em uma região só.**
- **Profundidade:** primeiro plano que cobre a borda, plano do meio com a ação, fundo que sugere distância. Sem simetria nem fileira.
- **O cenário conta:** uma história que se entende olhando, sem diálogo. Um detalhe estranho por dia, no máximo.
- **Interiores:** cada cômodo serve para explorar, contar, usar ou ambientar.
- Categorias para variar: decoração, interação, narrativa, ponto de interesse, atividade, segredo, evento, gente.

Referências só para estudar: Octopath Traveler II (luz e camadas), Sea of Stars (caminhos e segredos), Eastward (densidade e interiores), Stardew Valley (vida cotidiana), A Link to the Past (descoberta), Hyper Light Drifter (ruína e clima). Não copiar mapa, arte nem composição.

## O mapa só está pronto se todas forem sim
- [ ] Dá para saber em que região estou só de olhar?
- [ ] Tem ponto focal e pontos de interesse próprios?
- [ ] Tem caminho alternativo e pelo menos um segredo sem missão?
- [ ] Alguma história se entende sem texto?
- [ ] Tem o que fazer além de lutar?
- [ ] Os espaços vazios têm propósito?
- [ ] Dá para se orientar sem seta?
- [ ] É diferente dos outros mapas?
- [ ] Colisão, passagem, salvar e desempenho conferidos em teste?
