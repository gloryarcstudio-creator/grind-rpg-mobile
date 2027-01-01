using Ember.Core;
using UnityEngine;

namespace Ember.Game
{
    /// <summary>Общие материалы, создание объектов с мешем и общие для всех шейдеров значения.</summary>
    public static class Gfx
    {
        /// <summary>Lit — персонажи и предметы, Leaves — деревья: качаются на ветру и растворяются перед отрядом,
        /// Embers — деревья Огненной горы и погоста: светятся и тоже растворяются, Flat — круги на земле, Shine — то же, но светится.</summary>
        public static Material Lit, Leaves, Embers, Flat, Shine, Ground, Grass, Particles;
        /// <summary>Solid — дома, ворота, статуи и камни, которые светятся, Firm — такие же, но с тканью и ветками на ветру.
        /// Они растворяются только там, где за ними боец (Gaps.cs), остальных показывает силуэт. Ours и Theirs — силуэты своих и чужих.</summary>
        public static Material Solid, Firm, Ours, Theirs;
        /// <summary>Контур вокруг фигуры (EmberInk): свои, враги и житель, который ждёт разговора.</summary>
        public static Material InkOurs, InkTheirs, InkAsks;
        /// <summary>Заклинания: Bloom — терновник, лёд и земля, растут и вянут, Ghost — прозрачные серпы и ветер, Blaze — пламя (Strikes.cs), Whirl — вихрь, Shroud — саван (Souls.cs).</summary>
        public static Material Bloom, Ghost, Blaze, Whirl, Shroud, Trail, Peril, Pool, Fire, Slash;
        /// <summary>Сам ничего не рисует, только отбрасывает тень (EmberCaster).</summary>
        public static Material Caster;
        /// <summary>Порядок: сначала то, что заслоняет, поверх него силуэты, потом бойцы и земля. Так силуэт не проступает ни сквозь землю, ни сквозь самого бойца.</summary>
        const int Cover = 2000, Behind = 2010, Open = 2020;
        static MaterialPropertyBlock block;
        static readonly int TintId = Shader.PropertyToID("_Tint"), FlashId = Shader.PropertyToID("_Flash"), HolePosId = Shader.PropertyToID("_HolePos"),
            FireId = Shader.PropertyToID("_Fire"), FireColorId = Shader.PropertyToID("_FireColor"), WindId = Shader.PropertyToID("_Wind"),
            GapId = Shader.PropertyToID("_Gap"), GapLeanId = Shader.PropertyToID("_GapLean"), EdgeId = Shader.PropertyToID("_Edge"), OwnId = Shader.PropertyToID("_Own"), CloudId = Shader.PropertyToID("_Cloud"), FloorId = Shader.PropertyToID("_Floor");

        public static void Init()
        {
            Lit = Load("EmberLit");
            Lit.renderQueue = Open;
            Solid = Load("EmberLit");
            Solid.renderQueue = Cover;
            Firm = Load("EmberLit");
            Firm.SetFloat("_Sway", 1f);
            Firm.renderQueue = Cover;
            Leaves = Load("EmberLit");
            Leaves.SetFloat("_Hole", 1f);
            Leaves.SetFloat("_Sway", 1f);
            Leaves.enableInstancing = true;
            Leaves.renderQueue = Cover;
            Embers = Load("EmberLit");
            Embers.SetFloat("_Hole", 1f);
            Embers.enableInstancing = true;
            Embers.renderQueue = Cover;
            Ours = Load("EmberVeil");
            Ours.renderQueue = Behind;
            Theirs = Load("EmberVeil");
            Theirs.renderQueue = Behind;
            Theirs.SetFloat("_Foe", 1f);
            InkOurs = Ink(1);
            InkTheirs = Ink(2);
            InkAsks = Ink(3);
            Bloom = Load("EmberBloom");
            Bloom.renderQueue = Open;
            Ghost = Load("EmberGhost");
            Blaze = Load("EmberGhost");
            Blaze.SetFloat("_Burn", 1f);
            Whirl = Load("EmberGhost");
            Whirl.SetFloat("_Burn", 2f);
            Shroud = Load("EmberGhost");
            Shroud.SetFloat("_Burn", 3f);
            Trail = Load("EmberTrail");
            Peril = Load("EmberPeril");
            Pool = Load("EmberPool");
            Fire = Load("EmberBlaze"); // листы живого пламени, см. Flame.cs
            Caster = Load("EmberCaster");
            Slash = Load("EmberSlash"); // следы ударов, см. Strikes.cs
            Flat = Load("EmberFlat");
            Shine = Load("EmberFlat");
            Shine.SetFloat("_Add", 1f);
            Ground = Load("EmberGround");
            Grass = Load("EmberGrass");
            Ground.renderQueue = Grass.renderQueue = Open;
            Particles = Load("EmberParticles");
            Particles.SetTexture("_MainTex", Resources.Load<Texture2D>("Models/env/particles"));
            Ground.SetTexture("_Detail", Resources.Load<Texture2D>("Models/env/detail"));
            Ground.SetTexture("_Soil", Resources.Load<Texture2D>("Models/env/soil"));
            Ground.SetTexture("_Lava", Resources.Load<Texture2D>("Models/env/lava"));
            Shader.SetGlobalTexture("_Shade", Resources.Load<Texture2D>("Models/env/lava"));
            Shader.SetGlobalTexture("_Matter", Resources.Load<Texture2D>("Models/env/matter"));
            Shader.SetGlobalTexture("_Scar", Resources.Load<Texture2D>("Models/env/scar"));
            foreach (var m in new[] { Solid, Firm, Leaves, Embers }) m.SetFloat("_Cover", 1f);
            Grain(Quality.Level != Quality.Fast);
            block = new MaterialPropertyBlock();
        }

