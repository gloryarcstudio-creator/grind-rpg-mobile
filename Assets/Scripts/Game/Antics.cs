using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Что видно и слышно, когда враг или житель занят своим делом (клипы Own: зверям их делает art/paces.py, двуногим art/idlers.py, жителям art/manners.py).</summary>
    public enum Antic { None, Howl, Dig, Scrape, Shake, Embers, Drop, Hone, Edge, Bang, Drum, Rattle, Snap, Mist, Cackle, Spade, Iron, Breath }

    /// <summary>
    /// Повадки врагов на отдыхе. Волк садится и воет, а стая рядом подхватывает; кабан пашет землю рылом; баран роет её копытом;
    /// овца и пёс отряхиваются; козёл и медведь тяжело опускаются с задних лап.
    /// Разбойник точит топор, мясник правит тесак о крюк, культист сводит серпы, налётчик бьёт в щит, йети колотит себя в грудь, у скелета прокручивается череп,
    /// джинн щёлкает пальцами, призрак кружится, гиена под седлом хохочет.
    /// Могильщик копает, кузнец сдувает искры с заготовки, следопыт дышит на замёрзшие руки.
    /// </summary>
    public partial class GameRoot
    {
        const float HowlFar = 14f, HowlRest = 8f;
        float howlIn;

        static bool Past(float was, float now, float at) { return was < at && now >= at; }

        void Antics(Actor a, V2 at, V2 dir, float dt)
        {
            float now = a.Whim, was = a.WhimWas;
            a.WhimWas = now;
            if (now < 0 || was < 0 || a.Look.Own == Antic.None) return;
            float far = V2.Dist(at, world.Pos);
            switch (a.Look.Own)
            {
                case Antic.Howl:
                    if (!Past(was, now, 0.3f) || far > HowlFar) return;
                    if (howlIn <= 0) { howlIn = HowlRest; Chorus(a); }
                    sfx.Play("howl", at, a.Tall > 1f ? 0.94f : 1.5f, 0.42f * (1 - far / HowlFar));
                    break;
                case Antic.Dig:
                    for (int i = 0; i < 3; i++)
                        if (Past(was, now, 0.31f + i * 0.25f))
                        {
                            V2 nose = Under(a.HeadAt) + dir * (a.Tall * 0.35f);
                            fx.Burst(Gfx.W(nose, 0.12f), DustColor(nose), 4, 1.5f, 0.09f);
                            fx.Dust(Gfx.W(nose, 0.05f), DustColor(nose), 3, 0.8f, 0.42f);
                        }
                    break;
                case Antic.Scrape:
                    for (int i = 0; i < 3; i++)
                        if (Past(was, now, 0.30f + i * 0.207f))
                        {
                            V2 hoof = at + dir * (a.Tall * 0.12f);
                            fx.Dust(Gfx.W(hoof, 0.05f), DustColor(hoof), 4, 1.1f, 0.45f);
                        }
                    break;
                case Antic.Shake:
                case Antic.Embers:
                    if (now < 0.22f || now > 0.74f || Mathf.FloorToInt(was * 22) == Mathf.FloorToInt(now * 22)) return;
                    if (a.Look.Own == Antic.Embers) fx.Rise(Gfx.W(at, a.Tall * 0.55f), Cinder, 2, a.Width * 0.45f);
                    else fx.Dust(Gfx.W(at, a.Tall * 0.55f), Wool, 1, 1.2f, 0.22f);
                    break;
                case Antic.Drop:
                    if (!Past(was, now, a.Look.Lands)) return;
                    fx.Dust(Gfx.W(at + dir * (a.Width * 0.3f), 0.05f), DustColor(at), a.Tall > 2 ? 9 : 4, a.Tall > 2 ? 1.8f : 0.9f, a.Tall > 2 ? 0.8f : 0.4f);
                    if (a.Tall > 2 && far < HowlFar) sfx.Play("thud", at, 0.7f, 0.5f * (1 - far / HowlFar));
                    break;
                case Antic.Hone:
                case Antic.Edge:
                    if (!Beat(a.Look.Own == Antic.Hone ? Honed : Edged, was, now)) return;
                    fx.Burst(a.Edge(0.75f), Sparks, 4, 1.6f, 0.06f);
                    Hum("tink", at, 1.3f + Random.value * 0.2f, 0.2f, far);
                    break;
                case Antic.Bang:
                    if (!Beat(Banged, was, now)) return;
                    fx.Burst(a.Edge(0.9f), Sparks, 4, 1.8f, 0.07f);
                    Hum("block", at, 0.9f, 0.34f, far);
                    break;
                case Antic.Drum:
                    if (Beat(Drummed, was, now)) Hum("thud", at, a.Tall > 2.6f ? 0.9f : 1.2f, 0.3f, far);
                    break;
                case Antic.Rattle:
                    if (Past(was, now, 0.28f)) Hum("rattle", at, 1.25f, 0.3f, far);
                    if (Past(was, now, 0.61f)) Hum("click", at, 0.8f, 0.3f, far);
                    break;
                case Antic.Snap:
                    if (!Past(was, now, 0.425f)) return;
                    fx.Burst(a.HeadAt + a.Go.transform.rotation * new Vector3(-a.Width * 0.7f, 0, 0), Spice, 9, 1.7f, 0.1f);
                    Hum("click", at, 1.3f, 0.35f, far);
                    break;
                case Antic.Cackle:
                    if (Past(was, now, 0.14f)) Hum("cackle", at, 1, 0.5f, far);
                    break;
                case Antic.Spade:
                    if (Past(was, now, 0.255f)) { V2 cut = at + dir * 0.8f; fx.Dust(Gfx.W(cut, 0.05f), DustColor(cut), 4, 0.8f, 0.34f); Hum("dig", at, 1.15f, 0.3f, far); }
                    if (Past(was, now, 0.55f))
                    {
                        V2 heap = at + dir * 0.75f + new V2(-dir.y, dir.x) * 0.75f; // бросает влево от себя
                        fx.Burst(Gfx.W(heap, 0.6f), DustColor(heap), 7, 1.5f, 0.1f);
                        fx.Dust(Gfx.W(heap, 0.1f), DustColor(heap), 4, 0.9f, 0.4f);
                    }
                    break;
                case Antic.Iron:
                    if (now < 0.64f || now > 0.80f || Mathf.FloorToInt(was * 60) == Mathf.FloorToInt(now * 60)) return; // дует на заготовку, искры летят от него
                    fx.Burst(Gfx.W(at + dir * 0.68f, 1.72f), Sparks, 2, 1.7f, 0.055f);
                    if (Past(was, now, 0.66f)) Hum("spark", at, 1.2f, 0.14f, far);
                    break;
                case Antic.Breath:
                    if (now < 0.16f || now > 0.86f || Mathf.FloorToInt(was * 9) == Mathf.FloorToInt(now * 9)) return;
                    fx.Dust(Gfx.W(at + dir * 0.3f, 1.5f), Veil, 1, 0.5f, 0.2f);
                    break;
                case Antic.Mist:
                    if (now < 0.15f || now > 0.8f || Mathf.FloorToInt(was * 14) == Mathf.FloorToInt(now * 14)) return;
                    fx.Dust(Gfx.W(at, 0.25f), Veil, 1, 1.3f, 0.4f);
                    break;
            }
        }
        // Доли клипа, в которые бьёт камень, щит или кулак
        static readonly float[] Honed = { 0.19f, 0.317f, 0.443f, 0.569f }, Edged = { 0.30f, 0.53f, 0.76f }, Banged = { 0.185f, 0.344f, 0.504f },
            Drummed = { 0.2f, 0.257f, 0.314f, 0.371f, 0.428f, 0.486f, 0.543f, 0.6f };
        static bool Beat(float[] at, float was, float now) { foreach (float t in at) if (Past(was, now, t)) return true; return false; }
        /// <summary>Чем ближе отряд, тем громче.</summary>
        void Hum(string name, V2 at, float pitch, float loud, float far) { if (far < HowlFar) sfx.Play(name, at, pitch, loud * (1 - far / HowlFar)); }

        static readonly Color Cinder = new Color(1f, 0.55f, 0.18f, 1), Wool = new Color(1f, 0.99f, 0.95f, 1),
            Sparks = new Color(1f, 0.85f, 0.45f, 1), Spice = new Color(1f, 0.78f, 0.36f, 1), Veil = new Color(0.8f, 0.96f, 1f, 1);
        static V2 Under(Vector3 p) { return new V2(p.x, p.z); }

        /// <summary>Стая подхватывает: соседи того же вида садятся и воют чуть позже.</summary>
        void Chorus(Actor first)
        {
            Vector3 here = first.Go.transform.position;
            foreach (Actor a in enemies)
                if (a != null && a != first && a.Look.Own == Antic.Howl && a.Go.activeSelf && (a.Go.transform.position - here).sqrMagnitude < 81) a.Join(0.25f + Random.value * 0.9f);
        }
    }
}
