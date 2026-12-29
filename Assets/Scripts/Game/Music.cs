using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Музыка и живой фон. У каждой локации две дорожки одной длины: спокойная и боевая. Они идут вместе,
    /// и в бою вторая становится слышна. У босса своя тема. Все переходы плавные.
    /// Файлы: Resources/Audio/Music/имя.ogg и имя_fight.ogg, фон лежит в Resources/Audio/Ambient.
    /// </summary>
    public class Music
    {
        class Deck { public AudioSource Calm, Fight; public string Song; public float Level; }
        class Bed { public AudioSource Source; public string Name; public float Level; }

        /// <summary>Порядок совпадает с Map.ZoneOf.</summary>
        static readonly string[] Songs = { "forest", "quarry", "snow", "desert", "mountain", "graveyard" };
        const string BossSong = "boss";
        const float Water = 9f, Hearth = 8f; // с какого расстояния слышно

        readonly Deck[] decks = new Deck[2];
        readonly Bed[] zones = new Bed[Songs.Length];
        readonly Bed water, hearth, rain, gale;
        int now;
        string wanted;
        float steady, heat, duck = 1, hush;

        public float Volume = 1, AmbientVolume = 1;

        public Music(GameObject host)
        {
            for (int i = 0; i < decks.Length; i++) decks[i] = new Deck { Calm = Endless(host), Fight = Endless(host) };
            for (int i = 0; i < zones.Length; i++) zones[i] = NewBed(host, Songs[i]);
            water = NewBed(host, "water");
            hearth = NewBed(host, "hearth");
            rain = NewBed(host, "rain");
            gale = NewBed(host, "gale");
        }

        static AudioSource Endless(GameObject host)
        {
            AudioSource s = Sfx.Voice(host);
            s.loop = true;
            s.volume = 0;
            return s;
        }

        static Bed NewBed(GameObject host, string name) { return new Bed { Source = Endless(host), Name = name }; }

        /// <summary>Приглушить музыку, пока звучит победный мотив.</summary>
        public void Hush(float seconds) { hush = Mathf.Max(hush, seconds); }

        public void Tick(float dt, World world, bool windowOpen, float wet, float wind)
        {
            V2 at = world.Pos;
            int zone = Map.ZoneOf(at);
            bool boss = false;
            foreach (var e in world.Enemies) if (e.Def.Boss && e.Alive && e.Angry && V2.Dist(e.Pos, at) < 20) boss = true;

            // Локацию меняем, только когда отряд в ней задержался: у ворот тема не скачет. Тема босса вступает сразу.
            string song = boss ? BossSong : Songs[zone];
            steady = song == wanted ? steady + dt : 0;
            wanted = song;
            if (decks[now].Song != song && (boss || steady > 1.5f || decks[now].Song == null)) Start(song);

            heat = Mathf.MoveTowards(heat, world.InCombat ? 1 : 0, dt / (world.InCombat ? 0.6f : 4f));
            hush -= dt;
            duck = Mathf.MoveTowards(duck, world.Dead ? 0.2f : hush > 0 ? 0.35f : windowOpen ? 0.6f : 1f, dt * 1.6f);
            for (int i = 0; i < decks.Length; i++)
            {
                Deck d = decks[i];
                d.Level = Mathf.MoveTowards(d.Level, i == now ? 1 : 0, dt / 1.4f);
                float v = d.Level * d.Level * duck * Volume;
                d.Calm.volume = v;
                d.Fight.volume = v * heat * 0.9f;
                if (d.Level > 0 || i == now || d.Song == null) continue;
                d.Calm.Stop();
                d.Fight.Stop();
                d.Song = null;
            }

            for (int i = 0; i < zones.Length; i++) Blow(zones[i], i == zone ? 1 : 0, dt);
            Blow(water, zone == 3 ? 1 - Map.Spring.Dist(at) / Water : zone == 0 ? 1 - Map.Lake.Dist(at) / Water : 0, dt);
            float fire = 0;
            for (int i = 0; i < world.Lit.Length; i++) if (world.Lit[i]) fire = Mathf.Max(fire, 1 - V2.Dist(at, world.Map.Hearths[i].Pos) / Hearth);
            Blow(hearth, fire, dt);
            Blow(rain, wet, dt);
            Blow(gale, wind, dt);
        }

        void Start(string song)
        {
            var calm = Resources.Load<AudioClip>("Audio/Music/" + song);
            if (calm == null) return;
            if (decks[now].Song != null) now = 1 - now;
            Deck d = decks[now];
            d.Calm.Stop();
            d.Fight.Stop();
            d.Song = song;
            d.Level = 0;
            // Обе дорожки начинаются в один и тот же миг, иначе барабаны разойдутся с мелодией
            double when = AudioSettings.dspTime + 0.15;
            d.Calm.clip = calm;
            d.Calm.PlayScheduled(when);
            d.Fight.clip = Resources.Load<AudioClip>("Audio/Music/" + song + "_fight");
            if (d.Fight.clip != null) d.Fight.PlayScheduled(when);
        }

        void Blow(Bed b, float level, float dt)
        {
            level = Mathf.Clamp01(level) * AmbientVolume;
            b.Level = Mathf.MoveTowards(b.Level, level, dt * 0.8f);
            if (b.Level > 0 && !b.Source.isPlaying)
            {
                if (b.Source.clip == null) b.Source.clip = Resources.Load<AudioClip>("Audio/Ambient/" + b.Name);
                if (b.Source.clip == null) return;
                b.Source.Play();
            }
            b.Source.volume = b.Level * b.Level;
            if (b.Level <= 0 && b.Source.isPlaying) b.Source.Stop();
        }
    }
}
