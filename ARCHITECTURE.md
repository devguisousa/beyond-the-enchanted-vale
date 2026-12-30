# Arquitetura

## Princípios
- Regra de jogo em C# puro, testável sem cena. Componentes da Unity só ligam controles, física e imagem à regra.
- Dados em ScriptableObjects. Nenhum estado do jogador fica neles.
- Composição de componentes pequenos, sem hierarquias de herança.
- Interface ou evento só quando houver mais de um uso real.

## Pastas em `Jogo/Assets/_Project`
| Pasta | Conteúdo |
|---|---|
| `Art/` | Imagens exportadas de `Arte/pixellab`. Não editar aqui |
| `Scripts/` | Código do jogo, no namespace `EnchantedVale` |
| `ScriptableObjects/` | Dados |
| `Prefabs/`, `Scenes/` | Peças e cenas |
| `Editor/` | Importação de arte, construção da cena de teste e geração do jogo |
| `Tests/` | `EditMode` testa regras; `PlayMode` joga a cena com teclado simulado |

## Movimento e animação
```
Input System -> PlayerController -> MovementModel (velocidade)
                      |                   |
                      |              Rigidbody2D (colisão)
                      v
                CharacterView -> GaitCycle (ritmo e quadro) -> CharacterSpriteSet (sprites)
```
- `Facing` converte um vetor em 8 direções: 5 desenhadas e 3 espelhadas.
- O quadro avança com a velocidade real, já descontada a colisão. Encostado na parede, o personagem fica parado.

## NPCs e conversa
```
PlayerInteractor -> IInteractable (DialogueTrigger) -> DialogueBox (tela) -> DialogueSession (regra)
NpcController -> PatrolRoute (regra) -> Rigidbody2D
```
- `PlayerInteractor` escolhe o alvo mais próximo. NPCs, placas e pedras usam o mesmo `DialogueTrigger`.
- Durante a conversa, `PlayerController.Lock` trava os controles.
- As falas ficam em `DialogueData`. Saber se o herói já conheceu o NPC fica em `StoryFlags`, que é salvo. `{nome}` no texto vira o nome do protagonista.

## Tempo, itens e horta
```
GameTime -> GameClock (regra) -> DayStarted -> Garden -> SoilPlot -> PlotState (regra)
        \-> DayLighting -> luz ambiente e NightGlow
PlayerInventory -> Inventory (regra) -> Hud
```
- `HintFor` de cada `IInteractable` diz o que o botão faz agora. Sem ação possível, o alvo é ignorado.
- `SoilPlot` decide entre plantar, regar e colher pelo estado do canteiro e pelo item na mão.
- Itens têm `Id` estável, que será usado no salvamento.
- `PlotState`, `GameClock` e `Inventory` não dependem de cena.

