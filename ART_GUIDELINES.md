# Guia de arte

Itens marcados com **(proposta)** ainda aguardam aprovação. O restante segue as decisões 002, 003, 012 a 015 e 026 de `DECISIONS.md`.

## Referências
| Referência | O que usamos |
|---|---|
| 1. Personagens | Silhueta, proporção, contraste, mãos e punhos legíveis, sombra colorida |
| 2. Mundo de dia | Verdes, chão calmo, sombra em massa única, construções detalhadas |
| 3. Mundo sombrio | Azul frio, pouco brilho, luz quente como destaque |

São referências de linguagem visual. Não copiar personagens, cenários nem elementos. Não enviar essas imagens a serviços externos sem autorização.

## Unidade visual
A referência de estilo do jogo inteiro é o lado de fora da casa (`Arte/pixellab/png/casa.png` e `cena_dia.png`).
- **Interiores e construções novas:** partir dos recortes da casa (tábuas, vigas, pedras, janelas, porta, hera), sem redimensionar. Modelo em `Arte/pixellab/interior.py`.
- **Personagens novos:** gerar no PixelLab ou partir de quadros já aprovados. Não desenhar do zero por código.
- **Animação:** a cabeça não muda de desenho entre os passos (`estavel.py`). Gestos têm 16 quadros, com partida e chegada suaves.
- **Evitar:** superfícies lisas, linhas retas perfeitas, degradê suave e objetos sem desgaste.
- **Conferir** ao lado da casa e do herói antes de mostrar.

### Para não parecer feito por máquina
- Nada perfeitamente simétrico, reto ou igual ao vizinho: madeira torta, peças de tamanhos diferentes, uma lasca, um remendo.
- Cabelo, tecido e tudo que balança: desenhado em mechas ou recortes irregulares, nunca em círculos ou blocos.
- O objeto mostra uso: grama pisada, corda gasta, ferramenta largada.
- Ele se apoia em algo. Um balanço pende de um galho, e um varal cede com o peso.

## Escala
| Item | Valor |
|---|---|
| Resolução base | 640×360 **(proposta)** |
| Tile e Pixels Per Unit | 32 px, PPU 32 **(proposta)** |
| Adulto | 48 px de altura. Os sprites do PixelLab medem 49 a 50 px com o contorno |
| Proporção do adulto | cerca de 3 cabeças |
| Criança | 40 px com o contorno |
| Quadro de personagem na folha | 80×80 px, pés na linha 65, centro na coluna 40 **(proposta)** |
| Casa pequena | cerca de 220×210 px, porta com altura maior que a de um adulto |

Nunca redimensionar pixel art. Para mudar o tamanho, gerar de novo.

## Personagens
- Vista de cima em 3/4, com 8 direções.
- Animar sul, sudeste, leste, nordeste e norte. As direções do lado oeste são espelhadas.
- Andar e correr com 8 quadros. A velocidade do quadro acompanha a distância percorrida, para o pé não deslizar.
- Contorno de 1 px, escuro.
- Alturas com contorno: adulto 48 px, adolescente 42 px **(proposta)**, criança 40 px, como a Lina.
- Olhos pequenos, de 2 px de largura: cílio, pupila, íris com cor própria e branco suave. Parado, o personagem pisca.
- Uma paleta única por personagem, com até 56 cores.
- **Morgana:** cabelos roxos e olhos azuis, sempre.
- **Roxo vivo** reservado para Morgana e para a magia **(proposta)**.

## Cores principais
| Uso | Cores, da mais clara à mais escura |
|---|---|
| Grama | `#a2c880` `#8cbb73` `#7fb06c` `#69a062` `#4f8a5a` |
| Terra | `#e2cb9c` `#d3b684` `#c2a273` `#a5855c` `#7d6146` |
| Noite e cavernas | `#36535c` `#274150` `#1c2c46` `#2d2140` `#140c2e` |
| Luz quente | `#ffb85c` `#ff9a48` `#d98a35` |

## Luz e sombra
- Luz desenhada vinda do alto, à esquerda.
- Sombra no chão em massa única, deslocada para a direita, no tom mais escuro da própria superfície.
- Dia, entardecer e noite são feitos por iluminação, sem redesenhar os sprites.
- À noite, luz quente só em janelas, lampiões e fogo.

## Cenário
- **Chão:** tileset de 32 px com transição por cantos. Alternar o tile liso e o com tufos, para não formar grade.
- **Árvores:** copa em massas grandes de folhas, tronco com casca e raízes aparentes.
- **Construções:** fachada visível, telhado grande, materiais irregulares. A deterioração aparece em musgo, buracos e remendos, que somem com as reformas.

