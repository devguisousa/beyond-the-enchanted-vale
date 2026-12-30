using System;
using System.Collections.Generic;
using System.Globalization;

namespace EnchantedVale.Story
{
    public enum StepKind { Say, Place, Walk, Turn, Wait, Camera, Follow, Sound, Emote, Glimpse, Dark, Bright, Hour, Ask, Jump, Remember, Carry, Stage, Give, Take, Pay, JumpIf, Pass, Silence, Snuff, Relight, Game, Chase, Hammer, Net, Offer, Dawn, Title, Empty }

    /// <summary>Uma linha do roteiro, já entendida.</summary>
    public sealed class SceneStep
    {
        public StepKind Kind;
        public string Actor, Text, Target;
        /// <summary>A expressão do retrato nesta fala. Nulo: o rosto de sempre.</summary>
        public string Mood;
        /// <summary>De onde medir o ponto: a chave antes dos dois-pontos, como em "v:12,20".</summary>
        public string Space;
        public float X, Y, Number;
        /// <summary>Começa e já passa para a linha seguinte.</summary>
        public bool AtOnce;
        public List<(string text, string target)> Options;
        public int Line;
    }

    /// <summary>
    /// Lê Cenas.txt. Uma linha com nome e dois-pontos é fala; as que começam com @ são ação. O formato está explicado no começo do arquivo.
    /// </summary>
    public sealed class SceneScript
    {
        readonly Dictionary<string, List<SceneStep>> scenes = new();
        readonly Dictionary<string, Dictionary<string, int>> marks = new();
        public bool Has(string scene) => scenes.ContainsKey(scene);
        public IReadOnlyList<SceneStep> StepsOf(string scene) => scenes[scene];
        /// <summary>A linha para onde vai uma escolha.</summary>
        public int MarkOf(string scene, string mark) => marks[scene][mark];