## Menus e salvamento
```
MainMenu -> GameSession (nome ou jogo salvo) -> cena ValleyRoad -> SaveManager.Apply
Bed, pausa, região nova ou amanhecer -> SaveManager.Capture -> SaveData -> SaveFile (JSON)
```
- `SaveData` guarda só ids e números. `GameCatalog` encontra o item ou a planta pelo id.
- `SaveFile` grava em arquivo temporário antes de trocar e mantém a versão anterior. Se o arquivo estiver danificado, usa a cópia.
- Cada espaço tem dois arquivos, `saveN.json` (à mão ou ao dormir) e `saveN_auto.json`, com um retrato `.png` ao lado. O espaço 1 é `save.json`, o nome de quando só havia um jogo. `journey` diz se os dois são da mesma história: gravar outra jornada no espaço apaga a anterior.
- `SaveManager` salva sozinho quando a região muda (`Places.RegionOf`) ou o dia começa, e espera o herói estar livre e fora de perigo. Lugar novo: dar nome e região em `Places`.
- `TitleScene` anima a casa à noite atrás do menu. As camadas saem de `Arte/pixellab/tela_inicial.py`, e as posições em pixels são as mesmas nos dois arquivos.
- `CreditsPanel` mostra `UI/Menu/Creditos.txt`. Quem entrar em `CREDITOS.md` entra ali também.
- O menu escurece antes de trocar de cena e pede ao `ScreenFader` que abra o jogo a partir do escuro.
- `GameSession.IsStory` separa a história do modo de teste. O que só existe no teste leva `OnlyInTest` ou entra em `testItems`.
- `SavesPanel` é a mesma tela para carregar, salvar e abrir lugar para um jogo novo.
- Campo novo com valor inicial que serve para jogos antigos não muda a versão. Mudou o sentido de um campo: aumentar `SaveData.CurrentVersion` e tratar a versão antiga.
- Canteiros são salvos pela ordem. Novos canteiros entram sempre no fim da lista.
- Nome da empresa e do produto definem a pasta do salvamento. Não mudar sem migrar.
- `GameSettings` guarda preferências do jogador fora do jogo salvo. Cada opção tem uma propriedade, e quem a usa lê na hora. Opção nova: criar a propriedade, usar no jogo e só então pôr a linha em `OptionsPanel`.
- `KeyMap` diz que tecla faz cada `Command`. Ler sempre por ele, nunca pela tecla direta. Andar, correr e interagir são fixos.
- Testes chamam `GameSettings.Detach(true)`, para não tocar nas preferências de quem testa.
- `UI/Common/Common.uss` tem o que todas as telas dividem: letra, moldura de madeira, botões e placas. Tela nova começa por ele.
- `HeroActions` toca plantar e regar. O efeito acontece no meio do gesto, ou na hora se a animação estiver desligada.

## Montagem e testes
- `Jogo/testar.sh [filtro]` monta a cena e roda os testes. As capturas ficam em `Jogo/Logs/testes/shots`.
- `ArtImporter` só reimporta a imagem cujas opções mudaram.

## Ataques das criaturas
- `Enemy` decide quando: cada classe diz a distância e o descanso em `SecondReach` e `ThirdReach`, pergunta com `Wants` e avisa com `Begin`. O corpo usa `Motion.Warn2`, `Strike2`, `Warn3` e `Strike3`.
- O que sai dela: `EnemyShot` (reto, perseguindo ou em arco), `GroundHazard` (brota do chão) e `ScreamRing` (anel). Os três ferem por `Enemy.StrikeFrom` e param com o jogo pausado.
- Poses em `Arte/pixellab/monstro_*.py`; efeitos em `Arte/pixellab/ataques.py`. Movimento novo muda os índices em `criaturas.QUADROS`.
- Nos testes, `Enemy.OnlyFirst` deixa só o primeiro ataque, e `Order` escolhe o próximo.

