using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Text.RegularExpressions;

namespace EnchantedVale.Story
{
    public sealed class QuestStep
    {
        public string Goal, Note;
        public string[] Marks;
        /// <summary>Respostas que o próprio diário oferece. Vazio na maioria dos passos.</summary>
        public readonly List<(string text, string id)> Options = new();
        /// <summary>Onde a resposta fica guardada, no mesmo formato das perguntas das cenas.</summary>
        public string AnswerMark(string id) => $"Escolha:{Marks[0].ToLowerInvariant()}={id}";
    }

    public sealed class Quest
    {
        public string Id, Title, Ending;
        /// <summary>Secundária: nunca segura a história, e quem pede aceita esperar.</summary>
        public bool IsSide;
        /// <summary>Quem pede e onde encontrar, para o diário lembrar de quem ficou para depois.</summary>
        public string Asker = string.Empty;
        /// <summary>O jogador disse "agora não".</summary>
        public string PostponedMark => "Adiada:" + Id;
        public bool Uses(string mark) => Starts.Contains(mark) || Steps.Any(s => s.Marks.Contains(mark));
        public string[] Starts = Array.Empty<string>();
        public readonly List<QuestStep> Steps = new();

        public bool HasStarted(Func<string, bool> has) => Starts.All(has);

        /// <summary>O primeiro passo que ainda falta, ou o número de passos quando acabou.</summary>
        public int StepNow(Func<string, bool> has)
        {
            int i = 0;
            while (i < Steps.Count && Steps[i].Marks.All(has)) i++;
            return i;
        }
    }

    public enum MeetingKind { Talk, Always, Near, Dawn, When, Sleep }

    /// <summary>Quando uma cena toca. Dawn não toca nada: só guarda a marca.</summary>
    public sealed class Meeting
    {
        public MeetingKind Kind;
        public string Target, Scene;
        public float Radius, FromHour, ToHour = 24f;
        public string[] Needs = Array.Empty<string>();
        public (string item, int count)[] Items = Array.Empty<(string, int)>();
        public int Line;

        /// <summary>As marcas pedidas existem, e as proibidas (!Marca), não.</summary>
        public bool Allows(Func<string, bool> has) => Needs.All(n => n[0] == '!' ? !has(n[1..]) : has(n));
    }

    /// <summary>
    /// Lê Missoes.txt. O andamento não é guardado à parte: sai das marcas da história, que já vão para o jogo salvo.
    /// Por isso, fazer algo antes da hora nunca prende ninguém.
    /// </summary>
    public sealed class QuestBook
    {
        public const string ScenePrefix = "Cena:";
        const string MeetingsTitle = "encontros";

        public readonly List<Quest> Quests = new();
        public readonly List<Meeting> Meetings = new();

        public static QuestBook Parse(string text)
        {
            var book = new QuestBook();
            Quest quest = null;
            bool inMeetings = false;
            int number = 0;
            foreach (var raw in text.Split('\n'))
            {
                number++;
                var line = raw.Trim();
                if (line.Length == 0 || line[0] == '#') continue;
                if (line[0] == '[')
                {
                    int close = line.IndexOf(']');
                    if (close < 0) throw Wrong(number, "falta fechar o colchete");
                    var id = line[1..close];
                    inMeetings = id == MeetingsTitle;
                    if (inMeetings) continue;
                    if (book.Quests.Any(q => q.Id == id)) throw Wrong(number, $"[{id}] aparece duas vezes");
                    book.Quests.Add(quest = new Quest { Id = id, Title = line[(close + 1)..].Trim() });
                }
                else if (inMeetings) book.Meetings.Add(ReadMeeting(line, number));
                else if (quest == null) throw Wrong(number, "falta o [nome da missão] antes");
                else if (line.StartsWith("comeca ")) quest.Starts = List(line[7..]);
                else if (line == "lado" || line.StartsWith("lado "))
                {
                    quest.IsSide = true;
                    quest.Asker = line[4..].Trim();
                }
                else if (line.StartsWith("fim ")) quest.Ending = line[4..].Trim();
                else if (line[0] == '-')
                {
                    var parts = line[1..].Split('|');
                    if (parts.Length != 2) throw Wrong(number, "um passo é - objetivo | marcas");
                    quest.Steps.Add(new QuestStep { Goal = parts[0].Trim(), Marks = List(parts[1]), Note = string.Empty });
                }
                else
                {
                    if (quest.Steps.Count == 0) throw Wrong(number, "o texto do diário vem depois de um passo");
                    var step = quest.Steps[^1];
                    if (line[0] == '>')
                    {
                        var option = line[1..].Split('|');
                        if (option.Length != 2) throw Wrong(number, "uma resposta é > texto | nome");
                        step.Options.Add((option[0].Trim(), option[1].Trim()));
                        continue;
                    }
                    step.Note = step.Note.Length == 0 ? line : step.Note + " " + line;
                }
            }
            foreach (var q in book.Quests)
                if (q.Starts.Length == 0 || q.Steps.Count == 0 || string.IsNullOrEmpty(q.Ending) || q.Steps.Any(s => s.Note.Length == 0)) throw new FormatException($"Missoes.txt: [{q.Id}] precisa de comeca, de passos com texto e de fim");
            return book;
        }

