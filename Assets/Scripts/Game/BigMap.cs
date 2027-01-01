using System;
using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Лист карты под пальцем: копит, на сколько его протащили, и запоминает короткое нажатие.</summary>
    public class MapPad : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        const float Slip = 12; // палец чуть дрогнул, это ещё нажатие, а не сдвиг

        public Canvas Canvas;
        public bool Held;
        float last, path, pull;
        Vector2? tap;

        public void OnPointerDown(PointerEventData e) { Held = true; last = e.position.y; path = 0; }

        public void OnDrag(PointerEventData e)
        {
            float d = (e.position.y - last) / Canvas.scaleFactor;
            last = e.position.y;
            path += Mathf.Abs(d);
            pull += d;
        }

        public void OnPointerUp(PointerEventData e)
        {
            Held = false;
            if (path < Slip) tap = (e.position - new Vector2(Screen.width, Screen.height) * 0.5f) / Canvas.scaleFactor;
        }

        /// <summary>На сколько лист сдвинули с прошлого раза, в единицах макета.</summary>
        public float Pull() { float d = pull; pull = 0; return d; }

        /// <summary>Куда нажали, считая от середины экрана. Отвечает один раз на каждое нажатие.</summary>
        public Vector2? Tap() { Vector2? t = tap; tap = null; return t; }
    }

    /// <summary>Большая карта: весь мир с метками, карточка места, перенос между очагами и своя метка.</summary>
    public partial class Hud
    {
        /// <summary>Куда игрок сам попросил вести. Стирается, когда отряд дошёл.</summary>
        public V2? Flag;

        const float SheetWide = 628, Metre = SheetWide / Atlas.W, CardTall = 226, Arrived = 3f;
        static readonly string[] ShortLands = { "Лес", "Карьер", "Перевал", "Пески", "Гора", "Погост" };
        static readonly Color DotRed = MeshKit.Hex(0xFF4B3E), Way = MeshKit.Hex(0xFFE9A8);

        /// <summary>Тень поверх снимка земли: значки и слова должны быть ярче травы под ними.</summary>
        static readonly Color Shade = new Color(0.08f, 0.1f, 0.22f, 0.1f);

        /// <summary>Метка на карте. Make собирает карточку, которая появится внизу, если на метку нажать.</summary>
        class Pin
        {
            public V2 At;
            public RectTransform Look;
            /// <summary>Размер значка и на сколько он поднят над точкой.</summary>
            public float Size, Lift;
            /// <summary>Подписанная метка стоит точно на своём месте.</summary>
            public bool Rooted;
            /// <summary>Чьё это имя: нажали на слово, выбрана метка.</summary>
            public Pin Of;
            /// <summary>Половина места, которое занимает сам значок вместе с подложкой.</summary>
            public float Half;
            /// <summary>На сколько метка шире своего значка в каждую сторону: у закрытой земли это целая табличка.</summary>
            public float Broad;
            public bool Beats;
            /// <summary>Что даёт стая под этой меткой, и во сколько раз метка крупнее обычного: см. Shine.</summary>
            public Stat? Gives;
            public float Zoom = 1;
            public Func<Card> Make;
        }

        /// <summary>Строка карточки: значки и короткие слова.</summary>
        struct Fact
        {
            public string[] Icons;
            public string Text;
            public Color Tone;
        }

        class Card
        {
            public string Icon, Title, Words;
            public Color Tint = Color.white;
            public readonly List<Fact> Facts = new List<Fact>();
            /// <summary>Куда вести и к какому очагу переносить. Пусто и -1, если кнопки не нужны.</summary>
            public V2? Goal;
            public int Hearth = -1;
            /// <summary>Чей вид нарисован справа, -1 без вида.</summary>
            public int View = -1;

            public Card Say(string icon, string text) { return Say(icon, text, Color.white); }
            public Card Say(string icon, string text, Color tone) { Facts.Add(new Fact { Icons = new[] { icon }, Text = text, Tone = tone }); return this; }
            public Card Say(List<DamageType> types, string text, Color tone)
            {
                if (types.Count > 0) Facts.Add(new Fact { Icons = types.ConvertAll(Ui.TypeIcon).ToArray(), Text = text, Tone = tone });
                return this;
            }
        }

        readonly List<Pin> pins = new List<Pin>();
        MapPad pad;
        RawImage sheetPicture;
        readonly RawImage[] sheets = new RawImage[Atlas.Sheets];
        Clouds sheetSky;
        RectTransform sheetWay, sheetDots, sheetNames, sheetMarks, cardBox, choice; // слои листа снизу вверх
        Image cardTone;
        /// <summary>Цвет карточки под листом: своей земли.</summary>
        static readonly Color[] landTones = { MeshKit.Hex(0x4E9148), MeshKit.Hex(0x8C7B62), MeshKit.Hex(0x4C8FC4), MeshKit.Hex(0xC08A3E), MeshKit.Hex(0xB4482E), MeshKit.Hex(0x7A58B0) };
        Button[] lands;
        Pin chosen;
        Route atlasRoute;
        /// <summary>Дорожка на земле уже знает, где пройти нельзя.</summary>
        public Route Ways;
        /// <summary>Куда ещё предстоит проложить пунктир.</summary>
        V2? wayTo;
        float sheetTall, sheetY, sheetAt, sheetSpeed, sheetDrawn, sheetAge;
        float? sheetGoal;
        int cardLand;

        // ---------- Окно ----------
        public void OpenMap()
        {
            float tall = Mathf.Clamp(Screen.height / canvas.scaleFactor - 100, 1040, 1420);
            Transform box = Open(Lang.T("Карта"), tall, "map");
            Opened = "map";
            HideToast(); // баннер закрыл бы карточку
            var top = new Vector2(0.5f, 1);

            lands = new Button[Story.Lands.Length];
            for (int i = 0; i < lands.Length; i++)
            {
                int zone = i;
                bool shut = i > world.OpenGates;
                const float step = 105;
                lands[i] = Ui.Btn("land " + i, box, top, new Vector2((i - (lands.Length - 1) * 0.5f) * step, -110), new Vector2(step - 6, 52), Ui.Card, () => { Click(); Choose(null); ShowLandCard(zone); sheetGoal = Middle(zone); });
                Transform face = lands[i].targetGraphic.transform;
                Ui.Label(Lang.T(ShortLands)[i], face, C, new Vector2(0, shut ? -3 : 0), new Vector2(102, 40), 21, shut ? Ui.Cream : Color.white);
                if (shut) Ui.Icn("lock", face, new Vector2(1, 1), new Vector2(-9, -5), 28); // замок на уголке: слово занимает всю кнопку
            }

            sheetTall = tall - 150 - CardTall - 26;
            sheetY = tall * 0.5f - 150 - sheetTall * 0.5f;
            var frame = Ui.Pic("panel", box, C, new Vector2(0, sheetY), new Vector2(SheetWide + 12, sheetTall + 12), Ui.Ink, 3f).transform;
            var size = new Vector2(SheetWide, sheetTall);
            sheetPicture = Minimap.Layer(frame, Map.Atlas.Picture, size);
            sheetPicture.color = Strain.Paper(world.Circle);
            for (int i = 0; i < sheets.Length; i++) { sheets[i] = Minimap.Layer(frame, null, size); sheets[i].color = sheetPicture.color; sheets[i].gameObject.SetActive(false); }
            var shade = Ui.Pic(Ui.Flat, frame, C, Vector2.zero, size, Shade);
            sheetSky = Clouds.Over(frame, Map.Atlas, size, Metre);
            var hit = Ui.Pic("panel", frame, C, Vector2.zero, size, Color.clear);
            hit.raycastTarget = true;
            pad = hit.gameObject.AddComponent<MapPad>();
            pad.Canvas = canvas;
            sheetWay = Ui.Node("way", frame, C, Vector2.zero, size);
            sheetDots = Ui.Node("dots", frame, C, Vector2.zero, size);
            sheetMarks = Ui.Node("marks", frame, C, Vector2.zero, size);
            sheetNames = Ui.Node("names", frame, C, Vector2.zero, size); // слова поверх значков: значок узнаётся и прикрытый, а слово нет

            Ui.Pic("chart", frame, C, Vector2.zero, size + new Vector2(14, 14), Color.white, 1.6f); // рама с тенью поверх всего: облака и метки уходят под неё

            // Кнопки стоят в шапке окна: на самой карте они закрывали бы её угол
            var corner = new Vector2(0, 1);
            var home = Ui.Btn("me", box, corner, new Vector2(46, -44), new Vector2(64, 64), Ui.Card, () => { Click(); Choose(null); sheetGoal = world.Pos.y; });
            Ui.Icn("arrow", home.targetGraphic.transform, C, Vector2.zero, 42);
            V2 goal;
            if (world.QuestPoint(out goal))
            {
                var find = Ui.Btn("find quest", box, corner, new Vector2(120, -44), new Vector2(64, 64), Ui.Card, () => { Click(); foreach (var p in pins) if (p.Beats) Choose(p); });
                Ui.Icn("quest", find.targetGraphic.transform, C, Vector2.zero, 46);
            }

            cardTone = Ui.Lux(box, new Vector2(0.5f, 0), new Vector2(0, CardTall * 0.5f + 12), new Vector2(SheetWide + 12, CardTall), 1.7f);
            cardBox = Ui.Node("card", cardTone.transform, C, Vector2.zero, new Vector2(SheetWide + 12, CardTall));
            sheetAt = Hold(world.Pos.y);
            sheetSpeed = 0;
            sheetAge = 0;
            sheetGoal = null;
            cardLand = -1;
            sought = null;
            Mark();
        }

        static float Middle(int zone) { return zone == 0 ? 12 : zone == 1 ? (Core.Map.Zone2 + Core.Map.Zone3) * 0.5f : zone == 2 ? (Core.Map.Zone3 + Core.Map.Zone4) * 0.5f : zone == 3 ? (Core.Map.Zone4 + Core.Map.Zone5) * 0.5f : zone == 4 ? (Core.Map.Zone5 + Core.Map.Zone6) * 0.5f : (Core.Map.Zone6 + Core.Map.MaxY) * 0.5f; }

        /// <summary>Не даёт листу уехать за край мира.</summary>
        float Hold(float y) { float half = sheetTall / Metre * 0.5f; return Mathf.Clamp(y, Atlas.Y0 + half, Atlas.Y0 + Atlas.H - half); }

        Vector2 OnSheet(V2 p) { return new Vector2((p.x - Atlas.X0 - Atlas.W * 0.5f) * Metre, (p.y - sheetAt) * Metre); }

        void TickMap(float dt, float time)
        {
            if (Flag.HasValue && V2.Dist(Flag.Value, world.Pos) < Arrived) { Flag = null; if (OnSound != null && !world.Dead) OnSound("flag"); }
            if (Opened != "map" || pad == null) return;
            sheetAge += dt;
            float pull = pad.Pull() / Metre;
            if (pad.Held)
            {
                sheetGoal = null;
                sheetAt -= pull;
                if (dt > 0) sheetSpeed = Mathf.Lerp(sheetSpeed, -pull / dt, 0.4f);
            }
            else if (sheetGoal.HasValue)
            {
                float to = Hold(sheetGoal.Value);
                sheetSpeed = 0;
                sheetAt = Mathf.Lerp(sheetAt, to, 1 - Mathf.Exp(-dt * 8));
                if (Mathf.Abs(sheetAt - to) < 0.05f) { sheetAt = to; sheetGoal = null; }
            }
            else
            {
                sheetAt += sheetSpeed * dt - pull; // отпущенный лист ещё немного скользит
                sheetSpeed *= Mathf.Exp(-dt * 4.5f);
            }
            sheetAt = Hold(sheetAt);
            Vector2? tap = pad.Tap();
            if (tap.HasValue) { Click(); Touch(tap.Value - new Vector2(0, sheetY)); }

            int land = Core.Map.ZoneOf(new V2(0, sheetGoal ?? sheetAt));
            if (land != cardLand)
            {
                cardLand = land;
                for (int i = 0; i < lands.Length; i++) Ui.SetFace(lands[i], i == land ? Ui.Blue : Ui.Card);
                if (chosen == null) ShowLandCard(land);
            }
            Pave();
            Lay(time);
        }

        /// <summary>Раскладывает слои и метки. Маски нет, поэтому у края листа метка сама сжимается и исчезает.</summary>
        void Lay(float time)
        {
            float half = sheetTall * 0.5f, grow = Mathf.Clamp01(sheetAge * 5);
            bool moved = Mathf.Abs(sheetAt - sheetDrawn) > 0.001f || sheetAge < 0.4f;
            if (moved)
            {
                sheetDrawn = sheetAt;
                sheetPicture.uvRect = Atlas.Part(Atlas.X0 + Atlas.W * 0.5f, sheetAt, Atlas.W, sheetTall / Metre);
                Sheets();
            }
            sheetSky.Show(new V2(Atlas.X0 + Atlas.W * 0.5f, sheetAt), time);
            foreach (var p in pins)
            {
                if (!moved && !p.Beats && p.Zoom <= 1) continue;
                Vector2 at = OnSheet(p.At) + new Vector2(0, p.Lift);
                float slack = p.Size > 20 ? 14 : 2, room = half - Mathf.Abs(at.y) - p.Size * 0.5f, k = Mathf.Clamp01(room / slack + 1);
                bool on = room > -slack;
                if (p.Look.gameObject.activeSelf != on) p.Look.gameObject.SetActive(on);
                if (!on) continue;
                p.Look.anchoredPosition = at;
                p.Look.localScale = Vector3.one * (k * grow * (p.Beats ? 1.06f + Mathf.Sin(time * 5) * 0.12f : p.Zoom > 1 ? p.Zoom + Mathf.Sin(time * 4) * 0.06f : p.Zoom));
            }
            bool ring = chosen != null && chosen.Look.gameObject.activeSelf;
            choice.gameObject.SetActive(ring);
            if (!ring) return;
            choice.anchoredPosition = chosen.Look.anchoredPosition;
            choice.sizeDelta = Vector2.one * (chosen.Size + 26 + Mathf.Sin(time * 6) * 4);
            choice.localRotation = Quaternion.Euler(0, 0, time * 40);
        }

        /// <summary>Крупный снимок поверх мелкого: из каждого квадрата вырезано ровно то, что попало на лист.</summary>
        void Sheets()
        {
            float half = sheetTall / Metre * 0.5f;
            for (int i = 0; i < sheets.Length; i++)
            {
                float from = Atlas.Y0 + Atlas.SheetTall * i, low = Mathf.Max(from, sheetAt - half), high = Mathf.Min(from + Atlas.SheetTall, sheetAt + half);
                bool on = high > low && Atlas.Sheet(i) != null;
                if (sheets[i].gameObject.activeSelf != on) sheets[i].gameObject.SetActive(on);
                if (!on) continue;
                sheets[i].texture = Atlas.Sheet(i);
                sheets[i].uvRect = new Rect(0, (low - from) / Atlas.SheetTall, 1, (high - low) / Atlas.SheetTall);
                sheets[i].rectTransform.sizeDelta = new Vector2(SheetWide, (high - low) * Metre);
                sheets[i].rectTransform.anchoredPosition = new Vector2(0, ((low + high) * 0.5f - sheetAt) * Metre);
            }
        }

        /// <summary>Нажали на лист: берём ближайшую метку, крупным метка палец прощает больше.</summary>
        void Touch(Vector2 at)
        {
            Pin best = null;
            float near = 1e9f;
            foreach (var p in pins)
            {
                if (p.Make == null || !p.Look.gameObject.activeSelf) continue;
                Vector2 way = p.Look.anchoredPosition - at;
                float d = new Vector2(Mathf.Max(0, Mathf.Abs(way.x) - p.Broad), way.y).magnitude - p.Size * 0.5f;
                if (d < 14 && d < near) { near = d; best = p.Of ?? p; }
            }
            Choose(best);
            if (best == null) ShowLandCard(Core.Map.ZoneOf(new V2(0, sheetAt + at.y / Metre)));
        }

        void Choose(Pin p)
        {
            chosen = p;
            sheetSpeed = 0;
            if (p == null) { ShowLandCard(cardLand < 0 ? world.Land : cardLand); return; }
            float room = sheetTall / Metre * 0.5f - 12;
            if (Mathf.Abs(p.At.y - sheetAt) > room) sheetGoal = p.At.y;
            Show(p.Make());
        }

        static void Clear(Transform t) { for (int i = t.childCount - 1; i >= 0; i--) UnityEngine.Object.Destroy(t.GetChild(i).gameObject); }

        // ---------- Метки ----------
        Pin Put(V2 at, float size, float lift, Func<Card> make, Transform layer = null)
        {
            var p = new Pin { At = at, Size = size, Half = size * 0.5f, Lift = lift, Make = make, Look = Ui.Node("pin", layer != null ? layer : sheetMarks, C, Vector2.zero, new Vector2(size, size)) };
            pins.Add(p);
            if (size > 30 && layer != sheetNames) Ui.Pic("pin_shade", p.Look, C, new Vector2(0, -size * 0.32f), new Vector2(size * 1.5f, size * 0.95f), Color.white); // метка стоит на карте, а не висит
            return p;
        }

        /// <summary>Кружок под значком: дно и железный ободок своего цвета.</summary>
        static void Disc(Transform at, float size, Color rim, Color bed)
        {
            Ui.Icn("pin_bed", at, C, Vector2.zero, size).color = bed;
            Ui.Icn("pin_rim", at, C, Vector2.zero, size).color = rim;
        }

        Image Face(Pin p, string icon, Color tone) { var i = Ui.Icn(icon, p.Look, C, Vector2.zero, p.Size); i.color = tone; return i; }

        static readonly Color Dim = new Color(0.55f, 0.6f, 0.7f, 1), Steel = MeshKit.Hex(0x9AA6C0);

        /// <summary>Горящий очаг показывает сундуки, клетки и хранителей своей локации, даже если до них ещё не дошли.</summary>
        bool Known(V2 at) { return Map.Atlas.Seen(at) || Map.Atlas.HearthIn(Core.Map.ZoneOf(at)); }

        /// <summary>Собирает все метки заново: мир под окном стоит, поэтому хватает одного раза.</summary>
        void Mark()
        {
            Clear(sheetDots);
            Clear(sheetNames);
            Clear(sheetMarks);
            pins.Clear();
            signs.Clear();
            chosen = null;
            choice = Ui.Pic("ring", sheetMarks, C, Vector2.zero, Vector2.zero, Ui.Gold).rectTransform;

            foreach (var e in world.Enemies)
            {
                if (!e.Alive || e.Def.Vip == 0 || e.Bare || !Map.Atlas.Seen(e.Pos)) continue;
                Enemy who = e;
                Face(Put(e.Pos, 13, 0, () => EnemyCard(who), sheetDots), "dot", Ui.Gold);
            }
            int dots = pins.Count;
            for (int i = 1; i < Story.Lands.Length; i++)
            {
                if (i <= world.OpenGates) continue;
                int zone = i;
                Pin pin = Put(world.Map.Gates[i - 1].Mid, 48, 0, () => LandCard(zone));
                string key = Lang.T("Откроется после ") + Content.GateBoss(i).Of;
                float wide = Mathf.Max(290, key.Length * 12.6f);
                pin.Broad = wide * 0.5f;
                Ui.Pic("panel", pin.Look, C, Vector2.zero, new Vector2(wide + 64, 68), new Color(Ui.Ink.r, Ui.Ink.g, Ui.Ink.b, 0.9f), 2f);
                Ui.Icn("lock", pin.Look, C, new Vector2(-wide * 0.5f, 0), 44);
                Ui.Label(Story.Lands[i], pin.Look, C, new Vector2(24, 14), new Vector2(wide, 30), 23, Ui.Gold);
                Ui.Label(key, pin.Look, C, new Vector2(24, -13), new Vector2(wide + 10, 28), 21, Ui.Cream, TextAnchor.MiddleCenter, false);
            }
            foreach (var zone in world.Map.Vips)
            {
                VipZone z = zone;
                if (Map.Atlas.Seen(z.Gate.Mid)) Face(Put(z.Gate.Mid, 38, 0, () => VipCard(z)), "vip", Color.white);
            }
            for (int i = 0; i < world.Caches.Count; i++)
            {
                V2 at = world.Caches[i].Pos;
                if (!world.Caches[i].Open && Known(at)) Face(Put(at, 40, 0, () => HoardCard(at)), "gear_hoard", Color.white);
            }
            foreach (var e in world.Enemies)
            {
                if (e.Bare) continue;
                Enemy who = e;
                if (e.Def.Hero != null && Known(e.Home))
                {
                    bool shut = world.Locked(e);
                    string id = world.HeroOf(e);
                    Pin p = Put(e.Home, e.Def.Static ? 58 : 42, 0, () => CageCard(who)); // сам пленник крупнее тех, кто даёт его копию
                    p.Half = e.Def.Static ? 29 : 23;
                    Face(p, "face_" + id, shut || !e.Alive ? Dim : Color.white);
                    if (shut) Ui.Icn("lock", p.Look, new Vector2(1, 0), new Vector2(-6, 8), 24);
                }
                else if (world.HoldsGem(e) && Known(e.Home)) Face(Put(e.Home, 38, 0, () => GuardCard(who)), "gem_" + (e.Def.Gem - 1), Color.white);
                else if (e.Wanted && e.Alive) Face(Put(e.Pos, 44, 0, () => EnemyCard(who)), "wanted", Color.white); // приметы развешаны по всей земле, туман не помеха
                else if (e.Haunted && e.Alive && Known(e.Home) && !(InHerd(e) && Map.Atlas.Seen(e.Home))) Face(Put(e.Home, 34, 0, () => EnemyCard(who)), "soul", Color.white);
                else if (e.Def.Boss)
                {
                    bool beaten = world.BeatenNow(e.Def.Id) > 0;
                    Pin p = Put(e.Home, 60, 0, () => BossCard(who));
                    p.Half = 36;
                    Disc(p.Look, 74, beaten ? Steel : Ui.Gold, Ui.Panel);
                    Ui.Icn("lord_" + e.Def.Id, p.Look, C, Vector2.zero, 62).color = beaten ? Dim : Color.white; // круглый портрет: см. art/foes.py
                    if (beaten) Ui.Icn("check", p.Look, new Vector2(1, 0), new Vector2(-6, 8), 28);
                    Under(p, e.Def.Name, beaten ? Ui.Cream : MeshKit.Hex(0xFFD3C8), 1);
                }
            }
            for (int i = 0; i < world.Map.Dens.Count; i++)
            {
                int n = i;
                Den d = world.Map.Dens[i];
                if (!Known(d.Banner)) continue;
                bool down = world.DenBroken(i);
                Pin p = Put(d.Banner, 46, 0, () => DenCard(n));
                Face(p, "den", down ? Dim : Color.white);
                if (down) Ui.Icn("check", p.Look, new Vector2(1, 0), new Vector2(-6, 8), 26);
                Under(p, d.Def.Name, down ? Ui.Cream : MeshKit.Hex(0xFFD3C8), 3);
            }
            for (int i = 0; i < Content.Shrines.Length; i++)
            {
                int n = i;
                if (!Known(Content.Shrines[i].At)) continue;
                Pin p = Put(Content.Shrines[i].At, 46, 0, () => ShrineCard(n));
                Face(p, Sights.Sign(i), world.ShrineReady(i) ? Color.white : Dim);
            }
            foreach (var board in world.Map.Boards)
            {
                Board b = board;
                if (world.RaidLand == b.Land) Face(Put(b.At, 52, 18, () => BoardCard(b)), "raid", Color.white);
                else if (Known(b.At)) Face(Put(b.At, 44, 0, () => BoardCard(b)), "board", world.OrdersLeft(b.Land) > 0 ? Color.white : Dim);
            }
            Face(Put(world.Map.SoulTree, 46, 0, TreeCard), "tree", world.TreeAwake ? Color.white : Dim);
            Pin spire = Put(Core.Map.Tower, 54, 0, TowerCard);
            Face(spire, "tower", world.TowerOpen ? Color.white : Dim);
            Under(spire, Lang.T("Башня боссов"), world.TowerOpen ? MeshKit.Hex(0xFFE0A0) : Ui.Cream, 2);
            if (Known(world.Map.Altar)) Face(Put(world.Map.Altar, 42, 0, AltarCard), "star", world.AltarLit ? Color.white : Dim);
            if (Known(world.Map.Portal)) Face(Put(world.Map.Portal, 46, 0, PortalCard), "portal", world.Won ? Color.white : Dim);
            for (int i = 0; i < world.Map.Hearths.Count; i++)
            {
                int n = i;
                V2 at = world.Map.Hearths[i].Pos;
                if (Core.Map.ZoneOf(at) > world.OpenGates && !world.Lit[i]) continue;
                Pin p = Put(at, 50, 0, () => HearthCard(n));
                p.Half = 29;
                if (world.Lit[i]) Ui.Icn("glow", p.Look, C, Vector2.zero, 128).color = new Color(1f, 0.62f, 0.2f, 0.75f);
                Disc(p.Look, 60, world.Lit[i] ? Ui.Gold : Steel, world.Lit[i] ? MeshKit.Hex(0x7A3A22) : Ui.Card);
                Ui.Icn("fire", p.Look, C, new Vector2(0, 1), 40).color = world.Lit[i] ? Color.white : Dim;
                Under(p, world.Map.Hearths[i].Name, world.Lit[i] ? MeshKit.Hex(0xFFD08A) : Ui.Cream, 0);
            }

            Loosen(dots);
            foreach (var p in pins) if (p.Broad > 0) p.Look.SetAsLastSibling(); // табличка закрытой земли важнее того, что за воротами
            V2 goal;
            bool asked = world.QuestPoint(out goal);
            if (asked) { Pin p = Put(goal, 46, 34, QuestCard); p.Beats = true; Face(p, world.Waiting != null && !world.GemsReady ? "ask" : "quest", Color.white); }
            if (Flag.HasValue) { Pin p = Put(Flag.Value, 48, 20, FlagCard); Face(p, "flag", Color.white); goal = Flag.Value; }
            // У самого очага указатель встаёт над ним, иначе закрыл бы место, куда переносятся
            bool warm = world.Map.Hearths.Exists(h => V2.Dist(h.Pos, world.Pos) < 5);
            Pin me = Put(world.Pos, 40, warm ? 46 : 0, null);
            me.Half = 32;
            var beak = Ui.Icn("pin_me", me.Look, C, Vector2.zero, 76);
            Ui.Icn("face_" + world.Party[0].Hero.Id, me.Look, C, Vector2.zero, 41);
            beak.rectTransform.localRotation = Quaternion.Euler(0, 0, -Mathf.Atan2(world.Party[0].Dir.x, world.Party[0].Dir.y) * Mathf.Rad2Deg);

            Names(dots);
            Chips(dots);
            Places(dots);
            Write();
            Shine();
            Trace(asked || Flag.HasValue, goal);
            sheetDrawn = -999;
        }

        /// <summary>Пунктир от отряда до цели, по которому можно пройти.</summary>
        void Trace(bool on, V2 goal)
        {
            Clear(sheetWay);
            wayTo = null;
            if (!on) return;
            if (atlasRoute == null) atlasRoute = new Route(world.Map, Ways);
            wayTo = goal;
            Pave();
        }

        /// <summary>Дорога через весь мир ищется несколько кадров подряд: карта открывается сразу, пунктир ложится чуть позже.</summary>
        void Pave()
        {
            const int budget = 1500; // клеток поля за кадр
            if (!wayTo.HasValue || !world.Aim(atlasRoute, wayTo.Value, budget)) return;
            wayTo = null;
            sheetDrawn = -999;
            var way = new V2[160];
            int n = atlasRoute.Trace(world.Pos, way, 1.7f, 400);
            for (int i = 1; i < n - 1; i++)
            {
                var p = new Pin { At = way[i], Size = 11, Look = Ui.Node("step", sheetWay, C, Vector2.zero, new Vector2(11, 11)) };
                Ui.Icn("dot", p.Look, C, Vector2.zero, 11).color = Way;
                pins.Add(p);
            }
        }

        // ---------- Карточки ----------
        Enemy BossAt(Place p) { foreach (var e in world.Enemies) if (e.Def.Boss && !e.Bare && V2.Dist(e.Home, p.Def.At) < 3) return e; return null; }

        /// <summary>Какие характеристики дают враги этого места: по одному врагу на каждую.</summary>
        List<Enemy> Gains(Place p)
        {
            var found = new List<Enemy>();
            foreach (var e in world.Enemies)
            {
                if (e.Def.Hero != null || e.Def.Boss || e.Def.Rooted || e.Def.Gem > 0 || e.Def.Vip > 0 || V2.Dist(e.Home, p.Def.At) > p.Def.R || e.Bare) continue;
                if (found.Count < 3 && !found.Exists(o => o.Gives == e.Gives)) found.Add(e);
            }
            return found;
        }

        /// <summary>Чем враг бьёт и какой удар его берёт лучше или хуже.</summary>
        static void Fight(Card c, EnemyDef e)
        {
            if (e.Damage > 0) c.Say(Ui.TypeIcon(e.Hits), Lang.T("Его удар"), MeshKit.Hex(0xFFA79A));
            var weak = new List<DamageType>();
            var tough = new List<DamageType>();
            for (int t = 0; t < 3; t++) { float k = e.Versus((DamageType)t); if (k > 1.05f) weak.Add((DamageType)t); else if (k < 0.95f) tough.Add((DamageType)t); }
            if (weak.Count > 0) c.Say(weak, Lang.T("Слабость"), Ui.Green);
            else c.Say(tough, Lang.T("Почти не берёт"), Ui.Cream);
        }

        Card LandCard(int zone)
        {
            var c = new Card { Title = Story.Lands[zone] };
            if (zone > world.OpenGates) return c.Say("lock", Lang.T("Откроется после ") + Content.GateBoss(zone).Of, Ui.Gold);
            int lit = 0, fires = 0, open = 0, chests = 0, gems = 0, guards = 0, stand = 0, grown = 0;
            for (int i = 0; i < world.Lit.Length; i++) if (Core.Map.ZoneOf(world.Map.Hearths[i].Pos) == zone) { fires++; if (world.Lit[i]) lit++; }
            foreach (var h in world.Caches) if (Core.Map.ZoneOf(h.Pos) == zone) { chests++; if (h.Open) open++; }
            var heroes = new List<string>();
            foreach (var e in world.Enemies)
            {
                if (Core.Map.ZoneOf(e.Home) != zone) continue;
                if (e.Def.Gem > 0) { guards++; if (!world.HoldsGem(e)) gems++; }
                if (e.Def.Rooted) { grown++; if (e.Alive) stand++; }
                if (e.Def.Body == Body.Cage && !heroes.Contains(e.Def.Hero)) heroes.Add(e.Def.Hero);
            }
            int mine = heroes.FindAll(id => world.CopiesOf(id) > 0).Count;
            Tally(c, "fire", Lang.T("Очаги"), lit, fires);
            Tally(c, "gear_hoard", Lang.T("Сундуки"), open, chests);
            Tally(c, "squad", Lang.T("Герои"), mine, heroes.Count);
            Tally(c, "gem_4", Lang.T("Самоцветы"), gems, guards);
            Tally(c, "chop", Lang.T("Рощи и руда"), stand, grown);
            c.Say("eye", Lang.T("Открыто ") + Mathf.RoundToInt(Map.Atlas.Known(zone) * 100) + "%");
            return c;
        }

        static void Tally(Card c, string icon, string what, int have, int all) { if (all > 0) c.Say(icon, what + " " + have + Lang.T(" из ") + all, have == all ? Ui.Green : Color.white); }

        Card PlaceCard(Place p)
        {
            int shrine = System.Array.FindIndex(Content.Shrines, d => d.Place == p.Def.Name);
            if (shrine >= 0 && p.Weapons.Count == 0) return ShrineCard(shrine); // врагов тут нет, интересна только святыня
            var c = new Card { Title = p.Def.Name, Goal = p.Def.At };
            int left = 0;
            foreach (var e in world.Enemies)
                if (e.Def.Hero == null && e.Def.Gem == 0 && e.Def.Vip == 0 && !e.Def.Rooted && !e.Bare && V2.Dist(e.Home, p.Def.At) <= p.Def.R) left += (e.Alive ? 1 : 0) + e.RevivesLeft;
            c.Say(p.Weapons, Lang.T("Оружие врагов"), MeshKit.Hex(0xFFA79A));
            if (p.Weak.Count > 0) c.Say(p.Weak, Lang.T("Слабость"), Ui.Green); else c.Say(p.Tough, Lang.T("Почти не берёт"), Ui.Cream);
            foreach (var e in Gains(p)) c.Say(Ui.StatIcon(e.Gives), e.Def.Name + " " + Ui.Amount(e.Gives, e.Amount));
            c.Say("moon", Lang.T("Побед на сегодня: ") + left);
            return c;
        }

        Card DenCard(int i)
        {
            Den d = world.Map.Dens[i];
            Place place = world.Map.Places.Find(p => p.Def.Name == d.Def.Name);
            var c = new Card { Icon = "den", Title = d.Def.Name, Goal = d.Gate + d.Out };
            if (world.DenBroken(i)) { c.Tint = Dim; c.Say("check", Lang.T("Разгромлен, награда вернётся завтра"), Ui.Green); }
            else c.Say("skull", Lang.T("Врагов: ") + world.DenLeft(i)).Say("crystal", "+" + d.Def.Crystals + Lang.T(" за разгром"), Ui.Gold);
            c.Say(place.Weapons, Lang.T("Оружие врагов"), MeshKit.Hex(0xFFA79A));
            if (place.Weak.Count > 0) c.Say(place.Weak, Lang.T("Слабость"), Ui.Green); else c.Say(place.Tough, Lang.T("Почти не берёт"), Ui.Cream);
            return Reachable(c);
        }

        Card EnemyCard(Enemy e)
        {
            var c = new Card { Icon = e.Def.Rooted ? "chop" : Ui.StatIcon(e.Gives), Title = e.Def.Name, Goal = e.Pos };
            if (e.Wanted) { c.Icon = "wanted"; c.Title = world.OrderAt(Core.Map.ZoneOf(e.Home), Content.BeastSlot).Name; c.Say("wanted", e.Def.Name + ", " + Lang.T("разыскивается"), MeshKit.Hex(0xFFA79A)); }
            if (e.Haunted) { c.Icon = "soul"; c.Title += Lang.T(", одержим"); c.Say("soul", Lang.T("Внутри душа"), SoulInk); }
            if (e.Habit != Habit.None) { HabitDef habit = Content.HabitOf(e.Habit); c.Title = World.Called(e); c.Say(habit.Icon, habit.Trick, Fx.HabitColor(e.Habit)); }
            c.Say(Ui.StatIcon(e.Gives), Ui.Amount(e.Gives, e.Amount) + (e.Def.Rooted ? Lang.T(", если срубить") : Lang.T(" за победу")), Ui.Gold);
            Fight(c, e.Def);
            c.Say("heart", Lang.T("Здоровье ") + Ui.Num(e.MaxHp));
            c.Say("moon", (e.Def.Rooted ? Lang.T("Вырастет ещё: ") : Lang.T("Вернётся сегодня: ")) + e.RevivesLeft);
            return c;
        }

        Card TreeCard()
        {
            var c = new Card { Icon = "tree", Title = Lang.T("Древо душ"), Goal = world.Map.SoulTree + new V2(1.6f, -0.6f) };
            if (!world.TreeAwake) { c.Tint = Dim; return c.Say("lock", Lang.T("Спит. Победи ") + Content.Enemy(Content.TreeBoss).Of, Ui.Cream); }
            c.Say("soul", Lang.T("Душ: ") + Ui.Num(world.Souls), SoulInk).Say("up", Lang.T(TreeAges)[world.TreeStage] + Lang.T(", даров ") + world.TreeLevel);
            int near = 0;
            foreach (var e in world.Enemies) if (e.Haunted && e.Alive && Known(e.Home)) near++;
            return c.Say("eye", Lang.T("Одержимых: ") + near);
        }

        Card BoardCard(Board b)
        {
            var c = new Card { Icon = "board", Title = Content.Hamlets[b.Land].Name, Goal = b.Front };
            if (world.RaidLand == b.Land)
            {
                c.Icon = "raid";
                c.Say("skull", Lang.T("Набег! Осталось врагов: ") + world.RaidLeft, MeshKit.Hex(0xFFA79A)).Say("crystal", Lang.T("Чем целее посёлок, тем больше кристаллов"));
                return Reachable(c);
            }
            int left = world.OrdersLeft(b.Land);
            if (left == 0) { c.Tint = Dim; c.Say("check", Lang.T("Все заказы выполнены"), Ui.Green).Say("moon", Lang.T("Новые листки будут завтра")); }
            else if (!world.BoardRead(b.Land)) c.Say("board", Lang.T("На доске новые заказы"), Ui.Gold).Say("crystal", Lang.T("За них дают силу и кристаллы"));
            else
                for (int i = 0; i < Content.BoardSlots; i++)
                {
                    Order o = world.OrderAt(b.Land, i);
                    if (world.OrderPaid(b.Land, i)) continue;
                    c.Say(o.Beast ? "wanted" : "paw", o.Beast ? o.Name + ", " + o.Prey.Name : o.Prey.Name + ": " + world.OrderWon(b.Land, i) + Lang.T(" из ") + o.Need, o.Beast ? MeshKit.Hex(0xFFA79A) : Ui.Cream);
                }
            return Reachable(c);
        }

        Card ShrineCard(int i)
        {
            ShrineDef d = Content.Shrines[i];
            var c = new Card { Icon = Sights.Sign(i), Title = d.Place, Goal = d.Front };
            c.Say(d.Icon, d.Text, Ui.Gold);
            if (world.ShrineReady(i)) c.Say("clock", Lang.T("Подойди, сила продержится ") + (int)(Content.BlessTime / 60) + Lang.T(" минуты"), Ui.Green);
            else
            {
                c.Tint = Dim;
                if (world.Blessed[i] > 0) c.Say("clock", Lang.T("Действует ещё ") + Ui.Clock(world.Blessed[i]), Ui.Green);
                c.Say("moon", Lang.T("Проснётся завтра"));
            }
            return Reachable(c);
        }

        Card TowerCard()
        {
            var c = new Card { Icon = "tower", Title = Lang.T("Башня боссов"), Goal = Core.Map.TowerDoor };
            if (!world.TowerOpen) { c.Tint = Dim; return c.Say("lock", Lang.T("Откроется после ") + Content.Enemy(Content.TowerKey).Of, Ui.Cream); }
            FloorDef f = world.NextFloor;
            c.Say("up", Lang.T("Пройдено этажей: ") + world.Floor, Ui.Gold);
            c.Say(world.FloorLocked ? "lock" : "skull", world.FloorLocked ? Lang.T("Дальше только после ") + f.Boss.Of : Lang.T("Наверху ") + f.Boss.Name + ", " + TwistName(f.Twist).ToLowerInvariant());
            c.Say("clock", Lang.T("Попыток на сегодня: ") + world.TriesLeft);
            if (world.TributeReady) c.Say("daily", Lang.T("Ждёт дань за день"), Ui.Green);
            return c;
        }

        Card BossCard(Enemy e)
        {
            var c = new Card { Icon = "skull", Title = world.NameOf(e), Goal = e.Home };
            if (world.FormOf(e) != null) c.Say("star", world.FormOf(e).News, Aspect.Of(world.FormOf(e)).Main);
            if (world.BeatenNow(e.Def.Id) > 0) c.Say("check", e.Alive ? Lang.T("Побеждён и вернулся") : Lang.T("Побеждён"), Ui.Green);
            Fight(c, e.Def);
            c.Say("heart", Lang.T("Здоровье ") + Ui.Num(e.MaxHp));
            if (world.BeatenNow(e.Def.Id) == 0 && e.Def.Gate > 0) c.Say("lock", Lang.T("Держит: ") + Story.Lands[e.Def.Gate]);
            return Reachable(c);
        }

        Card CageCard(Enemy e)
        {
            HeroDef h = Content.Hero(world.HeroOf(e));
            var c = new Card { Icon = "hero_" + h.Id, Title = e.Def.Static ? h.Name : e.Def.Name, Goal = e.Home };
            if (e.Def.Static) { c.Say(Ui.TypeIcon(h.Type), KindName(h.Type)); c.Say("star", RarityName(h.Rarity), Ui.Gold); }
            else { c.Say("squad", Lang.T("Даёт копию: ") + h.Name, Ui.Gold); Fight(c, e.Def); c.Say("heart", Lang.T("Здоровье ") + Ui.Num(e.MaxHp)); }
            if (world.Locked(e)) { c.Tint = Dim; return Reachable(c.Say("lock", Lang.T("Откроется после ") + Content.Enemy(h.Boss).Of, Ui.Cream)); }
            int have = world.CopiesOf(h.Id);
            c.Say("squad", have > 0 ? Lang.T("У тебя ×") + have : Lang.T("Ещё не с тобой"), have > 0 ? Color.white : Ui.Green);
            if (!e.Alive) c.Say(e.RevivesLeft > 0 ? "clock" : "moon", e.RevivesLeft > 0 ? Lang.T("Вернётся через ") + Ui.Clock(e.RespawnLeft) : Lang.T("Вернётся завтра"), Ui.Cream);
            return Reachable(c);
        }

        Card HoardCard(V2 at) { return Reachable(new Card { Icon = "gear_hoard", Title = Lang.T("Сундук с вещью"), Goal = at }.Say("armor", Lang.T("Оружие, шлем или щит")).Say("clock", Lang.T("Постой рядом, и он откроется"))); }

        Card GuardCard(Enemy e)
        {
            var c = new Card { Icon = "gem_" + (e.Def.Gem - 1), Title = e.Def.Name, Goal = e.Home };
            c.Say("titan", Lang.T("Хранит самоцвет Титана"), Ui.Gold);
            Fight(c, e.Def);
            c.Say("heart", Lang.T("Здоровье ") + Ui.Num(e.MaxHp));
            return Reachable(c);
        }

        Card AltarCard()
        {
            var c = new Card { Icon = "star", Title = Lang.T("Алтарь Титана"), Goal = world.Map.Altar };
            if (world.AltarLit) return c.Say("check", Lang.T("Пробуждён, уровень Титана ") + world.TitanLevel, Ui.Green);
            return c.Say("gem_4", Lang.T("Самоцветы: ") + world.GemsFound + Lang.T(" из ") + Content.GemCount).Say("titan", Lang.T("Даёт силу каменного великана"));
        }

        Card PortalCard()
        {
            var c = new Card { Icon = "portal", Title = Lang.T("Портал"), Goal = world.Map.Portal };
            if (world.Won) return c.Say("check", Lang.T("Открыт: ведёт в круг ") + (world.Circle + 2), Ui.Green);
            return Reachable(c.Say("lock", Lang.T("Откроется после ") + Content.Enemy(Content.LastBoss).Of, Ui.Cream));
        }

        Card VipCard(VipZone z)
        {
            var c = new Card { Icon = "vip", Title = z.Name, Goal = z.Gate.Mid + new V2(0, -1.5f) };
            if (world.Vip >= z.Vip) c.Say("check", Lang.T("Открыта"), Ui.Green); else c.Say("lock", Lang.T("Нужен VIP ") + z.Vip, Ui.Cream);
            return Reachable(c.Say("crystal", Lang.T("Золотые звери: награды больше")));
        }

        Card HearthCard(int i)
        {
            var c = new Card { Icon = world.Lit[i] ? "fire" : "nofire", Title = world.Map.Hearths[i].Name, Goal = world.Map.Hearths[i].Pos, Hearth = i };
            if (!world.Lit[i]) c.Say("fire", Lang.T("Не горит. Подойди, и он разгорится"), Ui.Cream);
            for (int f = 0; f < Story.Folk.Length; f++)
                if (Story.Folk[f].Hearth == i) c.Say("folk_" + Story.Folk[f].Id, Story.Folk[f].Name + (world.Calls(f) ? Lang.T(": ждёт тебя") : ", " + Story.Folk[f].Trade), world.Calls(f) ? Ui.Gold : Color.white);
            if (world.Lit[i]) c.Say("heart", Lang.T("Лечит, пока нет боя"));
            if (world.Lit[i] && world.LastHearth == i) c.Say("check", Lang.T("Сюда отряд вернётся после гибели"), Ui.Green);
            return c;
        }

        Card QuestCard()
        {
            return new Card { Icon = world.GemsReady ? "star" : world.Waiting != null ? "folk_" + Story.Folk[world.Waiting.Folk].Id : "quest", Title = questTitle.text, Words = questText.text };
        }

        Card FlagCard() { return new Card { Icon = "flag", Title = Lang.T("Твоя метка"), Words = Lang.T("Дорожка на земле ведёт сюда. Метка исчезнет, когда отряд дойдёт."), Goal = Flag }; }

        /// <summary>В закрытую локацию дороги нет, и вести туда незачем.</summary>
        Card Reachable(Card c)
        {
            if (c.Goal.HasValue && Core.Map.ZoneOf(c.Goal.Value) > world.OpenGates) c.Goal = null;
            return c;
        }

        void ShowLandCard(int zone)
        {
            zone = Mathf.Clamp(zone, 0, Story.Lands.Length - 1);
            Card card = LandCard(zone);
            card.View = zone;
            Show(card, true);
            Seekers(zone);
        }

        /// <summary>Раскладывает факты строками: сколько помещается по ширине, столько и встаёт рядом, а длинный занимает две строки. Возвращает, сколько места заняло сверх первой строки.</summary>
        float Lay(Card c, float left, float edge, float step, bool draw)
        {
            var top = new Vector2(0, 1);
            float x = left, y = 0, fall = 0; // fall — на сколько длинный факт опускает следующую строку
            foreach (var f in c.Facts)
            {
                float icons = f.Icons.Length * 32, room = edge - left - icons - 16, text = f.Text.Length * 12 + 8;
                bool two = text > room + 8;
                if (two) text = room;
                if (x > left && (two || x + icons + text > edge)) { x = left; y += step + fall; fall = 0; }
                float mid = -68 - y - (two ? 11 : 0);
                if (draw)
                {
                    for (int i = 0; i < f.Icons.Length; i++) Ui.Icn(f.Icons[i], cardBox, top, new Vector2(x + 15 + i * 32, mid), 30);
                    Ui.Label(f.Text, cardBox, top, new Vector2(x + icons + 6 + (text + 16) * 0.5f, mid), new Vector2(text + 16, two ? 54 : 34), 21, f.Tone, TextAnchor.MiddleLeft, false).horizontalOverflow = two ? HorizontalWrapMode.Wrap : HorizontalWrapMode.Overflow;
                }
                if (two) fall = 22;
                x += icons + text + 16;
            }
            return y + fall;
        }

        void Show(Card c, bool tight = false)
        {
            Clear(cardBox);
            Ui.Tone(cardTone, landTones[Mathf.Clamp(cardLand, 0, landTones.Length - 1)]);
            const float wide = SheetWide + 12;
            var top = new Vector2(0, 1);
            if (c.View >= 0) Ui.Pic("view_" + c.View, cardBox, new Vector2(1, 0.5f), new Vector2(-155, 0), new Vector2(302, 220), c.View > world.OpenGates ? Dim : Color.white);
            bool here = c.Goal.HasValue && V2.Dist(c.Goal.Value, world.Pos) < Arrived + 1, set = c.Goal.HasValue && Flag.HasValue && V2.Dist(c.Goal.Value, Flag.Value) < 1;
            bool travel = c.Hearth >= 0 && world.Lit[c.Hearth] && !here, lead = c.Goal.HasValue && !here;
            float left = 22, right = travel || lead ? 210 : 16;
            if (c.Icon != null)
            {
                bool hero = Ui.Framed(c.Icon);
                if (!hero) Ui.Pic("panel", cardBox, top, new Vector2(62, -62), new Vector2(92, 92), Ui.Panel, 2f);
                Ui.Icn(c.Icon, cardBox, top, new Vector2(62, -62), hero ? 100 : 80).color = c.Tint;
                left = 122;
            }
            float room = wide - left - right;
            float line = travel ? room : wide - left - 16; // над кнопкой «Вести сюда» имени свободно
            int size = Mathf.Min(28, Mathf.FloorToInt(line / (c.Title.Length * 0.62f)));
            Ui.Label(c.Title, cardBox, top, new Vector2(left + line * 0.5f, -32), new Vector2(line, 40), size, Ui.Gold, TextAnchor.MiddleLeft);
            if (c.Words != null) Ui.Label(c.Words, cardBox, top, new Vector2(left + room * 0.5f, -96), new Vector2(room, 90), 21, Color.white, TextAnchor.MiddleLeft, false);

            // Тесной карточке строки ставятся ближе друг к другу, чтобы не вылезли за край и не легли на кнопки
            float edge = wide - right, space = CardTall - 68 - (tight ? 78 : 18), step = 36;
            while (step > 26 && Lay(c, left, edge, step, false) > space) step--;
            Lay(c, left, edge, step, true);

            var side = new Vector2(1, 0.5f);
            if (here && c.Hearth >= 0) return;
            if (travel)
            {
                bool can = world.CanTravel;
                int to = c.Hearth;
                var go = Ui.Btn("travel", cardBox, side, new Vector2(-108, lead ? 38 : 0), new Vector2(184, 66), can ? Ui.Ember : Ui.Grey, () => { if (world.Travel(to)) { Flag = null; Close(); } else if (OnSound != null) OnSound("no"); });
                Ui.Label(can ? Lang.T("Перенестись") : Lang.T("Сейчас бой"), go.targetGraphic.transform, C, Vector2.zero, new Vector2(180, 50), 23, Color.white);
            }
            if (!lead) return;
            V2 goal = c.Goal.Value;
            var show = Ui.Btn(set ? "unflag" : "flag", cardBox, side, new Vector2(-108, travel ? -40 : 0), new Vector2(184, 66), set ? Ui.Grey : Ui.Blue, () => SetFlag(set ? (V2?)null : goal));
            Ui.Icn("flag", show.targetGraphic.transform, new Vector2(0, 0.5f), new Vector2(24, 0), 36);
            Ui.Label(set ? Lang.T("Убрать") : Lang.T("Вести сюда"), show.targetGraphic.transform, C, new Vector2(19, 0), new Vector2(150, 50), 21, Color.white);
        }

        /// <summary>Ставит или убирает метку. Дорожка на земле и стрелка сразу начинают вести к ней.</summary>
        void SetFlag(V2? at)
        {
            Flag = at;
            Seek = null;
            if (OnSound != null) OnSound(at.HasValue ? "flag" : "click");
            Func<Card> make = chosen != null ? chosen.Make : null;
            V2 was = chosen != null ? chosen.At : new V2();
            Mark();
            if (make != FlagCard || at.HasValue) foreach (var p in pins) if (p.Make != null && make != null && V2.Dist(p.At, was) < 0.1f && p.Look != null && p.Make != FlagCard) { chosen = p; break; }
            if (chosen != null) Show(chosen.Make()); else ShowLandCard(cardLand);
        }
    }
}