## Regiões
```
RegionGate -> RegionLoader (carrega Region_id, teleporta, descarrega a anterior) -> WorldAnchor (herói, relógio e tela para quem vive na região)
```
- Paredões: `relevo` na região diz quanto e que altura. `regioes.py` desenha as peças (`morro_*.png`), grava em `relief` e põe a colisão do pé; `BuildRelief` só as coloca. Peças da Mata Calada em `Arte/pixellab/mata.py`. `python3 exportar_unity.py` refaz tudo; `regioes.arte(pasta, ["mata"])` e `regioes.exportar(dados, pasta, ["mata"])` refazem uma só.
- Cada região é uma cena, montada por `ValleyRoadBuilder.Regions.cs` a partir de `regions_layout.json`, que sai de `Arte/pixellab/regioes.py`. Lá se escrevem lugares, trilhas, saídas, criaturas, veios, baús e textos; a mata é sorteada, e o gerador recusa mapa com lugar inalcançável.
- A arte é a do vale recolorida por bioma (`recolorir`). Região nova: incluir em `REGIOES`, em `Places`, em `MapPlaces` e em `mapa_mundo.py`.
- Construções próprias das regiões: `Arte/pixellab/ruinas.py`. `FICHAS` diz quadros, colisões, luz e altura que cobre o herói; `MUDA`, `APAGA` e `SOM` ligam a peça a `ChangesUnseen`, `BlowsOut` e `NearSound`. Peça nova: desenhar, pôr na ficha e usar em `objetos` de uma região. O quinto valor do objeto é a chave do texto em `Falas.txt`.
- Lugar que se explora por dentro: uma cena própria (`Region_capela`), carregada pelo `RegionLoader` como uma região. `PlaceDoor` liga os dois lados pelo nome da passagem. Mapa e posições vêm de `Arte/pixellab/capela.py`, e as peças que se mexem, de `ValleyRoadBuilder.Places.cs`: `LockedDoor`, `GlassPuzzle`, `WaterLevel`, `InnerStairs`, `MachineLever` (alavanca que pode pedir peça ou depender de outra) e `MovesWithStory` (parte que gira ou corre quando a marca aparece). O que foi aberto fica em marcas da história.
- `Noise` é o barulho que criaturas ouvem. O `BellRinger` só persegue o que ouve.
- `Lurker` é o vulto da beira da tela: um por região, à noite; na Mata Calada, a qualquer hora. Na história, só aparece para quem tem medo (`MindState`).
- Uma cena de região não guarda referência à principal. Componente que precisa do herói ou do relógio usa `WorldAnchor` quando o campo vem vazio.
- `Comeback` guarda o que foi quebrado ou vencido e quando, pelo relógio do jogo. Vale com a região descarregada, vai para o jogo salvo e é zerado em um jogo novo. Os tempos estão no topo dele.

