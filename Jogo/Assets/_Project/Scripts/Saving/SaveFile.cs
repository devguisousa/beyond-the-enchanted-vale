using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using EnchantedVale.Relations;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Um jogo salvo e onde ele está.</summary>
    public sealed class SavedGame
    {
        public int Space { get; internal set; }
        /// <summary>Gravado pelo próprio jogo, e não por quem joga.</summary>
        public bool IsAuto { get; internal set; }
        public SaveData Data { get; internal set; }
        public DateTime SavedAt => new DateTime(Data.savedAt, DateTimeKind.Utc).ToLocalTime();
    }

    /// <summary>
    /// Lê e grava os jogos salvos. Cada espaço guarda uma jornada em dois arquivos: o salvo à mão (ou ao dormir) e o
    /// automático, que nunca apaga o outro. Escreve em um arquivo novo antes de trocar, para nunca perder o anterior.
    /// </summary>
    public static class SaveFile
    {
        public const int Spaces = 16;

        /// <summary>Os testes apontam para outra pasta, para não tocar no jogo do jogador.</summary>
        public static string FolderOverride { get; set; }

        static string Folder => FolderOverride ?? Path.Combine(Application.persistentDataPath, "saves");
        // o primeiro espaço usa o nome do tempo em que só havia um jogo salvo
        static string PathOf(int space, bool auto) => Path.Combine(Folder, (space == 1 ? "save" : "save" + space) + (auto ? "_auto" : "") + ".json");
        static string BackupOf(string path) => path + ".bak";
        static string PictureOf(string path) => Path.ChangeExtension(path, ".png");

        /// <param name="picture">Retrato do lugar, em PNG, para a lista de jogos salvos.</param>
        public static bool Write(SaveData data, int space = 1, bool auto = false, byte[] picture = null)
        {
            string path = PathOf(space, auto);
            try
            {
                Directory.CreateDirectory(Folder);
                data.savedAt = DateTime.UtcNow.Ticks;
                var temporary = path + ".tmp";
                File.WriteAllText(temporary, JsonUtility.ToJson(data, true));
                if (File.Exists(path)) File.Replace(temporary, path, BackupOf(path));
                else File.Move(temporary, path);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                Debug.LogWarning("Falha ao salvar: " + e.Message);
                return false;
            }
            // daqui em diante o jogo já está salvo: o que falhar não desfaz isso
            try
            {
                if (picture != null) File.WriteAllBytes(PictureOf(path), picture);
                else File.Delete(PictureOf(path));
                // outra jornada morava aqui, e quem joga já confirmou a troca
                var other = Read(space, !auto);
                if (other != null && other.journey != data.journey) Erase(PathOf(space, !auto));
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                Debug.LogWarning("Jogo salvo, mas sem retrato ou com sobra do anterior: " + e.Message);
            }
            return true;
        }

        /// <summary>Nulo se não há jogo salvo. Se o arquivo estiver danificado, tenta a cópia anterior.</summary>
        public static SaveData Read(int space = 1, bool auto = false) => TryRead(PathOf(space, auto)) ?? TryRead(BackupOf(PathOf(space, auto)));

        /// <summary>O que há em um espaço, do mais novo para o mais antigo.</summary>
        public static IReadOnlyList<SavedGame> In(int space) =>
            new[] { false, true }.Select(auto => new SavedGame { Space = space, IsAuto = auto, Data = Read(space, auto) })
                .Where(s => s.Data != null).OrderByDescending(s => s.Data.savedAt).ToArray();

        /// <summary>O último jogo salvo entre todos, ou nulo.</summary>
        public static SavedGame Latest() => Enumerable.Range(1, Spaces).SelectMany(In).OrderByDescending(s => s.Data.savedAt).FirstOrDefault();

        /// <summary>Há arquivos no espaço, mesmo que não dê para ler.</summary>
        public static bool IsTaken(int space) => new[] { false, true }.Any(auto => File.Exists(PathOf(space, auto)) || File.Exists(BackupOf(PathOf(space, auto))));

        /// <summary>O primeiro espaço livre, ou zero se todos estão ocupados.</summary>
        public static int FirstFree() => Enumerable.Range(1, Spaces).FirstOrDefault(s => !IsTaken(s));

        /// <summary>O retrato em PNG, ou nulo em jogos salvos antes dos retratos.</summary>
        public static byte[] ReadPicture(SavedGame saved)
        {
            try
            {
                string path = PictureOf(PathOf(saved.Space, saved.IsAuto));
                return File.Exists(path) ? File.ReadAllBytes(path) : null;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                return null;
            }
        }

        public static bool Delete(int space)
        {
            try
            {
                Erase(PathOf(space, false));
                Erase(PathOf(space, true));
                return true;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                Debug.LogWarning("Falha ao apagar: " + e.Message);
                return false;
            }
        }

        static void Erase(string path)
        {
            if (!Directory.Exists(Folder)) return;
            foreach (var file in new[] { path, BackupOf(path), PictureOf(path) }) File.Delete(file);
        }

        static readonly (int version, string[] items)[] GearByVersion =
        {
            (5, new[] { "old_sword", "wooden_shield", "old_staff" }),
            (6, new[] { "twin_daggers", "hunting_spear", "war_hammer", "yew_bow", "iron_crossbow", "throwing_knives", "ember_grimoire", "tide_grimoire" }),
        };

        static SaveData Upgrade(SaveData data)
        {
            // a contagem das relações mudou nas versões 2 e 3
            for (int i = 0; i < data.relations.Length; i++)
                data.relations[i].points = Relationships.UpgradeTrust(data.relations[i].points, data.version);
            // as versões 4 a 6 trouxeram o combate, a magia e as outras armas: quem já jogava recebe o que falta
            foreach (var (version, items) in GearByVersion)
                foreach (var id in items.Where(id => data.version < version && data.inventory.Concat(data.chest).All(s => s.item != id)))
                {
                    int free = Array.FindIndex(data.inventory, s => string.IsNullOrEmpty(s.item));
                    if (free >= 0) data.inventory[free] = new SaveData.Slot { item = id, count = 1 };
                    else data.owed = data.owed.Append(id).ToArray();
                }
            // antes dos espaços só havia uma jornada
            if (string.IsNullOrEmpty(data.journey)) data.journey = SaveData.FirstJourney;
            data.version = SaveData.CurrentVersion;
            return data;
        }

        static SaveData TryRead(string path)
        {
            try
            {
                if (!File.Exists(path)) return null;
                var data = JsonUtility.FromJson<SaveData>(File.ReadAllText(path));
                if (data == null || data.version is <= 0 or > SaveData.CurrentVersion) return null;
                if (data.savedAt <= 0) data.savedAt = File.GetLastWriteTimeUtc(path).Ticks;
                return Upgrade(data);
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException or ArgumentException)
            {
                Debug.LogWarning($"Jogo salvo ilegível em {Path.GetFileName(path)}: {e.Message}");
                return null;
            }
        }
    }
}
