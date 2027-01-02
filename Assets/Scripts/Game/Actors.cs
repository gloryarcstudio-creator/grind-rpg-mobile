using System.Collections.Generic;
using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>
    /// Один персонаж или зверь на сцене. Смешивает клипы: снизу стойка или бег, поверх удар или попадание,
    /// в движении удар занимает только верх тела. Плащи и волосы досчитывает физика.
    /// </summary>
    public partial class Actor
    {
        public readonly GameObject Go;
        public readonly Look Look;
        /// <summary>Идёт на четырёх лапах, а не на двух ногах: от этого зависят следы.</summary>
        public readonly bool Fours;
        /// <summary>Радиус пятна, которое заменяет тень на слабых телефонах.</summary>
        public float Width { get { return model.Spread * size * 1.7f; } }
        /// <summary>Замах уже начат, ждём события удара от логики.</summary>
        public bool Prepared;
        public bool Dying { get { return dying; } }
        /// <summary>Идёт удар или замах.</summary>
        public bool Busy { get { return act != null && !actFlinch && !idling; } }
        /// <summary>В кого сейчас бьёт герой.</summary>
        public Enemy Target;
        public Clip Rest { get { return (Look.Lounge != null ? model.Clips.Get(Look.Lounge) : null) ?? model.Clips.Get("Sit") ?? model.Clips.Get("Nap"); } }
        /// <summary>Рост вместе с размером на сцене. На помосте у героя осанка с портрета, и макушка там ниже.</summary>
        public float Tall { get { return (model.Height + Look.Growth - Sunk) * size; } }
        float Sunk { get { return near ? Look.Stoop : 0; } }
        /// <summary>Во сколько раз крупнее вылепленной голова этого бойца: на помосте она меньше, чем на поле.</summary>
        public float Skull { get { return near ? Look.Skull * Look.Bearing.x : Look.Skull; } }
        /// <summary>Стойка на помосте.</summary>
        /// <summary>Герой сидит для портрета: руки пусты и опущены, ничего не заслоняет лицо.</summary>
        public bool Bare { set { if (bare == value) return; bare = value; Fit(); } }
        bool bare;
        public Clip Sitting { get { return model.Clips.Get(model.Name == "hero_bulat" ? "StandPortraitLow" : "StandPortrait"); } }
        public Clip Stand { get { return model.Clips.Get(Look.Stand); } }

        readonly Model model;
        readonly Transform[] bones;
        readonly SkinnedMeshRenderer look, shade;
        readonly Clip idle, walk, run, hit, death, fly, roar, eat;
        readonly float size;

        // Повороты костей по четыре числа: так быстрее, чем через структуры
        readonly float[] pose, mix;
        Vector3 root, mixRoot;

        Clip gait, lastGait, act;
        float gaitTime, lastTime, gaitFade = 1, fadeRate = 5.5f, actTime, actHit, preRate, postRate, actWeight, still = 1;
        bool actFlinch, dying, tinted, wrath;
        float frost, frostTo;
        float flash, facing = 180, turn, kick, bornIn, bornFor = 0.4f, deadFor, aim, aimWant, roll, shed;
        /// <summary>Куда толкнул последний удар и куда отлетает павший.</summary>
        Vector3 shove, blow;
        bool melts, topples, bursts;
        Color flashColor, gild = Color.clear, gildTint = Color.white;
        int attacks;
        string[] strikes;
        Suit suit;
        int fitted = -1;
        Material veil;
        readonly bool near;
        bool sheltered;

        // Пружинные кости
        readonly int[] chain, springs;
        readonly Vector3[] at, tip, tipSpeed;
        readonly Quaternion[] world;
        readonly int spine, jaw, lids, lidsR, lips, maw, skull;
        /// <summary>Во сколько раз крупнее вылепленной сама кость и всё, что на ней растёт: плечи и грудь шире, голова крупнее, волосы и плащ вместе с ними.</summary>
        readonly float[] own, big;
        bool springsReady;

        /// <summary>near — бойца показывают крупно, как в окне героев: сетка у него всегда полная.</summary>
        public Actor(Look look, float size, Transform parent, string name, bool near = false)
        {
            this.near = near;
            Look = look;
            model = look.Model;
            Fours = model.Find("FrontLowerLeg.L") >= 0;
            strikes = Known(look.Attacks);
            attacks = (int)(Random.value * 7); // стая не бьёт одинаково
            this.size = size;
            Go = new GameObject(name);
            Go.transform.SetParent(parent, false);
            Go.transform.localScale = Vector3.one * size;

            Vector4 poise = near ? look.Bearing : Vector4.zero;
            int n = model.Bones.Length;
            bones = new Transform[n];
            own = new float[n];
            big = new float[n];
            for (int i = 0; i < n; i++)
            {
                Bone b = model.Bones[i];
                var t = new GameObject(b.Name).transform;
                t.SetParent(b.Parent < 0 ? Go.transform : bones[b.Parent], false);
                bool head = b.Name == "Head";
                Vector3 set = head ? b.At * (near ? poise.z : look.Nape) : b.At;
                if (near && b.Parent >= 0 && (head || b.Name.StartsWith("Shoulder"))) set += Quaternion.Inverse(model.Turn[b.Parent]) * new Vector3(0, head ? 0 : poise.y, head ? poise.w : 0);
                t.localPosition = set;
                t.localRotation = b.Rest;
                own[i] = look.Swell(b.Name) * (near && head ? poise.x : 1);
                big[i] = (b.Parent < 0 ? 1 : big[b.Parent]) * own[i];
                if (own[i] != 1) t.localScale = Vector3.one * own[i];
                bones[i] = t;
            }
            suit = look.Dressed;
            suit.Users++;
            this.look = Skin(Go, UnityEngine.Rendering.ShadowCastingMode.Off);
            // Тень отбрасывает силуэт: треугольников в нём вдесятеро меньше, а на земле разницы не видно. Он же просвечивает сквозь деревья
            var cast = new GameObject("shade");
            cast.transform.SetParent(Go.transform, false);
            shade = Skin(cast, UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly);
            Fit();
            Ensoul();

            pose = new float[n * 4];
            mix = new float[n * 4];
            ClipSet c = model.Clips;
            idle = c.Get(look.Idle) ?? c.Get("Idle");
            walk = c.Get(look.Walk) ?? idle;
            run = c.Get(look.Run) ?? walk;
            hit = c.Get(Look.Hurt) ?? c.Get("Hit");
            roar = c.Get("Roar");
            death = c.Get("Death");
            fly = c.Get("Fly");
            eat = c.Get("Eat");
            jaw = model.Find("Jaw");
            // У людей и боссов веки обоих глаз на одной кости, у зверей глаза смотрят в стороны, и у каждого веко своё
            lids = model.Find("Lids");
            if (lids >= 0) wink = Look.Wink(look.File);
            else { lids = model.Find("LidsL"); wink = Look.Side(look.File); }
            lidsR = model.Find("LidsR");
            lips = model.Find("Mouth");
            maw = model.Find("Maw");
            skull = model.Find("Head");
            gait = lastGait = idle;
            gaitTime = Random.value * idle.Time;

            // Мировые повороты нужны только костям, от которых зависят плащ и доворот корпуса
            spine = model.Find("Torso");
            ReadyRecoil();
            ReadyCord();
            if (Look.Fists > 0) for (int hand = 0; hand < 2; hand++) worn[hand] = Fist(hand == 0 ? "R" : "L");
            var need = new bool[n];
            int springCount = 0;
            for (int i = 0; i < n; i++) if (model.Bones[i].Spring) { springCount++; for (int k = i; k >= 0; k = model.Bones[k].Parent) need[k] = true; }
            ReadyCloak();
            if (cloak >= 0) foreach (var pad in model.Pads) for (int k = pad.Bone; k >= 0; k = model.Bones[k].Parent) need[k] = true;
            int count = 0;
            for (int i = 0; i < n; i++) if (need[i]) count++;
            chain = new int[count];
            springs = new int[springCount];
            for (int i = 0, a = 0, s = 0; i < n; i++) { if (need[i]) chain[a++] = i; if (model.Bones[i].Spring) springs[s++] = i; }
            at = new Vector3[n]; world = new Quaternion[n]; tip = new Vector3[n]; tipSpeed = new Vector3[n];
        }

        /// <summary>Удары, которые этот скелет умеет: у птиц и питомцев второго может не быть.</summary>
        string[] Known(string[] names)
        {
            int n = 0;
            foreach (var name in names) if (model.Clips.Get(name) != null) n++;
            if (n == names.Length || n == 0) return names;
            var known = new string[n];
            n = 0;
            foreach (var name in names) if (model.Clips.Get(name) != null) known[n++] = name;
            return known;
        }

        SkinnedMeshRenderer Skin(GameObject on, UnityEngine.Rendering.ShadowCastingMode shadows)
        {
            var r = on.AddComponent<SkinnedMeshRenderer>();
            r.bones = bones;
            r.rootBone = bones[0];
            r.sharedMaterial = Gfx.Lit;
            r.updateWhenOffscreen = false;
            r.localBounds = new Bounds(Vector3.zero, Vector3.one * (model.Height * 2.4f));
            r.shadowCastingMode = shadows;
            return r;
        }

        /// <summary>Ставит сетки под выбранное качество картинки.</summary>
        void Fit()
        {
            fitted = Quality.Level;
            Part part = near ? Part.Full : Look.Fit;
            look.sharedMesh = suit.Get(part, bare ? 4 : absent);
            Material skin = model.Inked ? Gfx.Painted(model.Name, sheltered) : sheltered ? Gfx.Solid : Gfx.Lit;
            look.sharedMaterial = skin;
            Cast(true);
        }

        /// <summary>Тень, силуэт за деревом и контур рисует одна лёгкая сетка: полная стоила бы вдесятеро больше треугольников, а на глаз то же самое. on — тело ещё целое.</summary>
        void Cast(bool on)
        {
            bool casts = on && !Quality.Spots, seen = on && veil != null && !dying, lined = on && ink != null && !dying && Quality.Level != Quality.Fast;
            if (casts || seen || lined)
            {
                shade.sharedMesh = suit.Get(Part.Shade, (bare ? 4 : absent) | (near ? Look.Lofty ? 12 : 8 : 0));
                Material first = seen ? veil : Gfx.Caster;
                shade.sharedMaterials = lined ? new[] { first, ink } : new[] { first };
                shade.shadowCastingMode = !casts ? UnityEngine.Rendering.ShadowCastingMode.Off : seen || lined ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.ShadowsOnly;
            }
            if (shade.gameObject.activeSelf != (casts || seen || lined)) shade.gameObject.SetActive(casts || seen || lined);
        }

        /// <summary>Каким силуэтом боец виден сквозь деревья и скалы: Gfx.Ours, Gfx.Theirs или null, если прятать его не жалко.</summary>
        public void Veil(Material through)
        {
            if (veil == through) return;
            veil = through;
            if (!dying) Cast(true);
        }

        Material ink;

        /// <summary>Контур вокруг фигуры: Gfx.InkOurs, InkTheirs, InkAsks или null, если он не нужен. На слабом телефоне контура нет.</summary>
        public void Ink(Material line)
        {
            if (ink == line) return;
            ink = line;
            Fit();
        }

        /// <summary>Неподвижное: за ним самим прячутся другие.</summary>
        public void Shelter() { sheltered = true; Fit(); }

        void Wear(Suit next)
        {
            if (suit == next) return;
            next.Users++;
            Leave();
            suit = next;
            Fit();
        }

        void Leave() { if (--suit.Users <= 0 && suit != model.Bare && !suit.Shared) suit.Drop(); }

        /// <summary>Боец больше не нужен: его убирают со сцены насовсем.</summary>
        public void Retire()
        {
            Leave();
            Object.Destroy(Go);
        }

        // ---------- Команды от игры ----------

        /// <summary>Постоянная окраска модели, например золото у зверей VIP-зоны: множитель цвета и тон поверх, его сила в альфе.</summary>
        public void Gild(Color tint, Color over) { gildTint = tint; gild = over; Tone(); }

        // Прозрачность оттенка больше единицы говорит шейдеру, сколько на теле инея
        Color Rimed { get { Color c = gildTint; c.a = 1 + frost; return c; } }
        void Tone() { Gfx.Color(look, Rimed, gild); }

        /// <summary>С какими звёздами герой сейчас одет, -1 — ещё не одевали.</summary>
        public int Stars = -1;
        /// <summary>Верх шлема, крыльев, венца или нимба над землёй, 0 — ничего такого нет.</summary>
        public float Crest;

        /// <summary>Какие вещи на герое сейчас, null — места пустые.</summary>
        public readonly GearDef[] Gear = new GearDef[3];

        /// <summary>Переодевает. moves — удары под это оружие, null — обычные.</summary>
        public void Dress(Suit next, string[] moves)
        {
            Wear(next);
            Crest = 0;
            foreach (var w in next.Worn)
                if (w.Fitted) { if (!w.Own) Crest = Mathf.Max(Crest, (w.Model.Height + Look.Growth - Sunk) * size); }
                else if (w.Bone == "Head")
                {
                    int head = model.Find(w.Bone);
                    float top = 0;
                    foreach (var p in w.Model.Points) top = Mathf.Max(top, (model.Turn[head] * p).y);
                    Crest = Mathf.Max(Crest, (model.At[head].y + Look.Rise - (near ? Look.Bow : 0) + top * Skull) * size);
                }
            strikes = Known(moves ?? Look.Attacks);
            hilt = tipOf = Vector3.zero;
            holder = model.Find("Wrist.R");
            worn[0] = worn[1] = Vector3.zero;
            foreach (var w in next.Worn)
            {
                if (!w.Fitted && w.Sling == null && w.Bone.StartsWith("Wrist", System.StringComparison.Ordinal))
                    for (int hand = 0; hand < 2; hand++)
                        if (w.Bone == "Wrist.*" || w.Bone == (hand == 0 ? "Wrist.R" : "Wrist.L"))
                            foreach (var p in w.Model.Points) if (p.sqrMagnitude > worn[hand].sqrMagnitude && p.sqrMagnitude > 0.13f) worn[hand] = p;
                if (w.Fitted || (w.Sling == null ? w.Bone : w.Sling.From) != "Wrist.R") continue;
                foreach (var p in w.Model.Points) if (p.sqrMagnitude > tipOf.sqrMagnitude) tipOf = p;
                if (w.Sling == null) continue;
                // Клинок за спиной: его концы пересчитываются в оси той кости, за которую он держится
                Vector3 at;
                Quaternion turn;
                ModelFiles.Hang(model, w.Sling, out at, out turn);
                holder = model.Find(w.Bone);
                Quaternion back = Quaternion.Inverse(model.Turn[holder]);
                hilt = back * (at - model.At[holder]);
                tipOf = back * (at + turn * tipOf - model.At[holder]);
            }
        }
        /// <summary>Накрывает зверя попоной в цветах героя.</summary>
        public void Drape(Color cloth)
        {
            Wear(Look.Draped(cloth));
        }

        Vector3 hilt, tipOf;
        int holder;

        /// <summary>Точка на клинке отряда, в руке он или за спиной: 0 у рукояти, 1 на острие.</summary>
        public Vector3 Edge(float along) { return bones[holder].position + bones[holder].rotation * Vector3.Lerp(hilt, tipOf, along) * (size * big[holder]); }

        static readonly HashSet<string> cuts = new HashSet<string> { "Spin2", "Maul", "Swat", "Quake", "Crush", "Backhand", "Topple", "Rake", "Clasp", "Cleave", "Reap", "Bury",
            "Hack", "Backhack", "Clobber", "Punt", "Pendulum", "Anvil", "Stoke", "Paw", "Carve", "Yank", "Fell", "Mace",
            "Rend", "Reave", "Cross", "Pinwheel", "Skewer", "Haul", "Rebound", "Crack", "Thunder", "Lash", "Swoop", "Mow", "Remow", "Sunder", "Cyclone", "Reaping", "Gleaning", "Dirge",
            "Gash", "Gouge", "Lop", "Flail", "Jab", "Pounce", "Frenzy", "Reaped", "Dervish", "Claim", "Drag", "Thwack", "Swipe" };
        /// <summary>Сейчас рубит оружием: за клинком тянется лента, см. Sweeps.cs.</summary>
        public bool Cutting
        {
            get
            {
                if (act == null || dying || Frozen || actWeight < 0.3f || !cuts.Contains(act.Name)) return false;
                float toHit = actTime < actHit ? (actHit - actTime) / Mathf.Max(0.05f, preRate) : (actHit - actTime) / Mathf.Max(0.05f, postRate);
                return toHit < 0.15f && toHit > -0.13f; // замах назад и возврат в стойку следа не оставляют
            }
        }
        public bool Armed { get { return Tip(0).sqrMagnitude > 0; } }
        /// <summary>Остриё в осях запястья: у надетого оружия или у того, что с рождения в руке.</summary>
        Vector3 Tip(int hand) { return worn[hand].sqrMagnitude > model.Tips[hand].sqrMagnitude ? worn[hand] : model.Tips[hand]; }
        readonly Vector3[] worn = new Vector3[2];
        /// <summary>Костяшки кулака в осях запястья: кулак продолжает предплечье.</summary>
        Vector3 Fist(string side)
        {
            int wrist = model.Find("Wrist." + side);
            Vector3 along = (Stood(wrist) - Stood(model.Find("LowerArm." + side))).normalized * Look.Fists;
            Quaternion rest = Quaternion.identity;
            for (int i = wrist; i >= 0; i = model.Bones[i].Parent) rest = model.Bones[i].Rest * rest;
            return Quaternion.Inverse(rest) * along;
        }
        /// <summary>Где сейчас рукоять и остриё. hand: 0 — правая рука, 1 — левая.</summary>
        public bool Blade(int hand, out Vector3 root, out Vector3 tip)
        {
            root = tip = Vector3.zero;
            Vector3 end = Tip(hand);
            if (end.sqrMagnitude < 0.01f) return false;
            int bone = model.Find(hand == 0 ? "Wrist.R" : "Wrist.L");
            root = bones[bone].position;
            tip = root + bones[bone].rotation * end * (size * big[bone]);
            return true;
        }

        /// <summary>Где сейчас ладонь: 0 — правая, 1 — левая.</summary>
        public Vector3 Palm(int hand)
        {
            int bone = model.Find(hand == 0 ? "Wrist.R" : "Wrist.L");
            return bone < 0 ? Go.transform.position + Vector3.up * (Tall * 0.6f) : bones[bone].position;
        }

        /// <summary>Иней на теле: 0 — нет, 0.6 — замедлен холодом, 1 — скован льдом. Нарастает быстро, тает не спеша.</summary>
        public void Chill(float much) { frostTo = much; }
        /// <summary>Остановлен именно льдом, а не рёвом.</summary>
        public bool Iced;

        /// <summary>Багровый оттенок разъярённого босса.</summary>
        public void Wrath(bool on)
        {
            if (on == wrath) return;
            wrath = on;
            Gild(on ? new Color(1f, 0.93f, 0.9f, 1) : Color.white, on ? new Color(1f, 0.2f, 0.1f, 0.1f) : Color.clear);
        }

        /// <summary>Замах с расчётом, что удар придётся через toHit секунд.</summary>
        public void Attack(float toHit, bool special) { if (strikes.Length > 0) Play(special && Look.Special != null ? Look.Special : strikes[attacks++ % strikes.Length], toHit); }
        /// <summary>Рубит дерево или руду: замах сверху, если оружие для этого годится.</summary>
        public void Hew(float toHit) { if (Look.Hew != null && model.Clips.Get(Look.Hew) != null) Play(Look.Hew, toHit); else Attack(toHit, false); }
        public void Slam(float toHit) { if (Look.Slam != null) Play(Look.Slam, toHit); else Attack(toHit, false); }

        /// <summary>Выдох огня: через toHit секунд из пасти вырывается пламя.</summary>
        public void Breath(float toHit) { Play("Breath", toHit); postRate = 1f; }

        /// <summary>Приём босса: клип, у которого миг удара придётся через toHit секунд.</summary>
        public void Act(string clip, float toHit)
        {
            string own;
            if (Look.Instead != null && Look.Instead.TryGetValue(clip, out own)) clip = own;
            act = null; Play(clip, toHit); postRate = 1f;
        }
        public Clip Clip(string name) { return model.Clips.Get(name); }
        public Clip Dizzy { get { return model.Clips.Get("Dizzy"); } }

        /// <summary>На сколько приподнят пол под ногами: в клетке стоят на настиле.</summary>
        public float Floor;
        float hopFor, hopAge, hopHigh, twirlFor, twirlAge, twirlTurns;
        /// <summary>Подпрыгивает по дуге и приземляется через seconds секунд.</summary>
        public void Hop(float seconds, float high) { hopFor = seconds; hopAge = 0; hopHigh = high; }
        /// <summary>Падает с высоты high и приземляется через seconds секунд: вторая половина прыжка.</summary>
        public void Drop(float seconds, float high) { hopFor = seconds * 2; hopAge = seconds; hopHigh = high; }
        /// <summary>Кружится на месте: turns оборотов за seconds секунд, в конце смотрит туда же, куда смотрел.</summary>
        public void Twirl(float seconds, float turns) { twirlFor = seconds; twirlAge = 0; twirlTurns = turns; }
        /// <summary>Отдача от тяжёлого выстрела.</summary>
        public void Kick(V2 back) { shove = new Vector3(back.x, 0, back.y); }

        /// <summary>Стоит во льду или оглушён рёвом: движения замирают.</summary>
        public bool Frozen;
        /// <summary>Чем зверь сейчас перекрашен: 1 — душой, 2 — розыском, дальше повадки, 0 — ничем.</summary>
        public int Coat;
        /// <summary>Во сколько раз зверь крупнее своих. Больше единицы только у разыскиваемых.</summary>
        public float Grown = 1;

        /// <summary>Зверь поднялся на крыло и висит в воздухе.</summary>
        public bool Soars;

        /// <summary>Точка в пасти, откуда летит пламя.</summary>
        public Vector3 Mouth { get { return jaw < 0 ? Go.transform.position + Vector3.up * (Tall * 0.7f) : bones[jaw].position + bones[jaw].rotation * new Vector3(0, 0.05f, 0.75f) * size; } }

        int[] flares;

        /// <summary>Где сейчас глазница i и куда из неё тянет огонь. false, если такой кости у модели нет.</summary>
        public bool FlareAt(int i, out Vector3 at, out Vector3 way)
        {
            Flare[] all = Look.Flares;
            if (flares == null)
            {
                flares = new int[all.Length];
                for (int k = 0; k < all.Length; k++) flares[k] = model.Find(all[k].Bone);
            }
            int b = flares[i];
            at = b < 0 ? Vector3.zero : bones[b].position + bones[b].rotation * all[i].At * size;
            way = b < 0 ? Vector3.up : bones[b].rotation * all[i].Way;
            return b >= 0;
        }

        /// <summary>Где сейчас голова.</summary>
        public Vector3 HeadAt { get { return skull < 0 ? Go.transform.position + Vector3.up * (Tall * 0.8f) : bones[skull].position; } }

        public void Cheer() { Gesture(Look.Cheer); }
        /// <summary>Каким движением занят сейчас.</summary>
        public string Doing { get { return act != null ? act.Name : ""; } }
        /// <summary>С какой стороны у тела левая рука: 1 или -1 вдоль x.</summary>
        public float LeftSide { get { return armSide; } }
        /// <summary>Где стоит ступня, на которую он только что опустился.</summary>
        public V2 Sole { get { Vector3 p = bones[gaitTime < gait.Time * 0.5f ? soleL : soleR].position; return new V2(p.x, p.z); } }
        /// <summary>Щурится и улыбается во всю пасть seconds секунд.</summary>
        public void Smile(float seconds) { joyFor = seconds; }
        /// <summary>Потянулся и зевнул. Летуны просто зевают.</summary>
        public void Yawn()
        {
            if (act != null || dying) return;
            yawnAge = 0;
            Act("Yawn", YawnAt);
            idling = act != null;
        }
        const float YawnAt = 0.7f, YawnTime = 1.6f;
        float yawnAge = 9;
        /// <summary>Насколько крепко спит: 0 — на ногах, 1 — лежит с закрытыми глазами. Летун к этому времени сидит на земле.</summary>
        public float Doze { get; private set; }
        bool napping;

        /// <summary>Клип, который играется один раз поверх стойки: радость, взмах рукой, разговор.</summary>
        public void Gesture(string name)
        {
            Clip c = model.Clips.Get(name);
            if (c == null || dying || Busy) return;
            Begin(c, 1f, 1f, false);
            joyFor = name == Look.Cheer ? c.Time * 0.85f : 0;
        }

        bool idling, alert;
        int whims = (int)(Random.value * 6);
        float loafIn = Random.value * 6;
        /// <summary>Сейчас занят от скуки.</summary>
        public bool Idling { get { return idling; } }
        /// <summary>Герой заскучал: осматривается или разминает плечи. Стоит отряду двинуться, и он бросает это занятие.</summary>
        public void Fidget()
        {
            if (Look.Bored == null || act != null || dying) return;
            string what = Look.Bored[whims++ % Look.Bored.Length];
            if (what == "Yawn") { Yawn(); return; }
            Clip c = model.Clips.Get(what);
            if (c == null) return;
            Begin(c, 1f, 1f, false);
            idling = true;
        }

        /// <summary>Доля своего дела (клипы Own…) от 0 до 1; -1, если занят не им.</summary>
        public float Whim { get { return idling && act != null && act.Name.StartsWith("Own", System.StringComparison.Ordinal) ? actTime / act.Time : -1; } }
        /// <summary>Какой она была кадр назад.</summary>
        public float WhimWas = -1;
        /// <summary>Сосед завыл: этот подхватит через wait секунд, если не занят.</summary>
        public void Join(float wait)
        {
            if (Look.Bored == null || alert || act != null || dying) return;
            loafIn = wait;
            for (int i = 0; i < Look.Bored.Length && Look.Bored[whims % Look.Bored.Length] != "Own"; i++) whims++;
        }

        /// <summary>Своя жизнь зверя. Пока его не тревожат, он пасётся и оглядывается, а заметив отряд, бросает всё и скалится.</summary>
        public void Loaf(float dt, bool angry, bool moving)
        {
            if (angry && !alert && maw >= 0) shoutIn = 0.5f;
            alert = angry;
            if (angry && idling) { act = null; idling = false; }
            if (angry || moving || act != null) { loafIn = Mathf.Max(loafIn, 0.6f + Random.value * 1.8f); return; }
            loafIn -= dt;
            if (loafIn > 0) return;
            loafIn = 2 + Random.value * 4;
            Fidget();
        }

        void Play(string name, float toHit)
        {
            Clip c = model.Clips.Get(name);
            if (c == null || dying) return;
            float want = c.Hit * c.Time;
            const float fastest = 2.4f;
            Begin(c, Mathf.Clamp(want / Mathf.Max(0.01f, toHit), 0.25f, fastest), 1.25f, false);
            shoutIn = toHit; shoutWide = Mathf.Clamp01(toHit * 0.9f + 0.25f); // чем дольше замах, тем громче выкрик
            // Не успеваем показать весь замах — начинаем с середины
            actTime = Mathf.Max(0, want - toHit * fastest);
            if (actTime > 0) actWeight = 0.7f;
        }

        void Begin(Clip c, float before, float after, bool flinch)
        {
            idling = false;
            act = c; actTime = 0; actHit = c.Hit * c.Time; preRate = before; postRate = after; actFlinch = flinch;
            actWeight = Mathf.Min(actWeight, 0.35f);
        }

        /// <summary>Отменяет замах, если цель ушла.</summary>
        public void Cancel() { if (act != null && !actFlinch) act = null; Prepared = false; }

        /// <summary>
        /// Сколько ещё тело не отзывается на новые удары. Большой отряд бьёт десять раз в секунду: без этой паузы враг
        /// стоял бы сплошь белым и дрожал, а не жил своей жизнью. Искры и числа при этом видны от каждого удара.
        /// </summary>
        float numb;
        const float NumbSmall = 0.24f, NumbBig = 0.42f;

        /// <summary>push — направление удара, длина говорит о силе. Лёгких отбрасывает дальше, чем великанов. hard — сильный удар: пауза после прошлого вдвое короче.</summary>
        public void Hit(Color c, V2 push, bool hard = false, Knock how = Knock.Push)
        {
            float pause = Tall > 2 ? NumbBig : NumbSmall;
            if (numb > (hard ? pause * 0.5f : 0)) return;
            numb = pause;
            flash = 1; flashColor = c; kick = 1;
            shove = new Vector3(push.x, 0, push.y) * Mathf.Clamp(0.34f / Mathf.Max(0.5f, Tall), 0.05f, 0.34f);
            if (!dying && !Frozen) Jolt(push, how);
            if (hit != null && !dying && (act == null || idling || actFlinch && actTime > act.Time * 0.4f)) Begin(hit, 1.5f, 1.5f, true);
        }

        /// <summary>Перебегает на новое место из старого, а не появляется там сразу.</summary>
        public void Dash(V2 from, V2 to) { slide = new Vector3(from.x - to.x, 0, from.y - to.y); slideIn = SlideTime; }
        /// <summary>Вспышка без боли.</summary>
        public void Glint(Color c, float strong = 1) { flash = strong; flashColor = c; }
        const float SlideTime = 0.24f;
        Vector3 slide;
        float slideIn;

        public void Die() { if (dying) return; dying = true; popped = false; deadFor = 0; act = null; Prepared = false; Cast(true); }

        /// <summary>Гибель врага: вспыхивает, отлетает по удару и тут же рассыпается. stately — хозяин земли: тот сначала падает целиком.</summary>
        public void Die(V2 push, bool stately = false)
        {
            if (dying) return;
            Die();
            melts = true; shed = 0; bursts = !stately;
            if (bursts) Glint(Color.white);
            blow = new Vector3(push.x, 0, push.y);
        }

        /// <summary>Дерево сначала падает целиком, руда разваливается, и только потом рассыпаются на куски.</summary>
        public void Topple()
        {
            if (dying) return;
            Die();
            melts = topples = true; bursts = false; shed = 0;
            blow = Vector3.zero;
        }

        /// <summary>На сколько градусов подрубленное дерево уже клонится прочь от того, кто рубит.</summary>
        public float Stoop;
        float stooped;
        bool[] lost;
        /// <summary>От тела откололи первые gone кусков из parts.</summary>
        public void Chip(string[] parts, int gone)
        {
            Wear(Look.Chipped(parts, gone));
            if (gone <= 0) { lost = null; return; }
            if (lost == null) lost = new bool[bones.Length];
            for (int i = 0; i < parts.Length; i++) { int b = model.Find(parts[i]); if (b >= 0) lost[b] = i < gone; }
        }
        /// <summary>Где сейчас кость: оттуда отлетает отколотый кусок.</summary>
        public Transform Joint(string bone) { int b = model.Find(bone); return b < 0 ? Go.transform : bones[b]; }

        // Великан дольше падает и дольше тает
        float MeltFrom { get { return (bursts ? (Tall > 2.4f ? 0.17f : 0.1f) : topples ? 1.05f : Tall > 2.4f ? 0.55f : 0.34f) + Lie; } }
        /// <summary>Сколько ещё павший лежит целым: в сцене победы его успевают разглядеть.</summary>
        public float Lie;
        float MeltTime { get { return bursts ? (Look.Ends == Ending.Wisps ? 0.75f : Tall > 2.4f ? 0.34f : 0.2f) : Tall > 2.4f ? 1.05f : 0.55f; } }
        /// <summary>Сколько тела уже рассыпалось, от 0 до 1.</summary>
        float Melted { get { return melts ? Mathf.Clamp01((deadFor - MeltFrom) / MeltTime) : 0; } }

        /// <summary>Сколько кусков отлетает за этот кадр. density — доля от полного числа.</summary>
        public int Shed(float dt, float density)
        {
            float m = Melted;
            if (m <= 0 || m >= 1) return 0;
            shed += dt / MeltTime * Mathf.Lerp(44, 135, (Tall * model.Spread * size - 0.15f) * 0.75f) * density;
            int n = (int)shed;
            shed -= n;
            return n;
        }

        /// <summary>Тело только что начало рассыпаться. Говорит об этом один раз.</summary>
        public bool Burst()
        {
            if (popped || Melted <= 0) return false;
            return popped = true;
        }
        bool popped;
        /// <summary>Середина тела, как оно сейчас лежит или летит, и сколько места занимает.</summary>
        public Vector3 Middle(out float wide)
        {
            Vector3 low = Vector3.one * 1e6f, high = low * -1;
            Color c;
            for (int i = 0; i < 14; i++) { Vector3 p = Shard(out c); low = Vector3.Min(low, p); high = Vector3.Max(high, p); }
            wide = (high - low).magnitude * 0.5f;
            return (low + high) * 0.5f;
        }

        static readonly Color[] Coin = { new Color(0.82f, 0.45f, 0.1f, 1), new Color(1f, 0.84f, 0.36f, 1) };

        /// <summary>Случайный кусочек тела: где он сейчас и какого цвета.</summary>
        public Vector3 Shard(out Color color)
        {
            Shard s = model.Shards[Mathf.Min(model.Shards.Length - 1, (int)(Random.value * model.Shards.Length))];
            for (int i = 0; i < 6 && lost != null && lost[s.Bone]; i++) s = model.Shards[Mathf.Min(model.Shards.Length - 1, (int)(Random.value * model.Shards.Length))];
            Color c = s.Color;
            if (gildTint.b > 1.5f) c = Color.Lerp(Coin[0], Coin[1], c.g * 1.3f); // золотой зверь рассыпается золотом
            else c = new Color(c.r * gildTint.r, c.g * gildTint.g, c.b * gildTint.b, 1);
            color = Color.Lerp(c, new Color(gild.r, gild.g, gild.b, 1), gild.a);
            Transform b = bones[s.Bone];
            return b.position + b.rotation * s.At * (size * big[s.Bone]);
        }
        /// <summary>Куда ветер удара несёт куски.</summary>
        public Vector3 Blow { get { return blow; } }

        /// <summary>Питомец не гибнет, а ложится рядом с отрядом и ждёт: тело не уходит в землю.</summary>
        public bool Rests;

        /// <summary>Возвращает в строй: после гибели или появления заново.</summary>
        public void Reborn(bool pop)
        {
            Stoop = stooped = 0; dying = melts = topples = bursts = false; blow = shove = Vector3.zero; frost = frostTo = 0; Iced = false; Cast(true); Tone();
            act = null; Prepared = false; actWeight = 0; deadFor = 0; flash = 0; kick = 0; gait = lastGait = idle; gaitFade = 1; springsReady = false; CalmRecoil();
            bornIn = bornFor = pop ? 0.4f : 0;
        }

        /// <summary>Вырастает из земли заново, не спеша.</summary>
        public void Regrow() { Reborn(true); bornIn = bornFor = 1.1f; }

        /// <summary>Встаёт из могилы: тело поднимается из земли, пока играет замах.</summary>
        public void Unearth()
        {
            Reborn(false);
            soilIn = SoilTime;
            Act("Raise", SoilTime);
        }
        const float SoilTime = 0.75f;
        float soilIn;

        /// <summary>Куда тело смотрит сейчас, в градусах.</summary>
        public float Heading { get { return facing; } set { facing = turn = value; } }
        public void Face(V2 dir) { facing = turn = Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg; }

        /// <summary>Куда целиться корпусом. Ноль — смотреть туда же, куда идём.</summary>
        public void AimAt(V2 dir) { aimWant = dir.SqrLen < 0.001f ? 0 : Mathf.Clamp(Mathf.DeltaAngle(facing, Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg), -80, 80); }

        /// <summary>true один раз за шаг — в этот момент из-под ног летит пыль.</summary>
        public bool Stepped;
        /// <summary>Какой ногой ступил в последний раз: по нему ложатся следы.</summary>
        public bool Foot;

        /// <summary>Возвращает false, когда тело уже исчезло.</summary>
        public bool Tick(float dt, V2 pos, V2 dir, bool moving, float speed, float time, bool still, Clip rest = null)
        {
            if (fitted != Quality.Level) Fit();
            Stepped = false;
            bool wants = moving;
            moving = Treads(dt, pos, moving, speed);
            float before = facing;
            if (!dying)
            {
                turn = still ? 180 : Mathf.Atan2(dir.x, dir.y) * Mathf.Rad2Deg;
                if (!Frozen) facing = still ? 180 : Mathf.LerpAngle(facing, turn, 1 - Mathf.Exp(-dt * 13));
            }
            Weigh(dt, wants, moving);
            if (idling && (moving || act == null)) { act = null; idling = false; }
            if (moving) yawnAge = 9;
            float live = Frozen && !dying ? 0 : dt;
            // Наклон в поворот
            float spin = dt > 0 ? Mathf.DeltaAngle(before, facing) / dt : 0;
            roll = Mathf.Lerp(roll, moving ? Mathf.Clamp(-spin * 0.025f, -9, 9) : 0, 1 - Mathf.Exp(-dt * 8));

            Gait(live, moving, pace, rest);
            Sample(gait, gaitTime, pose, out root);
            if (gaitFade < 1)
            {
                gaitFade = Mathf.Min(1, gaitFade + dt * fadeRate);
                Sample(lastGait, lastTime, mix, out mixRoot);
                float w = 1 - gaitFade * gaitFade * (3 - 2 * gaitFade);
                Blend(mix, w, w);
                root = Vector3.Lerp(root, mixRoot, w);
            }
            this.still = Mathf.MoveTowards(this.still, moving ? 0 : 1, dt * 6);
            Action(live);
            if (dying) Fall(dt);
            napping = rest != null && gait == rest && rest == model.Clips.Get("Nap");
            Doze = Mathf.MoveTowards(Doze, napping ? 1 : 0, dt * (napping ? 0.75f : 2.6f));

            Mien(dt, rest != null && !moving && !bare && rest.Name != Look.Stand);
            Place(dt, pos, time);
            Aim(dt);
            Recoil(live);
            Breeze(live, moving);
            Springs(dt);
            Quaternion q;
            for (int i = 0, k = 0; i < bones.Length; i++, k += 4)
            {
                q.x = pose[k]; q.y = pose[k + 1]; q.z = pose[k + 2]; q.w = pose[k + 3];
                bones[i].localRotation = q;
            }
            bones[0].localPosition = model.Bones[0].At + root * model.RootScale;
            Tauten(live);
            if (model.Holds[0] >= 0) Handle();
            Flash(dt);
            Stir(time);
            return !dying || Rests || deadFor < (melts ? MeltFrom + MeltTime : 1.7f);
        }

        // ---------- Клипы ----------

        /// <summary>
        /// Где рукоять и остриё были внутри этого кадра: back 0 — сейчас, 1 — в начале кадра. Только сам клип, без примесей:
        /// по нему видно, какой дугой шёл клинок, даже если за кадр он пролетел полкруга.
        /// </summary>
        public bool Swept(int hand, float back, out Vector3 root, out Vector3 tip)
        {
            root = tip = Vector3.zero;
            int bone = model.Find(hand == 0 ? "Wrist.R" : "Wrist.L");
            if (act == null || bone < 0 || swept <= 0) return false;
            Clip c = act;
            float f = Mathf.Clamp01(Mathf.Max(0, actTime - swept * back) / c.Time) * (c.Frames - 1);
            int a = Mathf.Min((int)f, c.Frames - 1), b = Mathf.Min(a + 1, c.Frames - 1), width = model.Clips.Bones.Length * 4;
            f -= a;
            const float k = 1f / 4096f;
            tip = Tip(hand);
            for (int i = bone; i >= 0; i = model.Bones[i].Parent)
            {
                Quaternion turn = model.Bones[i].Rest;
                int m = model.Map[i];
                if (m >= 0)
                {
                    int x = a * width + m * 4, y = b * width + m * 4;
                    float x0 = c.Turns[x], x1 = c.Turns[x + 1], x2 = c.Turns[x + 2], x3 = c.Turns[x + 3], y0 = c.Turns[y], y1 = c.Turns[y + 1], y2 = c.Turns[y + 2], y3 = c.Turns[y + 3];
                    float g = 1 - f, h = x0 * y0 + x1 * y1 + x2 * y2 + x3 * y3 < 0 ? -f : f;
                    x0 = x0 * g + y0 * h; x1 = x1 * g + y1 * h; x2 = x2 * g + y2 * h; x3 = x3 * g + y3 * h;
                    float l = 1f / Mathf.Sqrt(x0 * x0 + x1 * x1 + x2 * x2 + x3 * x3);
                    turn = new Quaternion(x0 * l, x1 * l, x2 * l, x3 * l);
                }
                Vector3 from = model.Bones[i].At;
                if (model.Bones[i].Parent < 0)
                {
                    int p = a * 3, q = b * 3;
                    from = from + new Vector3(Mathf.Lerp(c.Roots[p], c.Roots[q], f), Mathf.Lerp(c.Roots[p + 1], c.Roots[q + 1], f), Mathf.Lerp(c.Roots[p + 2], c.Roots[q + 2], f)) * (k * model.RootScale);
                }
                root = from + turn * (root * own[i]);
                tip = from + turn * (tip * own[i]);
            }
            var t = Go.transform;
            root = t.position + t.rotation * (root * size);
            tip = t.position + t.rotation * (tip * size);
            return true;
        }
        /// <summary>Сколько секунд клипа удара прошло за этот кадр.</summary>
        float swept;

        void Gait(float dt, bool moving, float speed, Clip rest)
        {
            Clip want = idle;
            float s = speed / Mathf.Max(0.1f, size * model.RootScale);
            if (Soars && fly != null) { want = fly; moving = false; }
            else if (moving) want = runs ? run : walk;
            else if (rest != null) want = rest;
            if (want != gait)
            {
                // Шаг и бег сшиваются по фазе, чтобы нога не прыгала
                float phase = gait.Time > 0 ? gaitTime / gait.Time : 0;
                bool legs = gait != idle && moving;
                lastGait = gait; lastTime = gaitTime; gaitFade = 0;
                fadeRate = want == fly || gait == fly ? 1.8f : want == rest && want.Name == "Nap" ? 1.4f : 5.5f; // взлёт, посадка и укладывание не мгновенные
                gait = want;
                // Стая качается в стойке вразнобой, и с места отряд пускается кто с левой ноги, кто с правой
                gaitTime = legs ? phase * want.Time : want == idle && Look.Eases ? Random.value * want.Time : moving && Random.value < 0.5f ? want.Time * 0.5f : 0;
            }
            float rate = want.Stride > 0.05f ? Mathf.Clamp(s / want.Stride, 0.3f, 2.4f) : 1f;
            float was = gaitTime;
            gaitTime += dt * rate;
            if (moving && want.Stride > 0.05f)
            {
                float half = want.Time * 0.5f;
                if (Mathf.FloorToInt(was / half) != Mathf.FloorToInt(gaitTime / half)) Stepped = true;
            }
            gaitTime = Mathf.Repeat(gaitTime, want.Time);
        }

        void Action(float dt)
        {
            if (act != null)
            {
                swept = dt * (actTime < actHit ? preRate : postRate);
                actTime += swept;
                float left = act.Time - actTime;
                if (left <= 0) { actTime = act.Time; act = null; }
                else
                {
                    float full = actFlinch ? 0.75f : 1f;
                    actWeight = left < 0.18f ? Mathf.Min(actWeight, left / 0.18f) : Mathf.MoveTowards(actWeight, full, dt * 11);
                    lastAct = act; lastActTime = actTime;
                }
            }
            else actWeight = Mathf.MoveTowards(actWeight, 0, dt * 7);
            if (actWeight <= 0.001f || lastAct == null) return;
            Sample(lastAct, lastActTime, mix, out mixRoot);
            Blend(mix, actWeight, actWeight * still);
            root = Vector3.Lerp(root, mixRoot, actWeight * still);
        }
        Clip lastAct;
        float lastActTime;

        void Fall(float dt)
        {
            deadFor += dt;
            if (death == null) return;
            Sample(death, Mathf.Min(death.Time - 0.001f, deadFor * 1.25f), mix, out mixRoot);
            float w = Mathf.Clamp01(deadFor * 9);
            Blend(mix, w, w);
            root = Vector3.Lerp(root, mixRoot, w);
        }

        /// <summary>Поза клипа в момент t: повороты по четыре числа и сдвиг корня.</summary>
        void Sample(Clip c, float t, float[] into, out Vector3 r)
        {
            float f = Mathf.Clamp01(t / c.Time) * (c.Frames - 1);
            int a = Mathf.Min((int)f, c.Frames - 1), b = Mathf.Min(a + 1, c.Frames - 1);
            f -= a;
            float g = 1 - f;
            const float k = 1f / 4096f;
            short[] p = c.Roots, q = c.Turns;
            int ia = a * 3, ib = b * 3;
            r.x = (p[ia] * g + p[ib] * f) * k; r.y = (p[ia + 1] * g + p[ib + 1] * f) * k; r.z = (p[ia + 2] * g + p[ib + 2] * f) * k;
            int width = model.Clips.Bones.Length * 4;
            int[] map = model.Map;
            for (int i = 0, o = 0; i < map.Length; i++, o += 4)
            {
                if (map[i] < 0)
                {
                    Quaternion s = model.Bones[i].Rest;
                    into[o] = s.x; into[o + 1] = s.y; into[o + 2] = s.z; into[o + 3] = s.w;
                    continue;
                }
                int x = a * width + map[i] * 4, y = b * width + map[i] * 4;
                float x0 = q[x], x1 = q[x + 1], x2 = q[x + 2], x3 = q[x + 3], y0 = q[y], y1 = q[y + 1], y2 = q[y + 2], y3 = q[y + 3];
                float h = x0 * y0 + x1 * y1 + x2 * y2 + x3 * y3 < 0 ? -f : f;
                x0 = x0 * g + y0 * h; x1 = x1 * g + y1 * h; x2 = x2 * g + y2 * h; x3 = x3 * g + y3 * h;
                float l = 1f / Mathf.Sqrt(x0 * x0 + x1 * x1 + x2 * x2 + x3 * x3);
                into[o] = x0 * l; into[o + 1] = x1 * l; into[o + 2] = x2 * l; into[o + 3] = x3 * l;
            }
        }

        /// <summary>Подмешивает позу к текущей: свой вес для верха и низа тела.</summary>
        void Blend(float[] from, float upper, float lower)
        {
            for (int i = 0, o = 0; i < model.Bones.Length; i++, o += 4)
            {
                float w = model.Bones[i].Upper ? upper : lower;
                if (w <= 0.001f) continue;
                float g = 1 - w, x = pose[o], y = pose[o + 1], z = pose[o + 2], v = pose[o + 3];
                if (x * from[o] + y * from[o + 1] + z * from[o + 2] + v * from[o + 3] < 0) w = -w;
                x = x * g + from[o] * w; y = y * g + from[o + 1] * w; z = z * g + from[o + 2] * w; v = v * g + from[o + 3] * w;
                float l = 1f / Mathf.Sqrt(x * x + y * y + z * z + v * v);
                pose[o] = x * l; pose[o + 1] = y * l; pose[o + 2] = z * l; pose[o + 3] = v * l;
            }
        }

        // ---------- Лицо ----------

        /// <summary>Насколько открыт рот у говорящего, от 0 до 1.</summary>
        public float Says;
        const float BeastLids = 55, MouthOpen = 13;
        readonly float wink = Look.Winked;
        float blinkIn = 0.6f + Random.value * 2.5f, blinkAge = 1, joyFor, shoutIn = -1, shoutWide, shut, open, mawBeat;

        /// <summary>Моргает, вскрикивает при ударе, жмурится от боли и улыбается от радости. Веки и челюсть — свои кости: у людей рот, у зверей и чудищ пасть.</summary>
        void Mien(float dt, bool resting)
        {
            if (lids < 0 && maw < 0) return;
            blinkAge += dt;
            blinkIn -= dt;
            if (blinkIn <= 0) { blinkAge = 0; blinkIn = Random.value < 0.18f ? 0.24f : 1.8f + Random.value * 3.6f; }
            float blink = Frozen ? 0 : Blink(blinkAge), eyes = napping ? 1 : resting ? 0.24f : 0, mouth = Says;
            joyFor -= dt;
            yawnAge += dt;
            shoutIn -= dt;
            if (dying) { eyes = deadFor > 0.18f ? 1 : 0; mouth = deadFor < 0.5f ? 0.8f : 0.3f; }
            else if (act != null && actFlinch) { eyes = 0.72f; mouth = 0.45f; }
            else if (joyFor > 0) { eyes = joyFor > 0.4f ? 1 : 0; mouth = 0.5f; } // зажмурился от счастья, потом смотрит на того, кто погладил
            else if (yawnAge < YawnTime)
            {
                // Рот открывается медленно, а захлопывается быстро
                float u = yawnAge / YawnTime, wide = u < 0.6f ? Mathf.Sin(u / 0.6f * Mathf.PI * 0.5f) : Mathf.Max(0, 1 - (u - 0.6f) / 0.25f);
                mouth = wide * 1.15f;
                eyes = 0.8f * wide;
            }
            else if (napping) mouth = 0.03f + 0.05f * Mathf.Sin(gaitTime / gait.Time * Mathf.PI * 2);
            else if (maw >= 0 && act != null && act == roar)
            {
                // Рык: до него пасть сжата и глаза прищурены, потом распахнута до самого конца и дрожит
                float after = actTime - actHit;
                mouth = after < -0.12f ? 0 : after > (act.Time - actHit) * 0.82f ? 0.2f : 0.92f + 0.08f * Mathf.Sin(actTime * 46);
                eyes = after < -0.12f ? 0.5f : 0.22f;
            }
            else if (maw >= 0 && shoutIn > 0.02f && shoutIn < 0.5f) mouth = 0.85f; // замах с открытой пастью, в миг удара она захлопывается
            else if (maw < 0 && shoutIn > -0.2f && shoutIn < 0.1f) mouth = shoutWide;
            else if (idling && act == eat) mouth = 0.28f + 0.3f * Mathf.Sin(actTime * 12); // жуёт
            else if (maw >= 0) mouth = Mathf.Max(mouth, 0.07f + 0.05f * Mathf.Sin(mawBeat += dt * 2.2f)); // тяжело дышит
            shut = Mathf.Lerp(shut, eyes, 1 - Mathf.Exp(-dt * 15));
            open = Mathf.Lerp(open, mouth, 1 - Mathf.Exp(-dt * 24));
            float lid = (lidsR >= 0 ? wink : maw >= 0 ? BeastLids : wink) * Mathf.Max(blink, shut);
            if (lids >= 0) SetPose(lids, model.Bones[lids].Rest * Quaternion.Euler(lid, 0, 0));
            if (lidsR >= 0) SetPose(lidsR, model.Bones[lidsR].Rest * Quaternion.Euler(lid, 0, 0));
            if (maw >= 0) SetPose(maw, model.Bones[maw].Rest * Quaternion.Euler(Look.Maw * open, 0, 0));
            if (lips >= 0) SetPose(lips, model.Bones[lips].Rest * Quaternion.Euler(MouthOpen * open, 0, 0));
        }

        /// <summary>Закрыты ли веки через age секунд после начала моргания: вниз быстро, вверх медленнее.</summary>
        public static float Blink(float age) { return age < 0.06f ? age / 0.06f : age < 0.1f ? 1 : Mathf.Max(0, 1 - (age - 0.1f) / 0.12f); }

        // ---------- Место и довороты ----------

        void Place(float dt, V2 pos, float time)
        {
            float y = Look.Floats && !dying ? 0.12f + Mathf.Sin(time * 2.6f + pos.x) * 0.1f : 0;
            y += Floor;
            float sits = Doze * Doze * (3 - 2 * Doze); // уснувший летун спускается на землю
            if (Look.Hover > 0) y += Look.Hover * size * Grown * (dying ? Mathf.Max(0, 1 - deadFor * deadFor * 5) : 1);
            if (Look.Lift > 0) y = dying ? Look.Lift * Mathf.Max(0, 1 - deadFor * deadFor * 5) : (Look.Lift + Mathf.Sin(time * 1.7f) * 0.07f) * (1 - sits);
            if (soilIn > 0)
            {
                soilIn = Mathf.Max(0, soilIn - dt);
                float u = soilIn / SoilTime;
                y -= Tall * 1.05f * u * u;
            }
            float scale = size * Grown;
            if (bornIn > 0)
            {
                bornIn = Mathf.Max(0, bornIn - dt);
                float u = 1 - bornIn / bornFor;
                scale *= Mathf.Max(0.05f, u * (1 + Mathf.Sin(u * Mathf.PI) * 0.35f));
            }
            if (dying && !Rests && !melts && deadFor > 1.15f) y -= (deadFor - 1.15f) * (0.6f + model.Height * 0.5f); // тело уходит в землю
            kick = Mathf.MoveTowards(kick, 0, dt * 7);
            var t = Go.transform;
            shove = shove * Mathf.Exp(-dt * 11);
            Vector3 aside = shove + Berth;
            if (slideIn > 0)
            {
                slideIn = Mathf.Max(0, slideIn - dt);
                float u = slideIn / SlideTime;
                aside = aside + slide * (u * u * (3 - 2 * u));
            }
            if (melts && !topples)
            {
                // Короткий полёт по дуге, потом тело лежит и тает
                float u = Mathf.Clamp01(deadFor / 0.32f), far = Mathf.Clamp(1.15f / Mathf.Max(0.6f, Tall), 0.15f, 1.2f);
                if (bursts && Look.Ends == Ending.Wisps) { y += deadFor * 0.9f; far *= 0.4f; }
                aside = Berth + blow * (far * (1 - (1 - u) * (1 - u)));
                y += far * 0.9f * u * (1 - u);
                if (bursts) scale *= 1 + 0.2f * Melted; // раздувается и лопается
            }
            float twirl = 0;
            if (hopFor > 0)
            {
                hopAge += dt;
                float u = hopAge / hopFor;
                if (u >= 1 || dying) hopFor = 0; else y += hopHigh * 4 * u * (1 - u);
            }
            if (twirlFor > 0)
            {
                twirlAge += dt;
                float u = twirlAge / twirlFor;
                if (u >= 1 || dying) twirlFor = 0; else twirl = 360 * twirlTurns * (u < 0.85f ? u / 0.925f : 1 - (1 - u) * (1 - u) / (0.15f * 1.85f)); // разгон сразу, остановка плавная
            }
            t.position = new Vector3(pos.x + aside.x, y, pos.y + aside.z);
            stooped = Mathf.Lerp(stooped, dying ? 0 : Stoop, 1 - Mathf.Exp(-dt * (dying ? 4 : 9)));
            t.rotation = Quaternion.Euler(stooped + (dying ? 0 : kick * -7), facing + twirl, dying ? 0 : roll) * Heel;
            if (bursts && dying && Look.Ends != Ending.Wisps && blow.sqrMagnitude > 0.01f)
            {
                float over = 50 * Mathf.Clamp01(deadFor / 0.24f) * Mathf.Deg2Rad;
                t.rotation = Quaternion.FromToRotation(Vector3.up, Vector3.up * Mathf.Cos(over) + blow.normalized * Mathf.Sin(over)) * t.rotation;
            }
            float squash = dying ? 0 : kick * 0.07f;
            t.localScale = new Vector3(scale * (1 + squash), scale * (1 - squash), scale * (1 + squash));
        }

        void Aim(float dt)
        {
            aim = Mathf.Lerp(aim, act != null && !actFlinch ? aimWant : 0, 1 - Mathf.Exp(-dt * 14));
            if (spine < 0 || Mathf.Abs(aim) < 0.5f) return;
            // Поворот вокруг вертикали персонажа, пересчитанный в оси родительской кости
            Quaternion parent = Quaternion.identity;
            for (int p = model.Bones[spine].Parent; p >= 0; p = model.Bones[p].Parent) parent = Pose(p) * parent;
            SetPose(spine, Quaternion.Inverse(parent) * Quaternion.Euler(0, aim, 0) * parent * Pose(spine));
        }

        Quaternion Pose(int i) { i *= 4; return new Quaternion(pose[i], pose[i + 1], pose[i + 2], pose[i + 3]); }
        void SetPose(int i, Quaternion q) { i *= 4; pose[i] = q.x; pose[i + 1] = q.y; pose[i + 2] = q.z; pose[i + 3] = q.w; }

        // ---------- Плащи и волосы ----------

        /// <summary>Конец цепи не проваливается сквозь землю, а ложится и волочится. high — высота её начала в длинах звена.</summary>
        static Vector3 Trail(Vector3 dir, Vector3 back, float high)
        {
            high = Mathf.Clamp(high - 0.08f, 0, 1);
            if (-dir.y <= high) return dir;
            var flat = new Vector3(dir.x + back.x * 0.05f, 0, dir.z + back.z * 0.05f);
            float far = flat.magnitude;
            flat = (far < 0.01f ? back : flat * (1 / far)) * Mathf.Sqrt(1 - high * high);
            return new Vector3(flat.x, -high, flat.z);
        }

        void Springs(float dt)
        {
            if (springs.Length == 0) return;
            var t = Go.transform;
            Vector3 origin = t.position;
            Quaternion body = t.rotation;
            Vector3 back = body * new Vector3(0, 0, -1);
            for (int c = 0; c < chain.Length; c++)
            {
                int i = chain[c];
                Bone b = model.Bones[i];
                Vector3 local = b.Parent < 0 ? b.At + root * model.RootScale : b.At;
                float size = this.size * big[i];
                at[i] = b.Parent < 0 ? origin + body * (local * this.size) : at[b.Parent] + world[b.Parent] * (local * (this.size * big[b.Parent]));
                Quaternion up = b.Parent < 0 ? body : world[b.Parent];
                world[i] = up * Pose(i);
                if (!b.Spring) continue;

                Vector3 rest = world[i] * (b.Tip * size);
                float length = rest.magnitude;
                bool hangs = b.Limit >= 180; // цепь висит отвесно, как бы ни повернулась рука
                Vector3 goal = at[i] + (hangs ? new Vector3(0, -length, 0) : rest);
                if (!springsReady || (tip[i] - goal).sqrMagnitude > length * length * 6) { tip[i] = goal; tipSpeed[i] = Vector3.zero; }
                // Два коротких шага устойчивее одного длинного
                float h = dt * 0.5f;
                for (int k = 0; k < 2; k++)
                {
                    tipSpeed[i] = (tipSpeed[i] + (goal - tip[i]) * (b.Stiffness * h) + new Vector3(0, -b.Weight * 6 * h, 0)) * Mathf.Exp(-b.Damping * h);
                    tip[i] = tip[i] + tipSpeed[i] * h;
                }
                Vector3 dir = tip[i] - at[i];
                // Ткань не проходит сквозь ноги
                float into = -Vector3.Dot(dir, back) - 0.02f * length;
                if (into > 0 && !hangs) dir = dir + back * into;
                dir = dir.normalized;
                if (hangs) dir = Trail(dir, back, (at[i].y - origin.y) / length);
                Vector3 straight = rest * (1f / length);
                float cos = Vector3.Dot(dir, straight), most = Mathf.Cos(b.Limit * Mathf.Deg2Rad);
                if (cos < most && !hangs)
                {
                    Vector3 side = (dir - straight * cos).normalized;
                    dir = straight * most + side * Mathf.Sqrt(1 - most * most);
                }
                if (cloak >= 0 && i >= cloak && i <= cloak + 2)
                {
                    Vector3 calm, waved;
                    float half = Billow(i, dir, length, origin.y, out calm, out waved) * Mathf.Deg2Rad * 0.5f, s = Mathf.Sin(half);
                    // Ткань легла на препятствие: скорость в его сторону гаснет, иначе плащ потом дёрнется
                    Vector3 push = calm - dir;
                    float against = Vector3.Dot(tipSpeed[i], push);
                    if (against < 0 && push.sqrMagnitude > 0.0001f) tipSpeed[i] = tipSpeed[i] - push * (against / push.sqrMagnitude * 0.5f);
                    tip[i] = at[i] + calm * length;
                    world[i] = new Quaternion(waved.x * s, waved.y * s, waved.z * s, Mathf.Cos(half)) * Quaternion.FromToRotation(straight, waved) * world[i];
                    SetPose(i, Quaternion.Inverse(up) * world[i]);
                    continue;
                }
                tip[i] = at[i] + dir * length;
                world[i] = Quaternion.FromToRotation(straight, dir) * world[i];
                SetPose(i, Quaternion.Inverse(up) * world[i]);
            }
            springsReady = true;
        }

        /// <summary>Каким светом горят трещины рассыпающегося тела.</summary>
        static Color Heat(Ending of)
        {
            switch (of)
            {
                case Ending.Embers: return new Color(1f, 0.36f, 0.06f, 0);
                case Ending.Ice: return new Color(0.45f, 0.85f, 1f, 0);
                case Ending.Bones: return new Color(0.35f, 1f, 0.55f, 0);
                case Ending.Wisps: return new Color(0.55f, 1f, 0.95f, 0);
                case Ending.Shell: return new Color(1f, 0.66f, 0.26f, 0);
                case Ending.Petals: return new Color(0.75f, 1f, 0.35f, 0);
                default: return new Color(1f, 0.76f, 0.34f, 0);
            }
        }

        void Flash(float dt)
        {
            float gone = Melted;
            if (gone > 0)
            {
                // Прозрачность оттенка говорит шейдеру, какая часть тела ещё на месте
                Color left = gildTint; left.a = 1 - gone;
                Color lit = gild.a > 0.02f ? gild : Heat(Look.Ends); // чем светятся трещины
                Gfx.Color(look, left, lit);
                if (gone > 0.4f) Cast(false);
                return;
            }
            numb -= dt;
            if (frost != frostTo)
            {
                frost = Mathf.MoveTowards(frost, frostTo, dt * (frostTo > frost ? 5 : 1.5f));
                if (!tinted) Tone();
            }
            if (flash > 0)
            {
                flash = Mathf.Max(0, flash - dt * 8);
                // Сила меньше нуля: вспыхивают прежде всего края, и тело не превращается в белое пятно
                Color f = flashColor; f.a = -flash * Mathf.Lerp(0.95f, 0.36f, (model.Height * size - 1.4f) / 2.4f); // хозяина бьют пятеро разом: чем больше тело, тем слабее вспышка
                Gfx.Color(look, Rimed, f);
                tinted = true;
            }
            else if (tinted)
            {
                Tone();
                tinted = false;
            }
        }
    }
}
