using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

namespace EnchantedVale.Settings
{
    /// <summary>O que o jogador faz por tecla. Andar, correr e interagir são fixos.</summary>
    public enum Command { Strike, Guard, Spell, Dodge, Special, Eat, Gift, Bag, Map, Gesture, Light }

    /// <summary>Que tecla faz o quê. As trocas valem para todos os jogos salvos.</summary>
    public static class KeyMap
    {
        static readonly Dictionary<Command, Key> Standard = new()
        {
            [Command.Strike] = Key.J, [Command.Guard] = Key.K, [Command.Spell] = Key.Q, [Command.Dodge] = Key.Space,
            [Command.Special] = Key.R, [Command.Eat] = Key.F, [Command.Gift] = Key.G, [Command.Bag] = Key.Tab, [Command.Map] = Key.M, [Command.Gesture] = Key.C, [Command.Light] = Key.V,
        };

        // andar, correr, interagir, pausa e os números da barra
        static readonly HashSet<Key> Reserved = new()
        {
            Key.W, Key.A, Key.S, Key.D, Key.UpArrow, Key.DownArrow, Key.LeftArrow, Key.RightArrow, Key.LeftShift, Key.RightShift, Key.E, Key.Enter, Key.Escape,
            Key.Digit1, Key.Digit2, Key.Digit3, Key.Digit4, Key.Digit5, Key.Digit6, Key.Digit7, Key.Digit8,
        };

        static Dictionary<Command, Key> keys;

        /// <summary>Alguma tecla mudou.</summary>
        public static event Action Changed;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Clear()
        {
            keys = null;
            Changed = null;
        }

        public static void Forget() => keys = null;

        static string Slot(Command command) => "keys." + command;

        static Dictionary<Command, Key> Keys => keys ??= Standard.ToDictionary(p => p.Key, p => GameSettings.IsDetached ? p.Value : (Key)PlayerPrefs.GetInt(Slot(p.Key), (int)p.Value));

        public static Key Of(Command command) => Keys[command];
        public static bool Pressed(Command command) => Keyboard.current != null && Keyboard.current[Of(command)].wasPressedThisFrame;
        public static bool Held(Command command) => Keyboard.current != null && Keyboard.current[Of(command)].isPressed;

        /// <summary>Troca a tecla. Se outra ação já a usava, as duas trocam entre si. Falso: tecla reservada.</summary>
        public static bool Assign(Command command, Key key)
        {
            if (key == Key.None || Reserved.Contains(key)) return false;
            foreach (var other in Standard.Keys)
                if (other != command && Of(other) == key) Store(other, Of(command));
            Store(command, key);
            PlayerPrefs.Save();
            Changed?.Invoke();
            return true;
        }

        public static void Reset()
        {
            foreach (var (command, key) in Standard) Store(command, key);
            PlayerPrefs.Save();
            Changed?.Invoke();
        }

        static void Store(Command command, Key key)
        {
            Keys[command] = key;
            if (!GameSettings.IsDetached) PlayerPrefs.SetInt(Slot(command), (int)key);
        }

        /// <summary>O nome que cabe na dica da tela.</summary>
        public static string NameOf(Command command) => Of(command) switch
        {
            Key.Space => "Espaço", Key.LeftCtrl or Key.RightCtrl => "Ctrl", Key.LeftAlt or Key.RightAlt => "Alt", Key.CapsLock => "Caps", Key.Backspace => "Apagar",
            var key => Keyboard.current != null && Keyboard.current[key].displayName is { Length: > 0 and <= 8 } name ? name.ToUpper() : key.ToString(),
        };
    }
}
