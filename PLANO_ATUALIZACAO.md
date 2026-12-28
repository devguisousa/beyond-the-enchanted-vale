# Plano da atualização visual, das interfaces e do combate

Base: decisões 071 a 081. O que está marcado como proposta só entra depois de aprovado.

## 1. O que a análise encontrou
Unity 6.3 LTS, URP 2D, luz 2D em meia resolução, sem HDR e sem pós-processamento. O jogo desenha em 640 x 360 e amplia em passos inteiros.

| Pedido | Situação hoje | O que falta |
|---|---|---|
| Tela inicial | Menu funcional sobre uma imagem parada | Cena viva, logo, transições, Carregar jogo e Créditos |
| Salvamento | Um jogo só, com gravação segura e cópia reserva | Vários espaços, automático, manual, prévia, exclusão com confirmação |
| Configurações | Música, efeitos, tela cheia e uma animação | Categorias, controles deslizantes, vídeo, gráficos, interface, controles |
| Dia e noite | Pronto: relógio, luz do céu, lampiões, rotina e música por hora | Só a apresentação: neblina, chuva, cores por região |
| Luz | Fogo, lampiões, janelas, magia e gruta | Sombras, brilho controlado e luz por região |
| Inventário | Mochila com cartão de item, barra rápida e quatro níveis de qualidade | Categorias, comparação e aviso visual |
| Diálogo | Caixa com retrato recortado e letras aos poucos | Retratos próprios, expressões e escolhas |
| Diário | Só a página de pessoas | Missões, lugares e acontecimentos |
| Mapa e minimapa | Não existem | Tudo |
| Chefes e missões | Não existem no jogo, só no roteiro | Dependem dos capítulos |

## 2. Conflitos e limites
1. **Chefes:** a barra de vida, o nome e a entrada nascem com o primeiro chefe. Antes disso seria tela sem função, o que o pedido proíbe.
2. **Missões:** o diário começa com pessoas, lugares e acontecimentos, que já existem. As missões entram quando a história dos capítulos for aprovada.
3. **Mapa do mundo:** existem hoje a casa, o vilarejo e duas grutas. O resto aparece como rascunho e só ganha nome quando a região for aprovada.
4. **Brilho (bloom):** exige ligar o HDR, que pesa em computador modesto. Será opcional, e o nível Baixo fica sem ele.
5. **Escala da interface e dos textos:** só em passos que mantenham a letra nítida.
6. **Retratos:** o saldo de personagens do PixelLab acabou. Serão feitos a partir dos rostos já aprovados, com poucas expressões por pessoa.
7. **Letra dos títulos:** na fonte atual, o C parece O e o 5 parece S. A troca entra na etapa 2A.
8. **Jogo salvo atual:** vira o primeiro espaço, sem perda.

## 3. Ordem
Cada etapa termina com testes, página com o visual, versão para jogar e resumo.

| Etapa | Entra |
|---|---|
| 2A. Base das interfaces (feita) | Molduras, letras, botões e transições em um conjunto único. Configurações por categoria, com cinco volumes. Sons novos de armas e monstros e trilha mais sombria, já pedidos |
| 2B. Salvamento (feita) | Quatro espaços com retrato, automático ao mudar de região e ao amanhecer, manual na pausa, apagar e trocar com confirmação |
| 2C. Tela inicial (feita) | A casa à noite, com vida própria, nome do jogo desenhado, carregar, créditos e transições |
| Combate 1 | Roda com oito feitiços, armas 12 a 16 e os quatro monstros escolhidos |
| 3. Exploração | Mapa de papel, minimapa opcional e diário |
| Combate 2 | Armas 17 a 21 e mais três monstros |
| 4. Refinamento visual | Sombras, brilho, partículas, neblina, chuva e níveis gráficos com diferença medida |
| Combate 3 | Armas 22 a 25 e os últimos três monstros |
| 5. Interfaces de jogo | Categorias e comparação no inventário, retratos e escolhas nos diálogos |
| 6. Testes e desempenho | Medição por nível gráfico, salvamentos, preferências e regressões |

As cinco lendárias entram com os chefes, nos capítulos.

Fica para as etapas seguintes, por depender do que ainda não existe: sombras, brilho, névoa e pós-processamento (4), minimapa (3) e escala da interface (5).

## 4. Roda de feitiços (proposta)
Segurar V abre a roda e deixa o jogo quase parado. O mouse ou os números escolhem, e soltar fecha. O Q lança o feitiço escolhido. Cabem oito na roda, trocáveis na mochila.