        public static SceneScript Parse(string text)
        {
            var script = new SceneScript();
            List<SceneStep> steps = null;
            Dictionary<string, int> here = null;
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    var name = line.Trim('[', ']');
                    script.scenes.Add(name, steps = new List<SceneStep>());
                    script.marks.Add(name, here = new Dictionary<string, int>());
                    continue;
                }
                if (steps == null) throw Wrong(number, "falta o [nome da cena] antes");
                if (line[0] == ':') here.Add(line[1..].Trim(), steps.Count);
                else if (line[0] == '>')
                {
                    if (steps.Count == 0 || steps[^1].Kind != StepKind.Ask) throw Wrong(number, "a opção precisa vir depois de uma pergunta");
                    var parts = line[1..].Split('|');
                    if (parts.Length != 2) throw Wrong(number, "use > texto | destino");
                    steps[^1].Options.Add((parts[0].Trim(), parts[1].Trim()));
                }
                else
                {
                    var step = line[0] == '@' ? ReadAction(line[1..], number) : ReadLine(line, number);
                    step.Line = number;
                    steps.Add(step);
                }
            }
            script.Check();
            return script;
        }

        public IEnumerable<string> Names => scenes.Keys;

        static SceneStep ReadLine(string line, int number)
        {
            int colon = line.IndexOf(':');
            if (colon <= 0) throw Wrong(number, "fala é quem: texto");
            var who = line[..colon].Trim().Split(' ');
            if (who.Length > 2 || who.Length == 2 && Array.IndexOf(SceneStage.Moods, who[1]) < 0) throw Wrong(number, $"não existe a expressão {who[^1]}");
            return new SceneStep { Kind = StepKind.Say, Actor = who[0], Mood = who.Length == 2 ? who[1] : null, Text = line[(colon + 1)..].Trim() };
        }

        static SceneStep ReadAction(string line, int number)
        {
            var step = new SceneStep();
            if (line.StartsWith("&"))
            {
                step.AtOnce = true;
                line = line[1..];
            }
            var words = line.Split(' ', StringSplitOptions.RemoveEmptyEntries);
            string At(int i) => i < words.Length ? words[i] : throw Wrong(number, "faltou uma palavra");
            switch (At(0))
            {
                case "poe": step.Kind = StepKind.Place; step.Actor = At(1); ReadPoint(step, At(2), number); step.Target = words.Length > 3 ? words[3] : null; break;
                case "anda": step.Kind = StepKind.Walk; step.Actor = At(1); ReadPoint(step, At(2), number); step.Number = words.Length > 3 ? ReadNumber(words[3], number) : 1.6f; break;
                case "vira": step.Kind = StepKind.Turn; step.Actor = At(1); step.Target = At(2); break;
                case "espera": step.Kind = StepKind.Wait; step.Number = ReadNumber(At(1), number); break;
                case "camera": step.Kind = StepKind.Camera; ReadPoint(step, At(1), number); step.Number = words.Length > 2 ? ReadNumber(words[2], number) : 1.5f; break;
                case "segue": step.Kind = StepKind.Follow; step.Actor = At(1); break;
                case "som": step.Kind = StepKind.Sound; step.Target = At(1); break;
                case "emocao": step.Kind = StepKind.Emote; step.Actor = At(1); step.Target = At(2); break;
                case "vislumbre": step.Kind = StepKind.Glimpse; step.Target = At(1); step.Number = ReadNumber(At(2), number); break;
                case "leva": step.Kind = StepKind.Carry; step.Target = At(1); ReadPoint(step, At(2), number); break;
                case "escuro": step.Kind = StepKind.Dark; break;
                case "claro": step.Kind = StepKind.Bright; break;
                case "hora": step.Kind = StepKind.Hour; step.Number = ReadNumber(At(1), number); break;
                case "pergunta": step.Kind = StepKind.Ask; step.Target = At(1); step.Options = new List<(string, string)>(); break;
                case "vai": step.Kind = StepKind.Jump; step.Target = At(1); break;
                // conversa: retrato grande sobre a cena. quadro: a mesma coisa, com uma ilustração. baloes: volta ao normal
                case "conversa": step.Kind = StepKind.Stage; step.Target = SceneStage.Talk; break;
                case "quadro": step.Kind = StepKind.Stage; step.Target = At(1); break;
                case "baloes": step.Kind = StepKind.Stage; step.Target = string.Empty; break;
                case "da": step.Kind = StepKind.Give; step.Target = At(1); step.Number = words.Length > 2 ? ReadNumber(words[2], number) : 1f; break;
                case "tira": step.Kind = StepKind.Take; step.Target = At(1); step.Number = words.Length > 2 ? ReadNumber(words[2], number) : 1f; break;
                case "moedas": step.Kind = StepKind.Pay; step.Number = ReadNumber(At(1), number); break;
                case "se": step.Kind = StepKind.JumpIf; step.Text = At(1); step.Target = At(2); break;
                case "passa": step.Kind = StepKind.Pass; step.Number = ReadNumber(At(1), number); break;
                case "silencio": step.Kind = StepKind.Silence; step.Number = ReadNumber(At(1), number); break;
                case "apaga": step.Kind = StepKind.Snuff; step.X = ReadNumber(At(1), number); step.Number = ReadNumber(At(2), number); break;
                case "amanhece": step.Kind = StepKind.Dawn; break;
                case "titulo": step.Kind = StepKind.Title; step.Text = line[7..].Trim(); break;
                case "acende": step.Kind = StepKind.Relight; break;
                case "vazio": step.Kind = StepKind.Empty; break;
                case "jogo": step.Kind = At(1) switch { "corda" => StepKind.Game, "pega" => StepKind.Chase, "martelo" => StepKind.Hammer, "rede" => StepKind.Net, _ => throw Wrong(number, "os jogos são corda, pega, martelo e rede") }; step.Target = At(2); break;
                // aceitar ou deixar para depois. Quem deixa vai para o destino :depois, e o pedido continua de pé
                case "aceita": step.Kind = StepKind.Offer; step.Text = At(1); step.Target = "depois"; break;
                case "lembra": step.Kind = StepKind.Remember; step.Target = At(1); break;
                default: throw Wrong(number, "não conheço @" + words[0]);
            }
            return step;
        }

        static void ReadPoint(SceneStep step, string text, int number)
        {
            var parts = text.Split(':');
            var numbers = parts.Length == 2 ? parts[1].Split(',') : null;
            if (numbers == null || numbers.Length != 2) throw Wrong(number, "ponto é lugar:x,y");
            step.Space = parts[0];
            step.X = ReadNumber(numbers[0], number);
            step.Y = ReadNumber(numbers[1], number);
        }

        static float ReadNumber(string text, int number) => float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out float value) ? value : throw Wrong(number, text + " não é número");

        /// <summary>Uma escolha para lugar nenhum só apareceria no meio do jogo: acusa já na leitura.</summary>
        void Check()
        {
            foreach (var (name, steps) in scenes)
                foreach (var step in steps)
                {
                    if (step.Kind is (StepKind.Jump or StepKind.JumpIf or StepKind.Offer) && !marks[name].ContainsKey(step.Target)) throw Wrong(step.Line, $"não há :{step.Target}");
                    if (step.Kind != StepKind.Ask) continue;
                    if (step.Options.Count < 2) throw Wrong(step.Line, "a pergunta precisa de duas opções ou mais");
                    foreach (var (_, target) in step.Options) if (!marks[name].ContainsKey(target)) throw Wrong(step.Line, $"não há :{target}");
                }
        }

        static FormatException Wrong(int line, string why) => new($"Cenas.txt, linha {line}: {why}");
    }
}