## Interface
- Caixas em azul escuro (`#182136`) com borda `#c3a273`. Ícones de 16×16 px, na mesma escala do mundo.
- Loja, mochila e caderno são objetos do mundo: banca de madeira com toldo, couro costurado e papel. Texto claro sobre madeira e couro, escuro sobre papel.
- Textos em Pixelify Sans. Números em Jersey 10, porque na primeira o 2 parece 8.

## Monstros
- Referências do diretor: `jogo referencias/monstros` e `jogo referencias/Boss`, fora do repositório. Orientam clima e tipo de criatura, sem copiar o desenho.
- Sombrios desde o início, com corpo torto, olhos acesos e poucas cores. Adulto até o dobro da altura do protagonista.
- Feitos, aguardando aprovação: slime e fungo (`combate.py`), troll, enraizado, fantasma e lobisomem (`criaturas.py`).
- Todo golpe tem um aviso visível antes, como encolher ou inchar.
- Ao apanhar, o corpo clareia, recua e volta, em quatro quadros.

## Grutas
- Ruína de calcário dourado sobre sombra azul-escura. A luz entra em feixes e bate no chão, e o resto quase some.
- Estátuas encapuzadas sem rosto, colunas rachadas, lajes quebradas, capim seco e velas.

## Golpes e magia
- Feitos na oficina de efeitos do PixelLab, que é gratuita. Originais em `Arte/pixellab/original/efeitos/`, recorte em `efeitos.py`.
- Espada: brasa, do vinho ao branco, com borda magenta. Magia: roxo vivo, com toques de rosa e laranja. Cada elemento tem o próprio desenho: fogo em `brasas.py`, água em `elementos.py` e `fluidos.py`, carregamento em `carga.py`.
- Toda magia passa por `grao.assentar`: o mesmo pixel dos personagens, poucos tons chapados e contorno escuro de um pixel. Fagulhas ficam sem contorno.
- Conferir efeito novo com o protagonista ao lado, na mesma escala. Efeito em volta do corpo tem duas camadas, atrás e na frente, e deixa o rosto livre.
- O corpo acompanha o golpe: recolhe, gira o tronco, avança com as pernas abertas e volta. Cada arma tem os próprios movimentos, em `golpes.py`.
- Todo golpe forte tem clarão, fagulhas que ficam no ar e um tremor curto da câmera.

## Produção com o PixelLab
1. Personagem novo: `create_character_pro_flash`, 52×52, `low top-down`, com o herói (sul) como imagem de estilo e **sem** copiar a paleta dele. Custa 6 gerações.
2. Caminhada: `animate_character` com `template_action="walking"`, uma direção por vez. Custa 5 gerações.
3. Construções e árvores: desenhar a base por código e refinar com `edit_image_pixen`. Custa 1 geração e mantém o desenho.
4. Objetos pequenos: `create_map_object`, um por vez. Em grupo, a qualidade cai.
5. Guardar o original em `Arte/pixellab/original/` e ajustar cores e montagem em `Arte/pixellab/montar.py`.
6. Conferir na cena, de dia e à noite, antes de aprovar.

## Exemplos
- Aprovados: herói, Morgana, casa, árvores, objetos e chão em `Arte/pixellab/png/`.
- Aprovados, feitos por código em `Arte/pixellab/pecas.py`: portão, placa, pedras antigas, arbustos e pedras.
- Aprovados: canteiros, plantas e ícones, em `Arte/pixellab/horta.py`.
- Aprovados: animações de plantar e regar, em `Arte/pixellab/acoes.py`, e a escolha da casa à noite para a tela inicial.
- Aprovados: Lina (`lina.py`) e interior da casa (`interior.py`).
- Aprovados: olhos e barbas (`rosto.py`), vegetação (`vegetacao.py`), água e ponte (`agua.py`) e onze moradores novos. Visual anterior na etiqueta `arte-v1`.
- Aguardando aprovação: objetos à mão livre (`objetos_vila.py`), figurinos (`figurino.py`, `moradores.py`), gestos e balões (`gestos.py`), tranças da Lina e ícones da loja.
- Aguardando aprovação: crianças e parentes novos (`moradores.py`), interiores do vilarejo (`salas.py`) e janelas da loja, mochila e caderno (`interface.py`).
- Em uso, sem ressalvas até agora: protagonista mulher (`heroina.py`).
- Aprovados: construções e objetos do vilarejo (`vila.py` e `vila_casas.py`) e os sete primeiros moradores (`moradores.py`). A Lina mede 40 px com o contorno.