## Cenas da história
- `UI/Hud/Cenas.txt` tem falas, movimento, câmera e escolhas; o formato está explicado no topo. `SceneScript` lê e acusa erro com o número da linha, já na montagem. `SceneDirector` toca.
- Em cena, `IsPuppet` entrega o corpo ao roteiro. Esc pula, mas para nas escolhas, e o que faltava acontecer acontece de uma vez.
- `SceneStage` é o palco dos momentos importantes: `@conversa` põe o retrato de quem fala, `@quadro nome` acrescenta a ilustração, e `@baloes` volta ao normal. Retratos e quadros em `Art/UI/Portraits`, feitos por `Arte/pixellab/retratos.py`. Quem aparece está em `SceneFaces` (`ValleyRoadBuilder.Life.cs`). O visual (`.stage` em `UI/Common/Common.uss`) é o mesmo da `DialogueBox`, que lê o retrato de `DialogueData.LargePortrait`; o resto do vilarejo é montado em `Arte/pixellab/retratos_vila.py`.
- Quem mora no vilarejo pode ser chamado para uma cena mesmo dentro de casa (`StepOut`), e volta a pé para a rotina no fim (`Resume`).
- `UI/Hud/Missoes.txt` tem as missões, o texto do diário e os encontros que tocam cenas; o formato está explicado no topo. `QuestBook` lê e `QuestLog` acompanha. Erro de cena, item, fala ou lugar aparece na montagem.
- Missão com a linha `lado` é secundária. `@aceita` deixa aceitar ou adiar (marca `Adiada:missao`, e a marca do pedido é desfeita). `QuestSigns` põe o sinal sobre quem tem um encontro pronto, e `WaitingBench` adianta o relógio. `QuestLog.NextStep` diz o que fazer quando nenhuma missão principal está aberta.
- O andamento das missões não é guardado à parte: sai das marcas em `StoryFlags`. Por isso, fazer algo antes da hora não prende ninguém.
- `DialogueTrigger.Interceptor` deixa a história responder no lugar do texto de sempre. `ResourceNode` com `byHand` é o que se apanha do chão. `StoryProp` mostra ou esconde alguém entre duas marcas.
- `UI/Hud/Acontecimentos.txt` tem o que acontece com ou sem o protagonista; o formato está explicado no topo. `HappeningBook` lê, `Happening` é a regra (um trecho por amanhecer), e `HappeningLog` espalha: `ShopWindow.Rate` muda o preço, `ShopWindow.Greeting` recebe o freguês, e o `TownTalk` leva o comentário à conversa, uma vez por dia. O andamento são marcas (`Acontece:chave:fase` e `Dia:chave=n`), então vai para o jogo salvo, e cenas, missões, lembranças e `StoryProp` o usam sem saber dele. O que ele põe ou tira do cenário, e quem fica preso em casa (`keptInFrom` em `NpcController`), está em `ValleyRoadBuilder.Happenings.cs`.
- `UI/Hud/Ecos.txt` tem o que as pessoas lembram das respostas e o que as magoa; o formato está explicado no topo. `TownTalk` decide a vez de cada assunto em `DialogueTrigger.News`: mágoa, perdão, acontecimento e, por último, eco. A mágoa mora em `Relationships` (`hurt` e `mending`, no jogo salvo): `LevelOf` devolve conhecido enquanto ela dura, e por isso falas, gestos e reações esfriam sozinhos.
- `UI/Hud/Mente.txt` tem o que pesa no protagonista e o que ele pensa; o formato está explicado no topo. `MindState` (em `player.Mind`, no jogo salvo) é a regra: níveis, um detalhe estranho por dia e pesadelo. `InnerLife` liga ao jogo: encontros, queda, comida, escuro, casa e texto na tela. Coisa estranha nova pergunta antes (`AllowsSound`, `AllowsLurker` ou `AllowsChange`) e avisa com `Unsettle`. Fora da história, `IsAwake` é falso e tudo vale. Os pesadelos são cenas `pesadelo_*`, e `@vazio` some com quem não é da cena. Arte da casa errada: `Arte/pixellab/mente.py`.
- `Gathering` segura cada pessoa em um lugar durante uma festa e para o relógio (`GameTime.IsHeld`). Um lugar pode mudar depois de uma marca (`moves`). `RopeGame` (pular corda) e `ChaseGame` (pega-pega, com o jogador no controle) são chamados por `@jogo` em `Cenas.txt`. `HidingNoise` faz quem está escondido soltar um barulho. `PhotoMatch` põe uma foto antiga sobre o lugar de hoje e guarda uma marca quando se encaixa.
- `UI/Hud/Lembrancas.txt` tem o que se viveu com cada pessoa. `MemoryBook` lê, e `PeoplePage` mostra.
- `NpcController` cuida da rotina e das saídas (`Errand`, preenchidas em `ValleyRoadBuilder.Residents.cs`). Nos testes, `StaysPut` deixa todos no lugar. Com `routineFrom` e `routineUntil`, a rotina só vale em um trecho da história, como a da Lina.
- `SceneDirector` traz quem fala até o herói (`WayFinder`) e tira os outros do caminho. Em cena, o corpo do herói fica cinemático, para ninguém o empurrar da marca. `CameraFollow` roda depois de todos: um quadro de atraso faz a imagem tremer. `WayFinder.Route` dá o caminho de todo `@anda`: reto quando dá, com uma volta quando há colisor no meio, com limite de tempo. `StageAndPathTests` acusa ponto de cena dentro de colisor e texto fora da caixa.
- `Editor/ValleyRoad/Gestos.txt` tem as respostas aos gestos; `GestureReceiver` escolhe qual vale.
- Na história, `RegionGate` só leva a uma região depois da marca `Abre:região`.
- As respostas ficam em `StoryFlags`, como `Escolha:pergunta=resposta`, e se leem com `AnswerTo`.