        /// <summary>Рисунок камня, дерева, ткани и кости на предметах и постройках (art/matter.py, EmberMatter). На слабом телефоне его нет.</summary>
        public static void Grain(bool on)
        {
            if (Lit != null) foreach (var m in new[] { Lit, Solid, Firm, Leaves }) m.SetFloat("_Grain", on ? 1f : 0f);
        }

        static readonly System.Collections.Generic.Dictionary<string, Material> painted = new System.Collections.Generic.Dictionary<string, Material>();

        static Texture2D kit, wear;

        /// <summary>Материал героя или босса с его рисованной текстурой (Resources/Skins, делают art/skins.py и kit.py), у героя там же лист снаряжения, один на всех. kit — вещь сама по себе. У кого рисунка нет, тому общий. solid — стоит на месте и заслоняет других.</summary>
        public static Material Painted(string model, bool solid)
        {
            Material plain = solid ? Solid : Lit, m;
            string key = solid ? model + " solid" : model;
            if (painted.TryGetValue(key, out m)) return m;
            var picture = Resources.Load<Texture2D>("Skins/" + model);
            m = plain;
            if (picture != null)
            {
                m = Load("EmberLit");
                m.renderQueue = solid ? Cover : Open;
                if (solid) m.SetFloat("_Cover", 1f);
                m.SetTexture("_Skin", picture);
                // второй лист, для надетого: у героев снаряжение, у остальных шапки, платки, поклажа и флаги (на нём же куры посёлков)
                bool worn = model == "kit" || model.StartsWith("hero_", System.StringComparison.Ordinal);
                if (worn && kit == null) kit = Resources.Load<Texture2D>("Skins/kit");
                if (!worn && wear == null) wear = Resources.Load<Texture2D>("Skins/wear");
                Texture2D second = worn ? kit : wear;
                if (second != null) m.SetTexture("_Kit", second);
            }
            return painted[key] = m;
        }

        /// <summary>Материал для вещи самой по себе: с рисунком общего листа (kit или wear), а на слабом телефоне и без развёртки обычный.</summary>
        public static Material Dress(StaticModel thing, string sheet)
        {
            return thing.Paint != null && Quality.Level != Quality.Fast ? Painted(sheet, false) : Lit;
        }

        static Material Ink(int who)
        {
            Material m = Load("EmberInk");
            m.SetFloat("_Who", who);
            m.renderQueue = Open + 5;
            return m;
        }

        public static Material Load(string shader) { return new Material(Resources.Load<Shader>("Shaders/" + shader)); }

        public static MeshRenderer Make(string name, Mesh mesh, Material mat, Transform parent, bool shadows = true)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = go.AddComponent<MeshRenderer>();
            r.sharedMaterial = mat;
            r.shadowCastingMode = shadows ? UnityEngine.Rendering.ShadowCastingMode.On : UnityEngine.Rendering.ShadowCastingMode.Off;
            r.receiveShadows = shadows;
            return r;
        }

