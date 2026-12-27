using System;
using System.IO;
using System.Linq;
using EnchantedVale.Combat;
using EnchantedVale.Player;
using EnchantedVale.Sound;
using EnchantedVale.World;
using UnityEditor;
using UnityEngine;

namespace EnchantedVale.EditorTools
{
    /// <summary>Som: efeitos, músicas e o que se ouve em cada lugar. Os arquivos saem de Arte/som/preparar.py.</summary>
    public static partial class ValleyRoadBuilder
    {
        const string SfxFolder = Root + "/Audio/Sfx", MusicFolder = Root + "/Audio/Music";
        const string VolumesPath = Root + "/Editor/ValleyRoad/music_volumes.json";
        // faixa do rio dentro do vilarejo, em tiles a partir do alto
        const float RiverTop = 4f, RiverBottom = 16f;

        [Serializable] class MusicVolumes { public float tema, vale, vila, noite, interior, caverna, ruina, combate, gotas; }

        static MusicVolumes volumes;

        /// <summary>No menu, sem herói, toca só o tema.</summary>
        static void BuildSound(PlayerController hero, GameTime time)
        {
            volumes = JsonUtility.FromJson<MusicVolumes>(File.ReadAllText(VolumesPath));
            var go = new GameObject("Sound");
            var player = go.AddComponent<SoundPlayer>();
            SetReferences(player, ("library", Sounds()));
            if (hero != null) SetReferences(player, ("listener", hero.transform));

            var director = go.AddComponent<MusicDirector>();
            if (hero != null) SetReferences(director, ("hero", hero.GetComponent<HeroCombat>()), ("time", time));
            var data = new SerializedObject(director);
            SetTrack(data.FindProperty("fallback"), "tema", volumes.tema);
            SetTrack(data.FindProperty("fight"), "combate", volumes.combate);
            var zones = hero == null ? Array.Empty<Zone>() : Zones();
            var list = data.FindProperty("zones");
            list.arraySize = zones.Length;
            for (int i = 0; i < zones.Length; i++) SetZone(list.GetArrayElementAtIndex(i), zones[i]);
            data.ApplyModifiedPropertiesWithoutUndo();
        }

        struct Zone { public string Name, Day, Night, AmbienceByDay, AmbienceByNight; public Rect Area; public bool Hard; }

        static Zone[] Zones()
        {
            var valley = LoadLayout(LayoutPath);
            var village = LoadLayout(VillageLayoutPath);
            Vector2 villageSize = new Vector2(village.width, village.height) / Ppu;
            var caves = LoadCaves().Select(c => new Zone { Name = c.name, Area = AreaOf(c), Day = c.name == "gruta" ? "caverna" : "ruina", AmbienceByDay = "gotas", Hard = true });
            var rooms = LoadRooms().Select(r => new Zone { Name = r.name, Area = new Rect(RoomPlaces[r.name], new Vector2(r.width, r.height) / Ppu), Day = "interior", Hard = true });
            return caves.Concat(rooms).Concat(new[]
            {
                new Zone { Name = "casa", Area = new Rect(RoomOrigin, RoomSize / Ppu), Day = "interior", Hard = true },
                new Zone { Name = "rio", Area = new Rect(VillageOrigin.x, VillageOrigin.y + villageSize.y - RiverBottom, villageSize.x, RiverBottom - RiverTop), Day = "vila", Night = "noite", AmbienceByDay = "River_1" },
                new Zone { Name = "vila", Area = new Rect(VillageOrigin, villageSize), Day = "vila", Night = "noite", AmbienceByDay = "Birds_1", AmbienceByNight = "Night_1" },
                new Zone { Name = "vale", Area = new Rect(0f, 0f, valley.width / Ppu, valley.height / Ppu), Day = "vale", Night = "noite", AmbienceByDay = "Birds_1", AmbienceByNight = "Night_1" },
            }).ToArray();
        }

        static void SetZone(SerializedProperty target, Zone zone)
        {
            target.FindPropertyRelative("name").stringValue = zone.Name;
            target.FindPropertyRelative("area").rectValue = zone.Area;
            target.FindPropertyRelative("hardFloor").boolValue = zone.Hard;
            SetTrack(target.FindPropertyRelative("day"), zone.Day, VolumeOf(zone.Day));
            SetTrack(target.FindPropertyRelative("night"), zone.Night, VolumeOf(zone.Night));
            SetTrack(target.FindPropertyRelative("ambienceByDay"), zone.AmbienceByDay, VolumeOf(zone.AmbienceByDay));
            SetTrack(target.FindPropertyRelative("ambienceByNight"), zone.AmbienceByNight, VolumeOf(zone.AmbienceByNight));
        }

        static float VolumeOf(string track) => track switch
        {
            "vale" => volumes.vale, "vila" => volumes.vila, "noite" => volumes.noite, "interior" => volumes.interior, "caverna" => volumes.caverna,
            "ruina" => volumes.ruina, "gotas" => volumes.gotas * 0.5f, "River_1" => 0.5f, "Birds_1" => 0.35f, "Night_1" => 0.4f, _ => 0f
        };

        static void SetTrack(SerializedProperty track, string name, float volume)
        {
            track.FindPropertyRelative("clip").objectReferenceValue = string.IsNullOrEmpty(name) ? null : Clip(name);
            track.FindPropertyRelative("volume").floatValue = volume;
        }

        static AudioClip Clip(string name)
        {
            string music = $"{MusicFolder}/{name}.ogg";
            return File.Exists(music) ? LoadAudio(music, streams: true) : LoadAudio($"{SfxFolder}/{name}.wav", streams: false);
        }

        /// <summary>Música longa toca direto do disco; efeito curto fica pronto na memória.</summary>
        static AudioClip LoadAudio(string path, bool streams)
        {
            var importer = (AudioImporter)AssetImporter.GetAtPath(path);
            var settings = importer.defaultSampleSettings;
            var wanted = streams ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad;
            if (settings.loadType != wanted || settings.compressionFormat != AudioCompressionFormat.Vorbis)
            {
                settings.loadType = wanted;
                settings.compressionFormat = AudioCompressionFormat.Vorbis;
                settings.quality = 0.6f;
                importer.defaultSampleSettings = settings;
                importer.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<AudioClip>(path);
        }

        static SoundLibrary Sounds()
        {
            var library = LoadOrCreate<SoundLibrary>(Root + "/ScriptableObjects/Sounds.asset");
            var data = new SerializedObject(library);
            var ids = ((Sfx[])Enum.GetValues(typeof(Sfx))).Where(s => s != Sfx.None).ToArray();
            var list = data.FindProperty("entries");
            list.arraySize = ids.Length;
            for (int i = 0; i < ids.Length; i++)
            {
                var files = Directory.GetFiles(SfxFolder, ids[i] + "_*.wav").Select(f => f.Replace('\\', '/')).OrderBy(f => f, StringComparer.Ordinal).ToArray();
                if (files.Length == 0) Debug.LogError("[Vale] Sem arquivo de som para " + ids[i]);
                list.GetArrayElementAtIndex(i).FindPropertyRelative("id").enumValueIndex = (int)ids[i];
                SetArray(list.GetArrayElementAtIndex(i).FindPropertyRelative("clips"), files.Select(f => LoadAudio(f, streams: false)).ToArray<UnityEngine.Object>());
            }
            data.ApplyModifiedPropertiesWithoutUndo();
            EditorUtility.SetDirty(library);
            return library;
        }
    }
}