        static Meeting ReadMeeting(string line, int number)
        {
            var parts = line.Split('|');
            var head = parts[0].Split('>');
            var words = head[0].Split(' ', StringSplitOptions.RemoveEmptyEntries);
            var meeting = new Meeting { Line = number, Scene = head.Length > 1 ? head[1].Trim() : null, Needs = parts.Length > 1 ? List(parts[1]) : Array.Empty<string>() };
            string At(int i) => i < words.Length ? words[i] : throw Wrong(number, "faltou uma palavra");
            meeting.Target = At(1).Replace('_', ' ');
            switch (words[0])
            {
                case "@fala": meeting.Kind = MeetingKind.Talk; break;
                case "@sempre": meeting.Kind = MeetingKind.Always; break;
                case "@dorme": meeting.Kind = MeetingKind.Sleep; break;
                case "@quando": meeting.Kind = MeetingKind.When; meeting.Target = At(1); break;
                case "@amanhece": meeting.Kind = MeetingKind.Dawn; meeting.Target = At(1); break;
                case "@perto":
                    meeting.Kind = MeetingKind.Near;
                    meeting.Radius = Number(At(2), number);
                    var hours = At(3).Split('-');
                    if (hours.Length != 2) throw Wrong(number, "as horas são 7-18");
                    meeting.FromHour = Number(hours[0], number);
                    meeting.ToHour = Number(hours[1], number);
                    break;
                default: throw Wrong(number, "não conheço " + words[0]);
            }
            if (meeting.Kind != MeetingKind.Dawn && string.IsNullOrEmpty(meeting.Scene)) throw Wrong(number, "falta > cena");
            if (parts.Length > 2)
                meeting.Items = List(parts[2]).Select(i => i.Split(' ')).Select(i => i.Length == 2 ? (i[0], (int)Number(i[1], number)) : throw Wrong(number, "item é nome quantidade")).ToArray();
            return meeting;
        }

        static string[] List(string text) => text.Split(',').Select(t => t.Trim()).Where(t => t.Length > 0).ToArray();
        static float Number(string text, int line) => float.TryParse(text, NumberStyles.Float, CultureInfo.InvariantCulture, out float value) ? value : throw Wrong(line, text + " não é número");
        static FormatException Wrong(int line, string why) => new($"Missoes.txt, linha {line}: {why}");

        static readonly Regex ItemToken = new(@"\{item:(\w+)/(\d+)\}"), IfToken = new(@"\{se ([^;{}]+);([^;{}]*);([^{}]*)\}");

        /// <summary>O texto do diário, com o que depende de uma escolha.</summary>
        public static string FillNote(string note, Func<string, bool> has) => IfToken.Replace(note, m => has(m.Groups[1].Value.Trim()) ? m.Groups[2].Value : m.Groups[3].Value);

        /// <summary>O objetivo com os números de agora.</summary>
        public static string Fill(QuestStep step, Func<string, bool> has, Func<string, int> countOf) =>
            IfToken.Replace(
                ItemToken.Replace(step.Goal.Replace("{feitos}", step.Marks.Count(has).ToString()), m => $"{Math.Min(countOf(m.Groups[1].Value), int.Parse(m.Groups[2].Value))}/{m.Groups[2].Value}"),
                m => has(m.Groups[1].Value.Trim()) ? m.Groups[2].Value : m.Groups[3].Value);
    }
}
