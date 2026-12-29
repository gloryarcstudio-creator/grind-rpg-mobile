using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Короткие звуки. Файлы лежат в Resources/Audio/Sfx, у частых звуков по два-три варианта: name_1, name_2, name_3.
    /// Звук слышен с той стороны экрана, где он случился.
    /// </summary>
    public class Sfx
    {
        class Sound { public AudioClip[] Clips; public int Next; public float Last = -1; }

        readonly Dictionary<string, Sound> sounds = new Dictionary<string, Sound>();
        readonly AudioSource[] voices = new AudioSource[14];
        int next;

        /// <summary>Звуки, которые слышны в каждом бою. Их читают заранее, остальные при первом случае.</summary>
        public static readonly string[] Common = { "swing", "bow", "cast", "bite", "spark", "bolt", "hit", "hurt", "crit", "fall", "thud", "clink", "crunch", "squish", "pick", "warn", "slam", "bones", "bone", "rubble", "stone", "boom", "leaf", "ice", "fireball", "disc", "spear", "reap", "musket", "grass", "gravel", "sand", "ash", "chop", "tink", "timber", "luck", "quest", "heal", "dead", "roar", "horn" };

        /// <summary>Где стоит отряд: от этой точки считается сторона.</summary>
        public V2 Ear;
        public float Volume = 1;

        public Sfx(GameObject host)
        {
            for (int i = 0; i < voices.Length; i++) voices[i] = Voice(host);
        }

        public static AudioSource Voice(GameObject host)
        {
            var s = host.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.spatialBlend = 0;
            return s;
        }

        public void Load(string name) { Find(name); }

        Sound Find(string name)
        {
            Sound s;
            if (sounds.TryGetValue(name, out s)) return s;
            var found = new List<AudioClip>();
            var one = Resources.Load<AudioClip>("Audio/Sfx/" + name);
            if (one != null) found.Add(one);
            for (int i = 1; one == null; i++)
            {
                var clip = Resources.Load<AudioClip>("Audio/Sfx/" + name + "_" + i);
                if (clip == null) break;
                found.Add(clip);
            }
            if (found.Count == 0) return null;
            return sounds[name] = new Sound { Clips = found.ToArray() };
        }

        public void Play(string name, float pitch = 1f, float volume = 1f) { Play(name, Ear, pitch, volume); }

        public void Play(string name, V2 at, float pitch = 1f, float volume = 1f)
        {
            if (Volume <= 0) return;
            Sound s = Find(name);
            float now = Time.unscaledTime;
            if (s == null || now - s.Last < 0.05f) return; // один и тот же звук не чаще двадцати раз в секунду
            s.Last = now;
            AudioSource v = voices[next++ % voices.Length];
            v.clip = s.Clips[s.Next++ % s.Clips.Length];
            v.pitch = pitch * (0.95f + Random.value * 0.1f);
            v.volume = Volume * volume;
            v.panStereo = Mathf.Clamp((at.x - Ear.x) / 9f, -0.7f, 0.7f);
            v.Play();
        }
    }
}