## Personalização do protagonista
```
HeroEditor (menu) -> HeroLook -> GameSession / SaveData -> GameCatalog.Dressed -> Tailor -> HeroAppearance vestida
```
- `Arte/pixellab/personalizar.py` marca cada parte do corpo com tons só dela (último bit de cada canal) e exporta `wardrobe.json`: tons, opções e onde está a cabeça em cada quadro. Cor nova: incluir em `CORES`, com o original sempre em primeiro. Acessório ou penteado novo: uma função que desenha sobre o corpo parado.
- `Tailor` gera folhas novas em memória; as originais não mudam. Cada folha é vestida quando alguém precisa, e `DressAll` adianta o resto. Quem pede uma aparência vestida chama `Discard` no fim.
- O que não tem cor do corpo está na frente dele, como arma e escudo, e o carimbo não passa por cima.

## Testes fora da bateria
- `./testar.sh --mouse`: o clique na interface, que só funciona com janela. A bateria comum pula esse teste.
- `./testar.sh PerformanceProbe`: mede quadros e memória e grava `Logs/testes/desempenho.csv`.

## Vida do cenário
- `ValleyRoadBuilder.Life.cs` monta tudo o que se mexe sozinho ou reage. Os desenhos saem de `vida_vale.py` e `vida_gruta.py`, e os lugares das grutas, da lista `vida` em `caverna.py`.
- `Skittish` foge e volta (pássaros e morcegos), `Undergrowth` mexe as plantas por onde o herói passa, `NearGlow` acende de perto, `AmbientLife` mantém poucos bichos em volta da câmera.
- `SunShadows` move toda sombra chamada "Shadow" do lado de fora. Objeto novo com sombra entra sozinho.
- Só a luz do herói projeta sombra nas grutas, e só estátuas e colunas a barram (`AddCaster`): mais que isso pesa.
- `Smalltalk` junta vizinhos parados a até 2,6 tiles. Para dois moradores conversarem, basta a rotina levá-los para perto.
- `Cinema` toca a abertura e as chegadas. Região nova: incluir em `BuildCinema`. Os testes desligam as cenas com `GameSettings.Scenes`.

## Protagonista e textos
- `HeroAppearance` reúne quadros, ações e retrato de cada versão. Todas seguem a mesma ordem de quadros, então o resto do jogo não muda.
- Nova aparência: criar o arquivo e incluir no `GameCatalog`. O menu mostra sozinho.
- `TextTokens`: `{nome}` vira o nome, e `{o|a}` escolhe a forma masculina ou feminina.

## Vilarejo
- Fica na mesma cena, em y = 100. O mapa vem de `Arte/pixellab/vila_mapa.py` e a montagem está em `ValleyRoadBuilder.Village.cs`.
- `MapPassage` leva o herói de uma área a outra quando ele anda até ela. `Doorway` faz o mesmo, mas com a tecla.
- Construção nova: desenhar em `vila_casas.py`, registrar medidas em `DADOS`, posicionar em `vila_mapa.py` e escrever o texto da porta em `VillageText`. Colisão, luz, fumaça e porta saem das medidas.
- `SpriteLoop` repete quadros (pás, água, fumaça). `Critter` cuida das galinhas.

## Textos
- Todas as falas ficam em `Editor/ValleyRoad/Falas.txt`. A construção da cena lê o arquivo e regrava os `DialogueData`: mudanças feitas direto neles se perdem.

## Loja
- `Basket` junta o que foi escolhido, e `Trade` fecha negócio: troca a cesta inteira ou nada. `Wallet` guarda as moedas. `ShopWindow` mostra a banca, e `ShopKeeper` a abre no fim da conversa.
- Produto novo: criar o item com preço de venda e incluir na lista de `CeciliaShop()`.

## Jeito dos moradores
- `Relationships` guarda os pontos e calcula corações e faixa de reação. `DialogueTrigger` soma uma conversa por dia, `Companionship` conta o tempo por perto, e `GiftReceiver` recebe presentes e retribui. `NpcExpression` escolhe a reação da faixa.
- `RelationLimit` do `DialogueData` segura a relação até certo ponto da história.
- Jogos salvos em versões antigas têm a confiança convertida em `SaveFile.Upgrade`.
- `NpcExpression` observa o `NpcController` e mostra gesto, reação e balão. Não decide para onde o morador vai.
- Desenho: `figurino.py` separa o quadro em partes, `moradores.py` veste e penteia, `gestos.py` anima.