        /// <summary>tint — множитель цвета, его альфа меньше единицы растворяет тело кусками. flash — цвет поверх, сила в альфе.</summary>
        public static void Color(Renderer r, Color tint, Color flash)
        {
            block.SetColor(TintId, tint);
            block.SetColor(FlashId, flash);
            r.SetPropertyBlock(block);
        }

        /// <summary>
        /// Откуда камере нужен просвет сквозь кроны, wide — его радиус. spare больше нуля — камера у самой земли: растворяется всё,
        /// что стоит между ней и точкой p, а не только кроны, но последние spare метров перед точкой остаются целыми, а у живых на alive метров больше.
        /// </summary>
        public static void HoleAt(Vector3 p, float wide = 1.9f, float spare = 0, float alive = 0)
        {
            clear = spare;
            kept = alive;
            Shader.SetGlobalVector(HolePosId, new Vector4(p.x, p.y + 0.8f, p.z, wide));
        }

        /// <summary>Просветы в крышах, по одному на бойца: середина на экране, единица на радиус, расстояние до камеры. Пустые места — нули.</summary>
        public static void Gaps(Vector4[] all, float lean) { Shader.SetGlobalVectorArray(GapId, all); Shader.SetGlobalFloat(GapLeanId, lean); }

        /// <summary>Камера у самой земли: перед ней и так растворяется всё.</summary>
        public static bool Low { get { return clear > 0; } }

        /// <summary>Земля под ногами спокойнее бойцов: камни мостовой и плитку тянет к цвету дороги. calm — насколько, от 0 до 1.</summary>
        public static void Floor(Color road, float calm) { Shader.SetGlobalVector(FloorId, new Vector4(road.r, road.g, road.b, calm)); }

        static float clear, kept;
        /// <summary>Тёплый свет ближайшего очага.</summary>
        public static void FireAt(Vector3 p, float radius, Color color) { Shader.SetGlobalVector(FireId, new Vector4(p.x, p.y, p.z, radius)); Shader.SetGlobalVector(FireColorId, new Vector4(color.r, color.g, color.b, 1)); }
        /// <summary>Контровой свет: обводит края бойцов, зверей и вещей из Lit, чтобы они не сливались с землёй. lift больше нуля подсвечивает самих бойцов, меньше нуля уводит контур набок: так светят на помосте.</summary>
        public static void Edge(Color light, float power, float lift) { Shader.SetGlobalVector(EdgeId, new Vector4(light.r * power, light.g * power, light.b * power, lift)); }
        /// <summary>
        /// Живые сохраняют свои цвета: свет земли красит их только отчасти. light — весь свет вокруг, keep — какую часть его окраски снять.
        /// </summary>
        public static void Own(Color light, float keep)
        {
            float grey = light.r * 0.3f + light.g * 0.59f + light.b * 0.11f;
            Shader.SetGlobalVector(OwnId, new Vector4(Bleach(grey, light.r) * keep, Bleach(grey, light.g) * keep, Bleach(grey, light.b) * keep, 0));
        }

        static float Bleach(float grey, float c) { return Mathf.Clamp(grey / Mathf.Max(0.01f, c), 0.6f, 1.7f) - 1; }

        /// <summary>Тени облаков: куда они уплыли и насколько густы. gust — куда добежал порыв ветра.</summary>
        public static void Cloud(Vector2 drift, float power, float gust) { Shader.SetGlobalVector(CloudId, new Vector4(drift.x, drift.y, power, gust)); }

        public static void Wind(float time, float power) { Shader.SetGlobalVector(WindId, new Vector4(time, power, clear, kept)); }
        static V2[] berths = new V2[64];
        /// <summary>Где враг стоит на экране: длинный зверь в драке чуть отступает от своего места, см. Berth.cs.</summary>
        public static V2 Stands(Enemy e) { return e.Index < berths.Length ? e.Pos + berths[e.Index] : e.Pos; }
        public static void Stand(Enemy e, Vector3 aside)
        {
            if (e.Index >= berths.Length) System.Array.Resize(ref berths, e.Index + 64);
            berths[e.Index] = new V2(aside.x, aside.z);
        }

        public static Vector3 W(V2 p, float y = 0f) { return new Vector3(p.x, y, p.y); }
    }
}
