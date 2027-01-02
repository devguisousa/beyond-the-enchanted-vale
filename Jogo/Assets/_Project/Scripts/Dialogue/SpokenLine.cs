using System;

namespace EnchantedVale.Dialogue
{
    /// <summary>Uma fala e a cara de quem fala. No texto, a expressão vem na frente: "[feliz] Até que enfim!"</summary>
    public readonly struct SpokenLine
    {
        static readonly string[] Names = { "neutro", "feliz", "triste", "assustado", "irritado", "surpreso", "pensativo", "desconfiado", "chorando", "emocionado" };

        public readonly Expression Face;
        public readonly string Text;

        public SpokenLine(Expression face, string text)
        {
            Face = face;
            Text = text;
        }

        /// <summary>Sem marca, a expressão é neutra. Colchetes que não são expressão continuam no texto.</summary>
        public static SpokenLine Parse(string raw)
        {
            if (raw.Length > 0 && raw[0] == '[')
            {
                int close = raw.IndexOf(']');
                int face = close < 0 ? -1 : Array.IndexOf(Names, raw[1..close]);
                if (face >= 0) return new SpokenLine((Expression)face, raw[(close + 1)..].TrimStart());
            }
            return new SpokenLine(Expression.Neutral, raw);
        }
    }
}