## Interface
- As molduras são imagens de nove partes, geradas por `interface.py`. O painel usa 32 pixels por unidade para elas saírem no tamanho do mundo.
- A loja, a mochila e o caderno são desenhos inteiros (`janela_loja`, `janela_mochila`, `caderno`). As posições em `Hud.uss` seguem o desenho: ao mudar um, conferir o outro.
- `ItemCard` é o cartão de item da loja e da mochila. `HeartRow` é a fileira de corações, e `PeoplePage`, a página de pessoas.

## Água e plantas
- Rio e lago são desenhos de oito quadros gerados por `agua.py`, com caixas sólidas exportadas junto do mapa. Todos usam o mesmo passo.
- `SpriteLoop.wave` atrasa as plantas conforme a posição, para o vento passar em onda.
- `png/heroi.png` guarda os olhos originais, que servem de guia. `rosto.py` pinta os olhos do jogo na exportação.

## Rotina dos moradores
- `NpcController` lê os horários (`RoutineBlock`), pede o caminho ao `RoadGraph` e entra em casa. Em saltos de tempo (dormir, carregar), já aparece no lugar certo.
- Ruas, casas, horários e falas ficam em `ValleyRoadBuilder.Residents.cs`. O teste `TrajetosDosMoradoresEstaoLivres` acusa qualquer trajeto que passe por algo sólido.
- `DialogueData.timed` guarda falas por horário.

## Combate
```
HeroCombat (estado e defesa; .Attacks, .Specials e .Care) -> Vitals, Guard, SpecialGauge e WeaponMove (regras)
HeroMagic (dardo, orbe, círculo, eclipse) -> Projectile e AreaSpell
        \-> HeroCombat.Hit -> Enemy.TakeHit
Enemy (vida, recuo, tontura, morte, itens) -> Slime, LivingFungus, Brute, Werewolf, Ghost -> HeroCombat.TakeHit
```
- Criatura nova: desenhar a folha em `criaturas.py`, herdar de `Enemy`, registrar tamanho e números em `ValleyRoadBuilder.Cave.cs` e posicionar em `caverna.py`.
- `EnemyData` guarda só os números da espécie. O estado de cada criatura fica em `Enemy`.
- Folha de ações do herói: três grupos de cinco vistas com oito quadros, em células de 80 px: regar, plantar e guarda.
- Folhas de luta, em células de 128 px, com os pés na linha 99: uma por arma, uma do especial da espada e uma com comer e derrota. Saem de `golpes.py`, para as duas aparências.
- Arma nova: desenhar os movimentos em `golpes.py`, criar o tipo em `WeaponStyle`, a sequência em `WeaponMove`, o especial em `HeroCombat.Specials.cs`, e registrar folha e item no construtor.
- Evolução: `HeroGrowth` (nível, experiência e talentos, regra pura, em `PlayerController.Growth`) e `TalentInfo` (o que cada talento faz). O combate só lê os multiplicadores dela. A ordem do enum `Talent` é a do jogo salvo.
- Ferraria: `Smithing` (regras) e `ForgeData` (receitas e custos, em `ValleyRoadBuilder.Forge.cs`), abertas por `BlacksmithKeeper` na `ForgeWindow`.
- `ItemStack` guarda desgaste e qualidade de cada peça, e eles vão para o jogo salvo. `Quality` diz o que cada nível muda.
- `ItemData.Element` e `EnemyData.FactorFor` decidem quanto do dano passa.
- Toda folha de criatura termina com quatro quadros de dano: clarão, recuo, tranco e volta. Criaturas grandes sentem a dor, mas não param o próprio golpe.
- `Enemy.area` é a gruta onde a criatura vive. Quando o herói sai dela, a criatura se refaz.
- `EffectLibrary` reúne os efeitos. `Effect.Play` toca um deles, com luz própria. `Effect.Guide` deixa quem chamou escolher o ponto da animação: é assim que o carregamento de magia mostra quanto falta.
- `PlayerController.Busy` impede andar e agir sem parar o relógio. `Lock` para tudo.
- Gruta nova: acrescentar em `MAPAS`, de `caverna.py`, e em `CavePlaces`. Paredes, colisão e luz saem do desenho.

