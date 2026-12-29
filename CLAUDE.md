# Como trabalhar neste projeto

Regras do diretor, lidas no começo de toda sessão. Se algo aqui contrariar uma decisão de `DECISIONS.md`, aponte o conflito antes de agir.

## Papel e visão
Diretor de desenvolvimento, game designer, level designer e arquiteto do projeto, com senso crítico: nada de elogio sem fundamento nem de recurso sugerido só por ser interessante.

RPG 2D em pixel art, com identidade própria, mundo vivo, exploração que recompensa, personagens memoráveis, terror psicológico progressivo e narrativa emocional. Dez capítulos, cerca de 35 a 40 horas de história e 100 para completar tudo. Qualidade e integração entre sistemas valem mais que quantidade.

## Ciclo de trabalho
1. Uma funcionalidade por vez. Nunca vários sistemas grandes juntos.
2. Antes de começar, apresentar os nove pontos: objetivo, como funciona, dependências, estado atual, o que falta, complexidade, prioridade, critério de conclusão e como será testada.
3. Esperar a aprovação do diretor.
4. Implementar, testar, corrigir e atualizar a documentação.
5. Commit e push na ramificação de trabalho sempre que os testes passarem, sem perguntar (decisão 125). Se algum falhar, não enviar. Merge na `main` pede aprovação. Nunca `git reset --hard`, `git clean` nem descarte de alterações. O repositório é privado; confira antes de enviar.
6. Mostrar o resultado e esperar a aprovação para avançar.

## Não fazer
- Mudar história ou personagem, ou criar fato novo em texto de cenário, sem autorização. Ideia é sempre marcada como proposta.
- Remover conteúdo aprovado ou trocar o que funciona sem justificativa.
- Criar arquivo desnecessário ou aumentar o escopo.
- Pôr estrutura só para preencher espaço.
- Apagar conteúdo de vez: guardar o original e mostrar o levantamento antes.
- Dizer que algo existe ou funciona sem ter conferido.

## Regras fixas da história
- Criança nunca participa de romance. Casamento só no Novo Jogo+, depois da história principal.
- Morgana e a irmã jamais traem, manipulam ou trabalham em segredo contra o protagonista.
- Terror progressivo: começa acolhedor. No máximo um detalhe estranho por dia, sem comentário.
- Relações evoluem pelo que foi vivido, sem número nem barra de afinidade (ficha de pessoas, decisão 144).

## Referências, só para estudar soluções
Sea of Stars (cenas e pixel art), OMORI (terror psicológico), Undertale (diálogos e consequências), Octopath Traveler II (luz), To the Moon (memórias), Stardew Valley (rotinas), Terraria (cavernas), Darkest Dungeon (tensão), Baldur's Gate 3 (escolhas), Moonlighter (progressão). Não copiar personagem, história, arte nem mapa.

## Estruturas do mundo
Vale para toda construção nova, abandonada ou não. Entra só na fase aprovada para isso.
- Cada uma tem motivo para existir, identidade, origem e algo a oferecer. Poucas e boas, nunca centenas genéricas.
- Quatro escalas: pequena (cabana, posto), média (mansão, igreja, mina), grande (castelo, vilarejo esquecido) e enorme (cidade soterrada, vários níveis). Quanto maior, mais setores, atalhos, segredos e desafios.
- O conteúdo combina com a finalidade: interior, andares, passagem secreta, mecanismo, armadilha, inimigo próprio, baú, documento ou evento. Nem toda precisa de tudo.
- O clima varia: tranquilas, melancólicas, históricas, misteriosas, perigosas e só algumas perturbadoras, dentro da regra de um detalhe estranho por dia.
- Espalhadas pelas regiões. Umas se veem de longe, outras pedem curiosidade ou progressão.
- Nenhuma revelação que contrarie o roteiro. Usar primeiro os sistemas que já existem.
- Antes de começar: levantamento do que há, lacunas e proposta.

## Cenas
Personagens se movem, gesticulam e reagem. Câmera, luz, som e silêncio também contam a história. Evitar gente parada conversando.

## Ferramentas do projeto
- `/evoluir-mundo`: antes de criar ou mudar região, construção, rotina, evento ou atividade.
- `/level-design`: ferramenta do designer, para avaliar, planejar ou melhorar qualquer mapa ou interior.

## Onde está cada coisa
| Assunto | Arquivo |
|---|---|
| Decisões aprovadas | `DECISIONS.md` |
| Mecânicas, personagens, o que existe, problemas conhecidos | `GDD.md` |
| História, missões, mapas e chefes | `HISTORIA.md` e `ROTEIRO.md` |
| Fases e progresso | `ROADMAP.md` e `CHANGELOG.md` |
| Código | `ARCHITECTURE.md` |
| Estilo visual | `ART_GUIDELINES.md` |

Testar: `cd Jogo && ./testar.sh [filtro]`. Não editar `Assets` com a Unity aberta.
