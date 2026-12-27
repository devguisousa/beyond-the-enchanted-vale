using System;
using System.IO;
using EnchantedVale.Relations;
using UnityEngine;

namespace EnchantedVale.Saving
{
    /// <summary>Lê e grava o jogo salvo. Escreve em um arquivo novo antes de trocar, para nunca perder o anterior.</summary>
    public static class SaveFile
    {
        const string FileName = "save.json";

        /// <summary>Os testes apontam para outra pasta, para não tocar no jogo do jogador.</summary>
        public static string FolderOverride { get; set; }

        static string Folder => FolderOverride ?? Path.Combine(Application.persistentDataPath, "saves");
        static string FilePath => Path.Combine(Folder, FileName);
        static string BackupPath => FilePath + ".bak";

        public static bool Write(SaveData data)
        {
            try
            {
                Directory.CreateDirectory(Folder);
                var temporary = FilePath + ".tmp";
                File.WriteAllText(temporary, JsonUtility.ToJson(data, true));
                if (File.Exists(FilePath)) File.Replace(temporary, FilePath, BackupPath);
                else File.Move(temporary, FilePath);
                return true;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException)
            {
                Debug.LogWarning("Falha ao salvar: " + e.Message);
                return false;
            }
        }

        /// <summary>Nulo se não há jogo salvo. Se o arquivo estiver danificado, tenta a cópia anterior.</summary>
        public static SaveData Read() => TryRead(FilePath) ?? TryRead(BackupPath);

        static SaveData Upgrade(SaveData data)
        {
            // a contagem das relações mudou nas versões 2 e 3
            for (int i = 0; i < data.relations.Length; i++)
                data.relations[i].points = Relationships.UpgradeTrust(data.relations[i].points, data.version);
            // a versão 4 trouxe o combate: quem já jogava recebe a espada e o escudo iniciais
            if (data.version < 4)
                foreach (var id in new[] { "old_sword", "wooden_shield" })
                {
                    int free = Array.FindIndex(data.inventory, s => string.IsNullOrEmpty(s.item));
                    if (free >= 0) data.inventory[free] = new SaveData.Slot { item = id, count = 1 };
                }
            data.version = SaveData.CurrentVersion;
            return data;
        }

        static SaveData TryRead(string path)
        {
            try
            {
                if (!File.Exists(path)) return null;
                var data = JsonUtility.FromJson<SaveData>(File.ReadAllText(path));
                return data != null && data.version is > 0 and <= SaveData.CurrentVersion ? Upgrade(data) : null;
            }
            catch (Exception e) when (e is IOException or UnauthorizedAccessException or ArgumentException)
            {
                Debug.LogWarning($"Jogo salvo ilegível em {Path.GetFileName(path)}: {e.Message}");
                return null;
            }
        }
    }
}