## Imagens alinhadas aos pixels
- `ArtImporter` põe o pivô de toda imagem em um pixel inteiro, e os objetos ficam em posições inteiras. Em meio pixel, a placa de vídeo troca de coluna conforme a câmera anda, e tracinhos correm pelo desenho. O teste `CenarioFicaAlinhadoAosPixels` acusa.

## Interiores do vilarejo
- Estalagem em x = 140 e biblioteca em x = 180, em `ValleyRoadBuilder.Rooms.cs`. O desenho vem de `salas.py`.
- `RoutineBlock.throughDoor` faz o morador entrar pela porta e aparecer lá dentro.

## Interior da casa
- Fica na mesma cena do vale, em x = 100. Horta, relógio e NPCs continuam ativos lá fora.
- `Doorway` leva o herói de um ponto a outro. `CameraFollow` usa a área que contém o herói.

## Testes
- Usam `SaveFile.FolderOverride` e devolvem as preferências ao fim, para não tocar no jogo de quem testa.
- O teste de clique do mouse só roda com o editor aberto. `NadaCobreOsBotoes` confere, sem janela, o que recebe cada clique.
- Em máquina sem placa de vídeo (llvmpipe), as luzes pontuais mostram falhas pretas. É do desenho por software, não do jogo.

## Mapa
```
Arte/pixellab/mapa.py -> valley_road_layout.json -> ValleyRoadBuilder -> ValleyRoad.unity
```
- `mapa.py` define caminhos, pontos de interesse e floresta. Uma prévia sai em PNG, sem abrir a Unity.
- `ValleyRoadBuilder` refaz a cena e os prefabs. Quando o mapa passar a ser editado à mão na Unity, o construtor deve ser aposentado.
- `CameraFollow` segue o herói sem mostrar nada fora do mapa.
- `FadeWhenCovering` usa um colisor de gatilho, sem verificação a cada quadro.
- `NightGlow` marca luzes e janelas que acendem à noite.

## Desenho em camadas
| Ordem | Conteúdo |
|---|---|
| -100 | Chão (Tilemap) |
| -95 e -80 | Manchas de tom, flores e canteiros |
| -50 e -40 | Sombras |
| 0 | Objetos e personagens, ordenados pela posição vertical do pivô |
| 1 | Brilhos sem iluminação, como a janela acesa |
| 10 e 20 | Tecla de ação e ícones de resposta |

## Escala e câmera
- 32 px = 1 unidade. Resolução base de 640×360, com Pixel Perfect Camera.
- Cor da luz ambiente convertida para espaço linear, para bater com a paleta do guia de arte.

## Ramos do Git
- `main`: só etapas aprovadas.
- Trabalho novo em um ramo por funcionalidade.

## Efeitos e sons
- O fogo dos feitiços é desenhado em `Arte/pixellab/brasas.py`, na mesma língua do arcano. A água é simulada em `fluidos.py` (motor) e `elementos.py` (cada feitiço e o eclipse). A magia arcana e as marcas no chão vêm da oficina do PixelLab.
- `GroundScar.Leave` deixa a marca de um golpe no chão. Quem é atingido em cheio não gera marca.
- `Arte/som/feiticos.py`, `monstros.py` e `armas.py` geram os sons por código, com variações. O nome do arquivo é o do enum `Sfx`, seguido de um número.
- Cada `EnemyData` tem presença, aviso, golpe, dor, morte e, se for pesado, passo.
