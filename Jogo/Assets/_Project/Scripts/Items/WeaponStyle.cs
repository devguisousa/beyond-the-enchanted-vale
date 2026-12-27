namespace EnchantedVale.Items
{
    /// <summary>Tipo de arma: decide os movimentos do herói. Novos tipos entram no fim, para não embaralhar os dados salvos.</summary>
    public enum WeaponStyle { None, Sword, Daggers, Spear, Hammer, Bow, Crossbow, Knives, Staff, EmberGrimoire, TideGrimoire }

    /// <summary>Do que um golpe é feito. Cada criatura sente uns mais do que outros.</summary>
    public enum DamageKind { Physical, Magic, Fire, Water }
}