| Feitiço | Tipo | Efeito | Como aprende |
|---|---|---|---|
| Runa partida | Ataque | Círculo que explode três vezes no ponto escolhido | Página |
| Muralha de chamas | Ataque | Fogo que fica no chão e queima quem passa | Página |
| Redemoinho | Ataque | Puxa as criaturas para o centro | Página |
| Espinhos de pedra | Ataque | Fileira de pedras que sobe do chão e interrompe investidas | Morgana |
| Casca de árvore | Defesa | Aguenta três pancadas antes de quebrar | Página |
| Passo de névoa | Defesa | Some e reaparece a quatro passos, sem levar golpe | Morgana |
| Seiva morna | Cura | Recupera 30% da vida em quatro segundos. Apanhar interrompe | Página |
| Roda de sálvia | Cura | Círculo que cura enquanto você fica dentro. Prende você no lugar | Morgana |
| Sono emprestado | Cura | Vida cheia agora. De noite, você acorda em outro lugar da casa | Morgana, sem data |

## 5. As 30 armas (proposta)
Números de 1 a 11 já estão no jogo.

| Nº | Arma | Família | Poder próprio |
|---|---|---|---|
| 1 | Espada velha | Corte | Queda em brasa |
| 2 | Espada de ferro | Corte | Hoje copia a velha. Ganha estocada que atravessa |
| 3 | Adagas gêmeas | Leve | Três avanços atrás da presa |
| 4 | Lança de caça | Longa | Investida que atravessa |
| 5 | Marreta de guerra | Pesada | Terremoto em ondas |
| 6 | Arco de teixo | Distância | Três leques de flechas |
| 7 | Besta de ferro | Distância | Virote em brasa |
| 8 | Facas de arremesso | Distância | Giro de facas |
| 9 | Cajado torto | Magia arcana | Eclipse |
| 10 | Grimório das brasas | Magia de fogo | Chuva de meteoros |
| 11 | Grimório das marés | Magia de água | Leviatã |
| 12 | Machado de lenha | Corte | Racha a defesa: o alvo sofre mais por alguns segundos |
| 13 | Foice de colheita | Corte | Puxa quem está longe e devolve um pouco de vida |
| 14 | Chicote de couro | Longa | Agarra e traz a criatura até você |
| 15 | Mangual do sineiro | Pesada | Gira cada vez mais rápido, e o sino atordoa |
| 16 | Lanterna dos afogados | Magia de água | Solta luzes que perseguem |
| 17 | Montante do moleiro | Pesada | Giro lento que rebate projéteis |
| 18 | Garras de lobisomem | Leve | Sangramento que acumula |
| 19 | Funda de pastor | Distância | A pedra ricocheteia entre alvos |
| 20 | Alabarda da guarda | Longa | Finca no chão e segura investidas |
| 21 | Cetro de geada | Magia de água | Congela. O golpe seguinte estilhaça |
| 22 | Florete de prata | Leve | Contra-ataque no instante do golpe inimigo |
| 23 | Machadinha de retorno | Distância | Vai, corta e volta à mão |
| 24 | Clava de osso | Pesada | Fica mais forte quanto menos vida você tem |
| 25 | Livro das mariposas | Magia arcana | Enxame que cega as criaturas |
| 26 | **Coroa Calada**, foice de Metrius | Lendária | Os golpes não fazem som. O terceiro cala a criatura, que perde o ataque especial |
| 27 | **Cortesia**, lâminas de Fellen | Lendária | Reverência que some e reaparece atrás do alvo |
| 28 | **Quebra-Juras**, machado de Dhormyn | Lendária | Fenda que corre pelo chão e fica aberta |
| 29 | **Meia-Noite**, lança de Fyxes | Lendária | Um vulto repete seu último golpe. À noite, são dois |
| 30 | **Última Chama**, lanterna de Aluzius | Lendária | A última criatura morta levanta e luta por você |

## 6. Monstros novos (proposta)
Todos ganham fúria abaixo de um terço da vida: mais rápidos, com aviso visual.

| Criatura | Lote | Como luta |
|---|---|---|
| Besta corcunda de crânio | 1 | Investe em linha reta e quebra pedras |
| Espectro de fogo azul | 1 | Deixa lento e solta chamas frias no chão |
| Morcego de asas vermelhas | 1 | Mergulha, rouba vida e só sai à noite |
| Fera de galhos azuis | 1 | Some na mata, e as garras saem do chão |
| Golem de musgo | 2 | Parece uma pedra. Cura-se parado, e o fogo impede |
| Boca-funda | 2 | Rosto na barriga: engole seu projétil e devolve |
| Novelo | 2 | Rola enrolada no próprio cabelo e se abre de repente |
| Mariposas do lampião | 3 | Enxame que apaga a luz ao redor |
| Afogado | 3 | Sai do rio à noite e puxa para a água |
| Espantalho vazio | 3 | Só se mexe quando você não olha para ele |
