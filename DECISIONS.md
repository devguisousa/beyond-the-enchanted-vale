# Decisões aprovadas

Só entram aqui decisões aprovadas pelo diretor do projeto. Sugestões ficam em `GDD.md`, na seção de propostas.

| Nº | Data | Tema | Decisão | Consequências |
|----|------|------|---------|---------------|
| 001 | 2026-12-26 | Tecnologia | Unity + C# | Definida no briefing. Não usar outras engines. |
| 002 | 2026-12-26 | Direção artística | As três imagens de referência do briefing | Usar como linguagem visual, sem copiar elementos. |
| 003 | 2026-12-26 | Produção de arte | A base é gerada por código (cenários, paletas, variações) e o diretor refina | Rostos e animações expressivas são o ponto fraco. Reavaliar depois do teste visual. |
| 004 | 2026-12-26 | Libertação do demônio | Aconteceu há décadas. Ambrose, Maelis e Edith eram os adolescentes que exploraram a gruta | Substitui "libertado recentemente". Várias crianças já foram entregues. O pai cresceu sob a ameaça. |
| 005 | 2026-12-26 | Dalva | É idosa, mãe da Marina e avó de Lívia, Clara e Miguel | Substitui "mãe de Lívia e irmã de Marina". Um dos pais da Lívia é filho ou filha da Dalva. |
| 006 | 2026-12-26 | Pais da Lívia | Outra criança deles foi escolhida, eles se recusaram a entregá-la e morreram. A Lívia não sabe, e a Dalva esconde | Cria uma pista humana do mistério. |
| 007 | 2026-12-26 | Selamento definitivo | Exige 100% nas cinco habilidades principais. Os últimos pontos vêm de marcos únicos, não de repetição | Documentos e Morgana avisam que o ritual exige domínio completo. |
| 008 | 2026-12-26 | Irmã do protagonista | Em certo momento o próprio demônio a rapta, e salvá-la é missão do protagonista. Ela não é necessariamente a criança escolhida | Motivo e momento do rapto em aberto. |
| 009 | 2026-12-26 | Nomes dos NPCs | Mistura de nomes brasileiros, ingleses e inventados, com origem coerente por família | Lista completa em `GDD.md`. |
| 010 | 2026-12-26 | Neve | Só nas montanhas | No vale: sol, nublado, chuva e neblina. |
| 011 | 2026-12-26 | Escala dos personagens | ~~No jogo, adulto de 56 px (opção B)~~ | Substituída pela 012. |
| 012 | 2026-12-26 | Escala dos personagens | Adulto de 48 px | Escolhida depois de ver o teste. Menos trabalho por desenho que em 56 px. |
| 013 | 2026-12-26 | Estilo visual | O estilo do teste (casa, cenário, paleta e luz) está aprovado como base, com ajustes no personagem | O personagem redesenhado aguarda a conferência final. |
| 014 | 2026-12-26 | Produção de arte | O PixelLab gera personagens, construções e objetos principais. O código cuida de cores, montagem, variações e ajustes | Complementa a 003. Exige plano pago para seguir. Conferir os termos de uso comercial antes de assinar. |
| 015 | 2026-12-26 | Herói e cenário | As versões feitas no PixelLab estão aprovadas | Encerra a pendência da 013. Padrão registrado em `ART_GUIDELINES.md`. |
| 016 | 2026-12-27 | Unity | Unity 6.3 LTS (6000.3.31f1) com URP 2D | Migrar para a 6.7 LTS só em um marco planejado. A 6.3 tem suporte até dezembro de 2027. |
| 017 | 2026-12-27 | Pastas | Projeto da Unity em `Jogo/`, separado de `Arte/` e dos documentos | A arte original fica fora da Unity e entra por `exportar_unity.py`. |
| 018 | 2026-12-27 | Animação de personagens | Componente próprio (`CharacterView` + `CharacterSpriteSet`), sem Animator | O quadro acompanha a distância percorrida. Um arquivo de dados por personagem, em vez de 15 clipes. O Animator continua disponível para cenas especiais. |
| 019 | 2026-12-27 | Morgana | Aparência, comportamento e primeira conversa aprovados | Vestido escuro, xale verde-musgo, broche de lua, frascos e ervas. |
| 020 | 2026-12-27 | Mapa inicial | Casa a oeste, vilarejo ao norte, lago ao sul atrás de uma estrada fechada, com os textos das placas e da pedra antiga | A estrada do lago será aberta quando a região existir. |
| 021 | 2026-12-27 | Tempo e horta | Dia de 16 minutos que vira às 6h, noite acordado sem castigo, planta sem água não cresce nem morre, colheita de 2 unidades e 1 semente | Rever a semente devolvida quando houver loja. |
| 022 | 2026-12-27 | Salvamento e menu | O jogo salva ao dormir. Menu com Novo jogo, Continuar e nome do protagonista | Sair sem dormir perde o dia. |
| 023 | 2026-12-27 | Animações de trabalho | Plantar e regar têm animação, que pode ser desligada nas configurações | Feitas por código. Podem ser trocadas por versões do PixelLab. |
| 024 | 2026-12-27 | Irmã | Curiosa, falante, valente e teimosa | Mistura das opções A e C apresentadas. O nome Lina ainda é proposta. |
| 025 | 2026-12-27 | Protagonista | O jogador escolhe entre homem e mulher | Textos usam `{o\|a}`. Todo novo gesto do herói precisa das duas versões. |
| 026 | 2026-12-27 | Unidade visual | O jogo inteiro segue o estilo do lado de fora da casa, inclusive interiores e personagens | Interior e Lina refeitos com as texturas e os quadros aprovados. Regras em `ART_GUIDELINES.md`. |
| 027 | 2026-12-27 | Casa e irmã | Visual novo do interior da casa e da irmã aprovado | Nome Lina e falas continuam como proposta. |
| 028 | 2026-12-27 | Despertar de Borius | Mantida a 004: ele está solto há décadas, por Ambrose, Maelis e Edith | O capítulo 2 do roteiro vira a descoberta de que ele está solto. A tristeza antiga do vilarejo vem dessa época. |
| 029 | 2026-12-27 | Objetivo de Borius | Vingança, domínio e extermínio são o motivo. As almas das crianças são o meio de recuperar o poder e abrir os portões do inferno | Explica por que ele ainda não atacou o mundo. |
| 030 | 2026-12-27 | Captura | A vítima do capítulo 7 é sempre a irmã | As escolhas mudam como acontece, quem ajuda no resgate e em que estado ela volta. Completa a 008. |
| 031 | 2026-12-27 | Finais | As cinco habilidades decidem o destino de Borius. As escolhas e relações decidem o destino das pessoas e do vilarejo | Completa a 007. |
| 032 | 2026-12-27 | Morgana | O encontro na estrada continua no começo. A amizade, os segredos e a magia dela se abrem no capítulo 4 | Mantém a 019. |
| 033 | 2026-12-27 | Vilarejo | Aprovado, com 17 construções, sete moradores, textos e pistas | Nome do vilarejo continua em aberto. |
| 034 | 2026-12-27 | Moradores | Novos moradores podem ser adicionados para preencher o vilarejo, desde que sigam o enredo e o que já foi aprovado | Usar primeiro os da lista do GDD. Falas novas são mostradas na página da etapa. |
| 035 | 2026-12-27 | Visual detalhado | Aprovados olhos, barbas, vegetação, água, rio com ponte, rotina e os 18 moradores | A etiqueta `arte-v1` guarda o visual anterior. |
| 036 | 2026-12-27 | Sem cara de IA | Objetos com irregularidade e uso, sem simetria perfeita. Falas naturais, com jeito próprio de cada um, sem frase de efeito em toda linha | Vale para todo texto e desenho novo. Regras em `ART_GUIDELINES.md` e `GDD.md`. |
| 037 | 2026-12-27 | Figurino | Cada morador tem penteado e roupa próprios, dentro do mesmo estilo | Vale para personagens novos. Nada de formas geométricas em partes que se movem, como cabelo. |
| 038 | 2026-12-27 | Personalidade | Moradores têm gestos de trabalho, reações e balões de emoção, conforme o jeito de cada um | Tabela em `ValleyRoadBuilder.Expressions.cs`. |
| 039 | 2026-12-27 | Loja | A banca da Cecília compra e vende, com moedas | Preços, moedas iniciais e plantas novas ainda são proposta. |
| 040 | 2026-12-27 | Relações | Cada morador reage ao herói conforme o nível de relação | Quatro níveis: desconhecido, conhecido, amigo e próximo. Pontos e ritmo ainda são proposta. |
| 041 | 2026-12-27 | Loja | Escolher o produto, a quantidade e juntar na cesta antes de fechar negócio | A mochila usa o mesmo cartão de item. |
| 042 | 2026-12-27 | Crianças | Clara, Miguel, Wren e Tomás aparecem no vilarejo, do tamanho da irmã (40 px) | Substitui a regra de que elas não saíam de casa. A pista continua: só saem de dia, com um parente por perto, e não usam o balanço. Adolescentes têm 42 px, altura ainda proposta. |
| 043 | 2026-12-27 | Relações | Dez corações por pessoa. Outros jogos servem de inspiração, mas as regras precisam ser próprias | Substitui os quatro níveis da 040 na tela. As reações continuam em quatro faixas: 0 a 3, 4 a 7 e 8 a 10 corações, além de desconhecido. Valores são proposta. |
| 044 | 2026-12-27 | Movimento | O herói anda e corre mais rápido | Andar de 1,8 para 2,7 e correr de 3,8 para 5 tiles por segundo. |
| 045 | 2026-12-27 | Moradores | Mais moradores, sempre respeitando os parentescos | Entram Naevra, da lista, e cinco parentes que faltavam. Os nomes e papéis dos cinco são proposta. |
| 046 | 2026-12-27 | Árvores e casas | Ficam transparentes quando o herói passa atrás | O recorte em volta do herói foi testado e descartado. |
| 047 | 2026-12-27 | Ordem de produção | Construir o resto do jogo primeiro e aprimorar o design só no final | Etapas 14 a 16 encerradas. Durante a construção, corrigir só o que atrapalha jogar. Ordem proposta em `ROADMAP.md`. |
| 048 | 2026-12-27 | Combate | Começar o combate agora, seguindo as seções 14 a 16 do briefing: movimento livre, sem classes, escudo com três formas de bloqueio e esquiva que gasta energia | Entra antes das missões. Os valores são proposta. |
| 049 | 2026-12-27 | Monstros | As imagens em `jogo referencias` orientam o visual de monstros e chefes, e outros podem ser criados | Servem de clima e tipo de criatura, sem copiar o desenho. |
| 050 | 2026-12-27 | Tom dos monstros | Sombrios desde o início | Slime e fungo foram refeitos. As grutas também são sombrias desde o começo. |
| 051 | 2026-12-27 | Primeiras criaturas | Criatura de raízes, lobisomem, mulher fantasma e troll. As grandes chegam até o dobro da altura do protagonista | Nomes e números ainda são proposta. |
| 052 | 2026-12-27 | Visual dos chefes | Metrius: caveira com coroa de espinhos. Fellen: demônia de asas vermelhas. Dhormyn: minotauro com machado. Fyxes: guerreira de cabelo curto. Aluzius: figura da lanterna verde | Cada um terá desenho próprio, sem copiar a imagem. História e poderes continuam em aberto. |
| 053 | 2026-12-27 | Grutas e mapa | A gruta perto do vilarejo é tutorial e coleta de recursos. O jogo terá 8 cavernas, longe da cidade, em um mapa amplo e com muito conteúdo | Lugar, tema e desenho de cada uma serão definidos mais para a frente. |
| 054 | 2026-12-27 | Clima das grutas | Ruína antiga: estátuas encapuzadas, colunas, feixes de luz dourada e sombra azul-escura | Referência do diretor. Combina com a civilização extinta que selou Borius. |
| 055 | 2026-12-27 | Golpes e magia | Rastros incandescentes, clarões, brasas e explosões, como nas duas referências enviadas. Desenhos feitos pelo PixelLab sempre que der | Efeitos feitos na oficina do PixelLab, que é gratuita. Personagens por IA dependem de saldo. |
| 056 | 2026-12-27 | Magia no combate | Entra agora para teste, com um cajado | Na história, ela continua vindo com a Morgana no capítulo 4. |
| 057 | 2026-12-27 | Armas | Cada arma tem a própria animação de combate, e o corpo do protagonista acompanha o golpe, com pose e movimento | Pedido do diretor. Números e nomes das armas são proposta, para ajustar jogando. |
| 058 | 2026-12-27 | Fraquezas | Criaturas têm fraqueza e resistência a fogo, água, magia ou dano físico | Pedido do diretor. Quem é fraco a quê é proposta. |
| 059 | 2026-12-27 | Retorno das criaturas | Voltam ao sair e entrar de novo na gruta, e também com o tempo | Pedido do diretor. O tempo de 90 segundos é proposta. |
| 060 | 2026-12-27 | Ordem de construção | Nível e história antes do mapa. Mapa em duas passadas: inteiro e simples, depois o cenário de cada região. Chefe, missões, cenas e trilha entram junto com a região | Escolhida pelo diretor entre três opções. Detalhes em `ROADMAP.md`. |
| 061 | 2026-12-27 | Evolução | O protagonista começa fraco e com pouca vida e evolui aos poucos, assim como armas, feitiços, golpes e monstros | Pedido do diretor. Os números serão propostos na etapa 1. |
| 062 | 2026-12-27 | Atividades | Construção, mineração e plantação precisam ser agradáveis e úteis para a evolução do protagonista e para a história | Pedido do diretor. Sistemas se apoiam em princípios de jogos conhecidos, com regras próprias (ver 043). |
| 063 | 2026-12-27 | Trilha sonora | Principal, dia a dia, noite, caverna, combate e uma para cada chefe | Pedido do diretor. Como as músicas serão produzidas ainda está em aberto. |
| 064 | 2026-12-27 | Equipamentos | Só qualidade, em quatro níveis, e não raridade. Gastos até o fim, deixam de servir, mas não somem | Segue o texto do diretor sobre durabilidade e a proposta de não somar raridade e qualidade. Custos e nomes são proposta. |
| 065 | 2026-12-27 | Divisão do trabalho | Três papéis: um agente constrói, outro corrige design e bugs seguindo os padrões do projeto, e um terceiro avalia o que foi feito e aponta os erros | Pedido do diretor. Cada um trabalha em uma cópia separada, e nada entra no jogo sem passar pelos testes. |
| 066 | 2026-12-27 | Nível e talentos | Vida e energia crescem com o nível, e cada nível dá um ponto para escolher entre golpes, feitiços e resistência | Opção A, escolhida pelo diretor. Nível máximo 30, com 40 de vida no começo. Nomes e números são proposta. |
| 067 | 2026-12-27 | Som | Nada pago. Músicas e efeitos livres para uso comercial, de preferência CC0, ou gerados por código | Pedido do diretor. Origem e autor de cada arquivo ficam em `CREDITOS.md`. |
| 068 | 2026-12-27 | Duração | Cerca de 50 horas para a história principal e 100 para completar tudo, com conteúdo variado e sem repetição | Pedido do diretor. Vale para missões principais, secundárias e exploração. |
| 069 | 2026-12-27 | Som sombrio | O som acompanha o terror psicológico: aconchego de dia, inquietação à noite e nas grutas | Pedido do diretor. Sons baixos, distantes e raros, sem susto barato, como pede o roteiro. |
| 070 | 2026-12-27 | Cantiga | Uma cantiga de caixinha de música, desafinada, aparece cedo e sem explicação. Ela se liga a Borius e às crianças | Aprovada pelo diretor. Quando e como a história revela isso entra no esqueleto dos capítulos. |
| 071 | 2026-12-27 | Marcas no chão | Feitiços e pancadas que atingem o chão deixam uma marca (runa partida, queimado, poça ou rachadura) que esfria e some em cerca de três segundos. Quem recebe o golpe em cheio não deixa marca | Pedido do diretor. Tamanho e tempo são proposta. |
| 072 | 2026-12-27 | Monstros mais fortes | Vida cerca de 40% maior e dano cerca de 25% maior em todas as criaturas | Pedido do diretor. Os valores são proposta, para ajustar jogando. |
| 073 | 2026-12-27 | Atualização visual | Refinamento visual, interfaces e sistemas de apoio entram agora, em seis etapas, intercalados com feitiços, armas e monstros | Substitui a 047. Plano em `PLANO_ATUALIZACAO.md`. |
| 074 | 2026-12-27 | Tela inicial | A casa da família à noite, com janela acesa, fumaça, vaga-lumes e olhos que acendem na mata de vez em quando | Escolhida pelo diretor entre três cenas. A referência serve de inspiração, sem copiar. |
| 075 | 2026-12-27 | Salvamento | Vários espaços. Dormir salva, o automático grava ao mudar de região e ao amanhecer em um espaço próprio, e o manual fica na pausa, fora de luta | Completa a 022. |
| 076 | 2026-12-27 | Roda de feitiços | Um painel circular escolhe o feitiço ativo, de ataque, defesa ou cura. Ele sai no Q com qualquer arma na mão | O clique continua sendo o golpe da arma. |
| 077 | 2026-12-27 | Aprender feitiços | Páginas soltas nas grutas ensinam os simples desde o começo. Os fortes vêm da Morgana, a partir do capítulo 4 | Mantém a 032. |
| 078 | 2026-12-27 | Armas | 30 armas, cada uma com animação e poder próprios, em lotes de cinco. São 25 comuns e 5 lendárias | Lendária não é raridade: são cinco peças únicas, então a 064 continua valendo. Lista ainda é proposta. |
| 079 | 2026-12-27 | Armas lendárias | Uma por chefe. Ele a deixa adormecida, e uma missão ligada ao passado dele desperta o poder completo | Nomes, poderes e missões são proposta e passam por aprovação. |
| 080 | 2026-12-27 | Monstros novos | Entram a besta corcunda de crânio, o espectro de fogo azul, o morcego de asas vermelhas e a fera de galhos azuis, e outros para variar | Pedido do diretor. Os extras são proposta. |
| 081 | 2026-12-27 | Mapa do mundo | Papel velho da família. O que não foi visitado aparece em rascunho a carvão e ganha tinta e detalhe com a visita | Não revela segredos da história. |
| 082 | 2026-12-27 | Feitiços | Cada elemento tem explosão, rastro e som próprios: arcano rasga e sussurra, fogo queima e estala, água levanta e borbulha | Pedido do diretor. Sons gerados por código, para ele aprovar ouvindo. |
| 083 | 2026-12-27 | Vozes dos monstros | Cada criatura tem cinco sons próprios: presença, aviso antes do golpe, golpe, dor e morte | Pedido do diretor. O aviso permite reagir de ouvido. Sons gerados por código, para ele aprovar ouvindo. |
| 084 | 2026-12-28 | Estilo dos efeitos | O feitiço arcano é a referência: poucos tons chapados, borda dura e quebrada, corpo escuro, rachaduras e cacos | Pedido do diretor, que rejeitou o fogo com degradê liso. |
| 085 | 2026-12-28 | Espaços de salvamento | Quatro espaços, um por jornada. Cada um guarda o salvo à mão e o automático em arquivos separados. Um jogo novo usa o primeiro espaço livre e, se não houver, pergunta qual dá lugar a ele | Detalha a 075. A quantidade é proposta. Salvar fica bloqueado em luta ou com um monstro no encalço do herói. |
| 086 | 2026-12-28 | Grão da magia | Todo ataque de magia é desenhado em blocos de 2x2, com poucos tons e borda dura. O carregamento é próprio de cada elemento e mostra quanto falta para fechar | Pedido do diretor: mais pixelado, sem perder qualidade. A serpente do leviatã mantém o traço fino das criaturas. |
| 087 | 2026-12-28 | Tela inicial | A cena é montada só com peças já aprovadas do vale, escurecidas. A luz revela o desenho de dia, com borda rasgada, em vez de um círculo claro por cima | Detalha a 074. O desenho do nome do jogo e o texto dos créditos são proposta. |
| 088 | 2026-12-28 | Acabamento da magia | A magia usa o mesmo pixel dos personagens, com poucos tons chapados e contorno escuro. Os blocos de 2x2 saem | Pedido do diretor: estava pixelada demais e precisava combinar com o jogo. Substitui o grão da 086; o carregamento por elemento continua. |
| 089 | 2026-12-28 | Voz das conversas | Uma nota suave por sílaba, com a melodia da frase. O tom de cada pessoa segue a idade e o jeito dela | Pedido do diretor, que estranhou a voz anterior. Os tons são proposta, para ele aprovar ouvindo. |
| 090 | 2026-12-28 | Subida de nível | Ramos de luz e folhas em volta do corpo, que continua à vista, e uma faixa de papel com o nível e os ganhos | Pedido do diretor: melhorar o visual de quando sobe de nível. |
| 091 | 2026-12-28 | Vida no cenário | Bichos, plantas, luz e sombra reagem ao protagonista e à hora. Sombras e bichos podem ser desligados nas configurações | Pedido do diretor: mais luz, sombra, animação e detalhe, sem mudar o estilo. |
| 092 | 2026-12-28 | Cenas curtas | A câmera apresenta cada região na primeira visita e abre um jogo novo. Sem falas nem história nova, e qualquer tecla pula | Pedido do diretor: cenas animadas. As cenas da história entram com os capítulos, depois de aprovados. |
| 093 | 2026-12-28 | Níveis e talentos | Nível máximo 200. Cada nível pede mais lutas que o anterior. Cada talento tem 25 graus: 300 possíveis para 199 pontos | Pedido do diretor: 3 graus completavam rápido demais. Substitui o máximo de 30 da 066. O nível 200 é dele; a curva, os 25 graus e os valores são proposta. |
