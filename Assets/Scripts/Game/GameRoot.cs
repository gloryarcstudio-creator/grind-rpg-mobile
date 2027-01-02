using System.Collections.Generic;
using Ember.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Точка входа. Сама создаётся при запуске любой сцены: собирает камеру, свет, мир и интерфейс,
    /// крутит логику World и превращает её события в картинку и звук.
    /// </summary>
    public partial class GameRoot : MonoBehaviour
    {
        const string SaveKey = "ember.save", FogKey = "ember.fog", MuteKey = "ember.mute", MusicKey = "ember.music", SoundKey = "ember.sound", FastKey = "ember.fast";

        World world;
        Camera cam;
        Scenery scenery;
        Lairs lairs;
        Vista vista;
        Tread tread;
        Birds birds;
        Fishes fishes;
        Daylight daylight;
        Fx fx;
        Mending mending;
        Thicket thicket;
        readonly Gaps gaps = new Gaps();
        Gains gains;
        Bars bars;
        Hud hud;
        Sfx sfx;
        Music music;
        Trail trail;
        Warm warm;
        V2 seenFrom;
        Spots spots;
        Guide guide;
        Altar altar;
        Giant giant;
        Podium podium;
        Villagers villagers;
        Hamlets hamlets;
        Raiders raiders;
        Camps camps;
        Grove grove;
        Spire spire;
        Sights sights;
        Notices notices;
        Transform stage;
        Actor[] enemies;
        Captives captives;
        bool[] unseen; // враг лежал, когда отряд был рядом, а тела ещё нет: появится на глазах, а не разом
        Actor pet;
        string petId;
        float petTrail;
        readonly Dictionary<Unit, Actor> heroes = new Dictionary<Unit, Actor>();
        readonly List<Unit> gone = new List<Unit>();
        readonly GearDef[] outfit = new GearDef[3]; // какие вещи были надеты кадр назад
        int wornSet;
        bool flaunt;
        float barHigh;
        Attire attire;
        float saveIn = 2, diskIn = 30, dayIn, shake, felt, time, hitStop, calm;
        bool toldTomorrow, toldVenom, toldPot, toldQuake;
        readonly HashSet<string> met = new HashSet<string>(); // боссы, чей выход уже показан
        readonly Dictionary<string, int> cues = new Dictionary<string, int>(); // сколько раз приём уже объясняли
        float slowmo, struck, stirred, risen, duelZoom, view = ViewAlone;
        /// <summary>Сколько метров земли видно по ширине экрана: одному герою, полному отряду, в бою с боссом и в сценах.</summary>
        const float ViewAlone = 6.4f, ViewFull = 7.4f, ViewDuel = 8.8f, ViewScene = 8.1f;
        V2 duelShift;
        bool flip;
        Vector3 focus, eye; // за кем идёт камера и куда она смотрит на самом деле: при облёте это разные места
        static readonly Color WantedTint = new Color(1f, 0.84f, 0.78f, 1), WantedGlow = new Color(0.62f, 0.1f, 0.04f, 0.1f);
        bool dirty, wasAtPortal, wasAtTree, wasAtTower, wasAtBoard, aloft;
        /// <summary>Души прилетают одна за другой: каждая следующая звенит чуть выше.</summary>
        int soulRow;
        float soulIn;
        /// <summary>Подошёл к самому стволу — открывается окно Древа.</summary>
        const float TreeTouch = 1.75f;
        Light sun;
        readonly List<CanvasScaler> scalers = new List<CanvasScaler>();
        Vector2 screen;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            var go = new GameObject("Game");
            DontDestroyOnLoad(go);
            go.AddComponent<GameRoot>();
        }

        /// <summary>Показывать ли заставку с названием. Проверочные сценарии её пропускают.</summary>
        public static bool Titled = true;
        Curtain curtain;

        void Awake()
        {
            Screen.sleepTimeout = SleepTimeout.NeverSleep;
            Phone.Init();
            BuildCameraAndLight();
            DrawCurtain(PlayerPrefs.GetInt(LandKey, 0));
            opening = Open();
            // Карта считается отдельно от картинки. Где потоков нет, она построится по дороге
            try { new System.Threading.Thread(() => { Map whole = Map.Whole; }) { IsBackground = true }.Start(); ahead = true; }
            catch (System.PlatformNotSupportedException) { ahead = false; }
        }

        const string LandKey = "ember.land", TipKey = "ember.tip";
        /// <summary>Столько секунд подряд строится мир, прежде чем экран загрузки перерисуется.</summary>
        const float OpenSlice = 0.025f;
        IEnumerator<float> opening;
        bool ahead;

        /// <summary>Закрывает всё картиной этой земли. Совет каждый раз следующий.</summary>
        void DrawCurtain(int land)
        {
            curtain = new Curtain(transform, land, PlayerPrefs.GetInt(TipKey, 0));
            PlayerPrefs.SetInt(TipKey, curtain.NextTip);
        }

        /// <summary>Строит игру по частям и отдаёт готовую долю. Первым кадром телефон показывает картину с названием.</summary>
        IEnumerator<float> Open()
        {
            yield return 0;
            Gfx.Init();
            yield return 0.03f;
            sfx = new Sfx(gameObject);
            music = new Music(gameObject);
            yield return 0.06f;
            int silent = PlayerPrefs.GetInt(MuteKey, 0); // раньше выключатель был один на всё
            SetMusic(PlayerPrefs.GetInt(MusicKey, 1 - silent) == 1);
            SetSound(PlayerPrefs.GetInt(SoundKey, 1 - silent) == 1);
            if (FindAnyEventSystem() == null)
            {
                var es = new GameObject("EventSystem");
                es.transform.SetParent(transform, false);
                es.AddComponent<EventSystem>();
                es.AddComponent<StandaloneInputModule>();
            }
            for (float wait = 0.06f; ahead && !Map.Ready; wait += 0.002f) yield return Mathf.Min(0.2f, wait);
            for (var part = Raise(PlayerPrefs.GetString(SaveKey, ""), PlayerPrefs.GetString(FogKey, ""), 2.5f); part.MoveNext();) yield return 0.2f + 0.8f * part.Current;
            if (PlayerPrefs.GetInt(Checkup.Key, 0) == 1) { PlayerPrefs.DeleteKey(Checkup.Key); StartCheckup(); }
            else if (Titled) ShowFront();
        }

        Checkup checkup;

        /// <summary>Проверка идёт в новом мире, а прогресс игрока ждёт её конца в сохранении.</summary>
        void StartCheckup()
        {
            Save();
            checkup = null;
            StartWorld("", "");
            checkup = new Checkup(world, hud, NewCanvas("Checkup", 50), () => EndCheckup(false));
        }

        void EndCheckup(bool show)
        {
            Checkup done = checkup;
            done.Stop();
            checkup = null;
            StartWorld(PlayerPrefs.GetString(SaveKey, ""), PlayerPrefs.GetString(FogKey, ""));
            if (show) hud.OpenReport(done.Brief, done.Report);
        }

        void ShowFront()
        {
            world.Muster();
            hud.OpenFront();
            hud.Returning = greet && hud.HasNews; // после долгого перерыва заставка переходит в рассказ о том, что случилось
            greet = false;
            PlaceCamera(0);
        }

        // Запас по громкости: музыка, фон и десяток ударов разом не должны хрипеть
        void SetMusic(bool on) { music.Volume = on ? 0.62f : 0; PlayerPrefs.SetInt(MusicKey, on ? 1 : 0); }
        void SetSound(bool on) { sfx.Volume = on ? 0.68f : 0; music.AmbientVolume = on ? 0.85f : 0; PlayerPrefs.SetInt(SoundKey, on ? 1 : 0); }

        static readonly Quaternion SunAt = Quaternion.Euler(46, 40, 0), LookDown = Quaternion.Euler(LookPitch, 0, 0);
        const float LookPitch = 53, FrontPitch = 27, FrontWide = 5.1f;

        static EventSystem FindAnyEventSystem() { return EventSystem.current; }

        void BuildCameraAndLight()
        {
            foreach (var c in Camera.allCameras) c.gameObject.SetActive(false);
            var cg = new GameObject("Camera");
            cg.transform.SetParent(transform, false);
            cam = cg.AddComponent<Camera>();
            cam.fieldOfView = View;
            cam.nearClipPlane = 5;
            cam.farClipPlane = 60;
            cam.clearFlags = CameraClearFlags.SolidColor;
            cg.AddComponent<AudioListener>();
            cg.transform.rotation = LookDown;

            var lg = new GameObject("Sun");
            lg.transform.SetParent(transform, false);
            sun = lg.AddComponent<Light>();
            sun.type = LightType.Directional;
            sun.shadowStrength = 0.9f;
            lg.transform.rotation = SunAt;

            RenderSettings.ambientMode = UnityEngine.Rendering.AmbientMode.Trilight;
            RenderSettings.fog = false;
            QualitySettings.shadowProjection = ShadowProjection.StableFit;
            QualitySettings.shadowCascades = 0;
            QualitySettings.shadowDistance = 42;
            QualitySettings.vSyncCount = 0;
            Quality.Init(sun);
        }

        /// <summary>Сохранение, с которого начался этот мир.</summary>
        string born, bornFog;

        /// <summary>Собирает мир заново за один кадр: другой язык, новый круг, проверка. Пустое сохранение означает новую игру.</summary>
        void StartWorld(string save, string fog) { for (var part = Raise(save, fog, 0.35f); part.MoveNext();) { } }

        /// <summary>Новая игра: тот же экран загрузки, что при запуске, а за ним чистый мир.</summary>
        IEnumerator<float> Afresh(int vip, int daily)
        {
            for (var part = Raise("", "", 0.35f); part.MoveNext();) yield return part.Current;
            world.KeepVip(vip, daily);
            hud.Refresh();
        }

        /// <summary>Собирает мир по частям, early — сколько секунд готовить заранее то, что понадобится в первые минуты.</summary>
        IEnumerator<float> Raise(string save, string fog, float early)
        {
            yield return 0;
            born = save;
            bornFog = fog;
            int seed = System.Environment.TickCount;
            Map whole = Map.Whole;
            yield return 0.1f;
            world = new World(seed);
            bool loaded = world.Load(save, Now());
            if (!loaded && !string.IsNullOrEmpty(save)) world = new World(seed); // сохранение могло прочитаться наполовину
            world.FallTime = 25; // поднимает отряд сам разбор боя, а это запас, если он почему-то не открылся
            world.SetDay(Today());
            world.Fast = Purchases.Test && PlayerPrefs.GetInt(FastKey, 0) == 1;
            world.Events.Clear();
            greet = Missed;
            toldTomorrow = false;
            toldVenom = toldPot = toldQuake = false;
            toldHabit = new bool[4];
            met.Clear();
            aloft = false;
            slowmo = 0;
            duelShift = new V2(0, 0);
            fightLean = fightRest = 0;

            Mood.Of(world.Circle).Apply(sun, cam);
            wasAtPortal = false;
            wasAtTree = wasAtTower = wasAtBoard = true; // после загрузки у самого ствола окно само не открывается

            if (stage != null) { Destroy(stage.gameObject); Resources.UnloadUnusedAssets(); }
            heroes.Clear();
            attire = new Attire(world);
            wornSet = int.MinValue;
            flaunt = false;
            for (int i = 0; i < outfit.Length; i++) outfit[i] = null;
            pet = null;
            petId = null;
            scalers.Clear();
            hud = null;
            stage = new GameObject("Stage").transform;
            stage.SetParent(transform, false);
            fx = new Fx(stage, cam);
            fx.Pounded = Pounded;
            mending = new Mending(stage, fx.Bits);
            mending.OnStart = () => sfx.Play("heal", world.Pos, 0.9f, 0.5f);
            mending.OnWhole = () => { sfx.Play("heal", world.Pos, 1.3f, 0.6f); foreach (var u in world.Party) { Actor a; if (heroes.TryGetValue(u, out a)) a.Glint(Mending.Green, 0.55f); } };
            thicket = new Thicket(world, fx, sfx, stage);
            gains = new Gains(stage, fx) { OnCaught = Gained };
            scenery = new Scenery(world, stage, fx.Bits);
            for (var part = scenery.Build(); part.MoveNext();) yield return 0.12f + part.Current * 0.5f;
            scenery.Tinder.OnSwing = KindleSwing;
            scenery.Tinder.OnSpark = at => { sfx.Play("spark", world.Pos, 1.15f, 0.8f); sfx.Play("clink", world.Pos, 0.85f, 0.5f); };
            scenery.Gates.OnHeat = at => sfx.Play("inhale", at, 1.1f);
            scenery.Gates.OnCrack = at => { shake = Mathf.Max(shake, 0.7f); sfx.Play("shatter", at); sfx.Play("boom", at, 1f, 0.8f); sfx.Play("rattle", at); };
            scenery.Gates.OnSwing = at => { shake = Mathf.Max(shake, 0.35f); sfx.Play("gate", at); };
            scenery.Gates.OnStop = at => { shake = Mathf.Max(shake, 0.45f); sfx.Play("thud", at, 0.8f); sfx.Play("rubble", at, 0.9f, 0.7f); };
            lairs = new Lairs(world, stage, fx.Bits);
            vista = new Vista(stage);
            tread = new Tread();
            enemies = new Actor[world.Enemies.Count];
            unseen = new bool[world.Enemies.Count];
            colours.Clear();

            yield return 0.63f;
            bars = new Bars(NewCanvas("Bars", 0), cam, stage.Find("Bars"));
            beyond = new Beyond(bars);
            hud = new Hud(world, NewCanvas("Hud", 10)) { Lodge = bars.Place };
            captives = new Captives(world, fx, sfx, stage, hud.Awaits) { OnJoin = at => { Grown(at); sfx.Play("pick", at, 0.8f, 0.6f); } };
            hud.Map.Atlas.Load(loaded ? fog : "");
            hud.OnSound = s => { sfx.Play(s); if (s == "findrare" || s == "findepic" || s == "hero" || s == "star_up") Phone.Feel(s == "findrare" ? Buzz.Light : Buzz.Medium); };
            hud.OnLanguage = () =>
            {
                // Надписи расставлены по всему миру, поэтому сцена строится заново с того же места
                bool atFront = hud.FrontShown;
                // На заставке мир ещё не сдвинулся: берём то же сохранение, с которого он начался, и новости за перерыв не теряются
                string save = atFront ? born : world.Save(Now()), fog = atFront ? bornFog : hud.Map.Atlas.Save();
                Save();
                Phone.NextLanguage();
                StartWorld(save, fog);
                if (atFront) ShowFront(); else hud.OpenSettings();
            };
            hud.OnEarned = Save;
            hud.OnBegin = () => sfx.Play("land");
            hud.OnQuit = () => { Save(); Application.Quit(); };
            hud.OnMusic = () => { SetMusic(music.Volume <= 0); return music.Volume > 0; };
            hud.OnSounds = () => { SetSound(sfx.Volume <= 0); return sfx.Volume > 0; };
            hud.MusicOn = music.Volume > 0;
            hud.SoundOn = sfx.Volume > 0;
            hud.OnReset = () =>
            {
                // VIP куплен за деньги, поэтому новая игра его не стирает
                int vip = world.VipPoints, daily = world.DailyDay;
                var clean = new World(1);
                clean.SetDay(Today());
                clean.KeepVip(vip, daily);
                PlayerPrefs.SetString(SaveKey, clean.Save(Now())); // сразу, чтобы VIP не пропал, если игру тут же закроют
                PlayerPrefs.DeleteKey(FogKey);
                PlayerPrefs.Save();
                Guide.Forget();
                DrawCurtain(0);
                opening = Afresh(vip, daily);
            };
            hud.OnPortal = () => { sfx.Play("portal"); scenery.Portal.Swallow(); };
            hud.OnCheckup = StartCheckup;
            hud.OnFast = () =>
            {
                world.Fast = !world.Fast;
                PlayerPrefs.SetInt(FastKey, world.Fast ? 1 : 0);
                hud.Toast("speed", world.Fast ? Lang.T("Быстрый рост включён") : Lang.T("Обычный темп"),
                    world.Fast ? Lang.T("Наград в ") + Pace.FastGain + Lang.T(" раз больше, враги возвращаются скорее") : Lang.T("Награды и возвращение врагов как в игре"));
            };
            hud.OnVipReset = () => { world.ResetVip(); hud.Refresh(); Save(); };
            hud.OnPack = pack => Purchases.Buy(pack, ok =>
            {
                if (!ok) { sfx.Play("no"); hud.Toast("crystal", Lang.T("Магазин не подключён"), Lang.T("Покупки заработают после настройки App Store и Google Play")); return; }
                world.GrantPack(pack);
                sfx.Play("buy");
                Save(); // покупку записываем сразу
                hud.Bought(pack);
            });
            bars.OnRewardLanded = () => sfx.Play("pick");

            yield return 0.65f;
            trail = new Trail(world, stage);
            hud.Ways = trail.Route;
            spots = new Spots(stage);
            altar = new Altar(world, stage, fx);
            giant = new Giant(stage, fx);
            podium = new Podium(stage, fx);
            podium.OnPerform = (h, a, at) => { V2 from = new V2(a.Go.transform.position.x, a.Go.transform.position.z); Dance(h.Crown, a, 0.95f); fx.CrownOn(h.Crown, from, at, podium.Demo[0].Dir, HeroColor(h.Id)); sfx.Play(CrownSound(h.Crown)); };
            podium.OnLand = (h, from, to, left) => { fx.CrownHit(h.Crown, from, to, left, HeroColor(h.Id)); if (h.Crown == Crown.Quake || h.Crown == Crown.Meteor || h.Crown == Crown.Harvest) podium.Jolt(); };
            podium.OnShow = (id, a, stars) => { HeroDef h = Content.Hero(id); attire.Trial = hud.Trying ? hud.Fitting : null; attire.PutOn(a, h, stars < 0 ? world.StarsOf(h) : stars, world.Party[0].Hero == h && hud.Opened != "hero" && !hud.Feasting, false); attire.Trial = null; }; // на карточке и на празднике герой в своём, как на портрете
            podium.OnRipe = i => { sfx.Play("boon", 0.94f + 0.03f * world.Boons[i]); Phone.Feel(Buzz.Light); };
            podium.OnFed = i => { sfx.Play("gem_place", 0.86f + 0.07f * i); Phone.Feel(Buzz.Light); };
            hud.Podium = podium;
            GameObject barsLook = bars.Root;
            hud.OnStage = on =>
            {
                barsLook.SetActive(!on);
                if (on) { podium.Light(sun, cam); Gfx.Cloud(Vector2.zero, 0, 0); return; }
                Mood.Of(world.Circle).Apply(sun, cam);
                scenery.Relight();
                sun.transform.rotation = SunAt;
            };
            villagers = new Villagers(world, stage, bars, spots) { Aside = p => InLens(p, 1), Antics = Antics };
            hamlets = new Hamlets(world, stage, bars, spots, fx.Bits, sfx) { Aside = p => InLens(p, 1) };
            raiders = new Raiders(world, stage, fx, sfx);
            birds = new Birds(world, stage, sfx);
            fishes = new Fishes(world, stage, fx.Bits, sfx);
            daylight = new Daylight(world, stage, fx.Bits);
            camps = scenery.Camps = new Camps(world, stage, fx.Bits, bars);
            grove = new Grove(world, stage, fx, bars) { OnSoul = () => { hud.SoulPulse(); sfx.Play("soul", 1f + soulRow * 0.08f); soulRow = Mathf.Min(soulRow + 1, 7); soulIn = 1; } };
            spire = new Spire(world, stage, fx, bars);
            sights = new Sights(world, stage, fx, bars);
            notices = new Notices(world, stage, fx, bars);
            hud.OnClimb = () => world.Climb();
            hud.OnDescend = world.LeaveTower;
            hud.OnLine = villagers.Speak;
            hud.OnLips = villagers.Lips;
            hud.OnVoice = who => sfx.Play("talk", Voices[who], 0.8f);
            hud.OnArrive = () => { fx.Ring(hud.FarGoal, Ui.Gold, 2.6f, 0.7f); sfx.Play("pick", 0.8f); };
            hud.OnMeet = e => Bellow(e, 0.45f);
            hud.OnPassage = i => { if (i >= 0) scenery.Gates.Release(i); else Ignite(); };
            hud.OnTitan = () => { if (world.BecomeTitan()) hud.Refresh(); };
            guide = hud.NewGuide();
            focus = eye = Gfx.W(world.Pos);
            seenFrom = new V2(1e6f, 0);
            noted = null;
            PlaceCamera(0);
            warm = new Warm(world, stage, bars, sfx, attire, hamlets.Chores) { Stage = podium.Chores };
            for (var part = warm.Early(early); part.MoveNext();) yield return 0.68f + part.Current * 0.32f;
            // Первая запись самая долгая: пусть пройдёт под экраном загрузки, а не посреди боя
            world.Save(Now());
            hud.Map.Atlas.Save();
        }

        Canvas NewCanvas(string name, int order)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(stage, false);
            var c = go.AddComponent<Canvas>();
            c.renderMode = RenderMode.ScreenSpaceOverlay;
            c.sortingOrder = order;
            var s = go.AddComponent<CanvasScaler>();
            s.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            s.referenceResolution = new Vector2(720, 1280);
            go.AddComponent<GraphicRaycaster>();
            scalers.Add(s);
            screen = Vector2.zero; // разметку пересчитает ближайший кадр
            Layout();
            return c;
        }

        /// <summary>Подстраивает интерфейс под экран: старт, складной телефон, окно редактора.</summary>
        void Layout()
        {
            var now = new Vector2(Screen.width, Screen.height);
            if (now.x == screen.x && now.y == screen.y) return;
            screen = now;
            // На планшетах и в широком окне масштаб считается по высоте
            foreach (var s in scalers) s.matchWidthOrHeight = Screen.width * 1280f > Screen.height * 720f ? 1f : 0f;
            if (hud != null) hud.FitSafeArea();
        }

        static long Now() { return (long)(System.DateTime.UtcNow - new System.DateTime(1970, 1, 1)).TotalSeconds; }

        /// <summary>Номер дня по часам телефона: запас возрождений пополняется в местную полночь.</summary>
        static int Today() { return (int)(System.DateTime.Now.Date - new System.DateTime(1970, 1, 1)).TotalDays; }

        /// <summary>Записывает прогресс и сразу кладёт его на диск.</summary>
        void Save()
        {
            if (checkup != null || opening != null) return;
            Note();
            PlayerPrefs.Save();
            diskIn = 30;
        }

        string noted;

        /// <summary>
        /// Запоминает прогресс каждые несколько секунд. На диск он ложится реже: запись в память телефона может занять
        /// несколько кадров, поэтому она ждёт спокойной минуты. Свернуть игру или выйти из неё можно всегда, там запись сразу.
        /// </summary>
        void Note()
        {
            PlayerPrefs.SetString(SaveKey, world.Save(Now()));
            PlayerPrefs.SetInt(LandKey, Mathf.Clamp(Map.ZoneOf(world.Pos), 0, 5));
            string fog = hud.Map.Atlas.Save();
            if (!ReferenceEquals(fog, noted)) PlayerPrefs.SetString(FogKey, noted = fog);
        }

        long hidden;

        /// <summary>Свернули — записываем прогресс, вернулись — засчитываем врагам время, которое прошло без нас.</summary>
        void OnApplicationPause(bool paused)
        {
            if (opening != null) return;
            if (paused) { Save(); hidden = Now(); }
            else if (hidden > 0)
            {
                world.Sleep(Mathf.Max(0, Now() - hidden));
                world.SetDay(Today());
                hidden = 0;
                greet = Missed;
            }
        }

        bool greet;

        /// <summary>Отряда долго не было, и есть о чём рассказать. Новичку в первые минуты окно не нужно.</summary>
        bool Missed { get { return world.Away >= Content.AwayLong && world.Kills >= 5; } }

        void OnApplicationQuit() { Save(); }

        /// <summary>Строит мир, пока не выйдет время кадра. true, когда игра готова.</summary>
        bool Opened()
        {
            float until = Time.realtimeSinceStartup + OpenSlice;
            do if (!opening.MoveNext()) { opening = null; return true; } while (opening.Current > 0 && Time.realtimeSinceStartup < until);
            curtain.Show(opening.Current, Mathf.Min(Time.unscaledDeltaTime, 0.05f));
            return false;
        }

        void Update()
        {
            if (opening != null && !Opened()) return;
            float dt = Mathf.Min(Time.deltaTime, 0.05f);
            time += dt;
            if (curtain != null && curtain.Lift(dt)) curtain = null;
            Quality.Watch(Time.unscaledDeltaTime);
            Layout();
            if (Input.GetKeyDown(KeyCode.Escape)) hud.Back(); // «Назад» на Android приходит как Escape

            V2 input = hud.Stick.Value;
            var keys = new V2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical"));
            if (keys.SqrLen > 0.01f) input = keys.Norm;
            if (checkup != null) input = checkup.Steer(dt);

            dayIn -= dt;
            if (dayIn <= 0) { dayIn = 1; world.SetDay(Today()); }

            // Открытое окно ставит бой на паузу, короткая остановка подчёркивает крит
            hitStop -= dt;
            float real = dt;
            if (slowmo > 0) { slowmo -= dt; dt *= 0.3f; } // босс падает медленно
            if (hud.Crossed) { NextCircle(); return; } // экран залит светом портала, под ним собирается новый круг
            if (!hud.WindowOpen) world.Tick(hitStop > 0 ? dt * 0.15f : dt, input);
            bool atPortal = world.AtPortal;
            if (atPortal && !wasAtPortal && !hud.WindowOpen) hud.OpenPortal();
            wasAtPortal = atPortal;
            bool atTree = world.TreeAwake && !world.InCombat && !world.Dead && V2.Dist(world.Pos, world.Map.SoulTree) < TreeTouch;
            if (atTree && !wasAtTree && hud.Free) hud.OpenTree();
            wasAtTree = atTree;
            if (aloft && !world.InTower) wasAtTower = true; // отряд вышел прямо к двери: окно само не открывается
            aloft = world.InTower;
            bool atTower = world.TowerOpen && world.AtTower || spire.AtStairs;
            if (atTower && !wasAtTower && hud.Free) hud.OpenTower();
            wasAtTower = atTower;
            int board = world.AtBoard;
            if (board < 0) wasAtBoard = false;
            // Доска стоит у самой дороги: окно открывается тому, кто остановился, а не пробежал мимо
            else if (!wasAtBoard && !world.Party[0].Moving && hud.Free && !hud.Collecting) { wasAtBoard = true; world.ReadBoard(board); hud.OpenBoard(board); dirty = true; }
            if (greet && hud.Free && !world.InCombat && !world.InTower && !world.Dead)
            {
                // Игру свернули надолго и вернулись: отряд, как и после запуска, уже сидит у своего костра
                greet = false;
                if (hud.HasNews) { world.Muster(); hud.OpenWelcome(); PlaceCamera(0); }
            }
            if (world.CanTalk && hud.Free) hud.OpenTalk(world.AtFolk);
            dirty = false;
            sfx.Ear = world.Pos;
            for (int i = 0; i < world.Events.Count; i++) Show(world.Events[i]);
            world.Events.Clear();
            hud.EndSpoils();
            hud.EndFinds();
            if (dirty) hud.Refresh();

            Rise(dt);
            Triumph(dt * hud.WinPace);
            Heroes(dt);
            WatchGear();
            Pet(dt);
            Servants(dt);
            Enemies(dt);
            gains.Tick(dt, time, cam, Gfx.W(world.Pos, 1f));
            thicket.Tick(dt, time, new V2(eye.x, eye.z), Gfx.W(world.Pos, 0.9f));
            shake = Mathf.Max(shake, thicket.Shake);
            thicket.Shake = 0;
            camps.Tick(dt, time, eye, hud.Scene);
            grove.Tick(dt, time, eye, hud.Scene);
            sights.Tick(dt, time, eye, hud.Scene);
            notices.Tick(dt, time, eye, hud.Scene);
            if (soulIn > 0 && (soulIn -= dt) <= 0) soulRow = 0;
            villagers.Tick(dt, time, new V2(eye.x, eye.z), hud.TalkFolk, hud.Scene, hud.TitleShown || hamlets.Says); // советы вслух не спорят с названием места
            hamlets.Tick(dt, time, new V2(eye.x, eye.z), hud.Scene, hud.TitleShown || villagers.Says);
            raiders.Tick(dt, time, new V2(eye.x, eye.z));
            birds.Tick(hud.WindowOpen ? 0 : dt, new V2(eye.x, eye.z));
            fishes.Tick(hud.WindowOpen ? 0 : dt, new V2(eye.x, eye.z));
            spots.Flush();
            scenery.Rings = !hud.FrontShown;
            scenery.Fallen = hud.Fallen;
            scenery.Clear = hud.Scene || hud.FrontShown || duelZoom > 0 || world.InTower || world.Dead || world.RaidStage != RaidStage.None || world.Circle == 0 && world.Quest < 2;
            scenery.Gates.Held = hud.GateAhead;
            scenery.Gates.Far = hud.Passing;
            scenery.Portal.Held = hud.PortalAhead;
            scenery.Tick(dt, time, eye);
            daylight.Tick(hud.WindowOpen ? 0 : dt, time, eye, scenery.Skies, podium.Shown || Map.OnArena(new V2(eye.x, eye.z)));
            lairs.Tick(dt, time, eye);
            if (scenery.Skies.Boom) sfx.Play("thunder", world.Pos, 0.92f + Random.value * 0.16f);
            tread.Sweep = scenery.Skies.Sweep;
            tread.Tick(dt, hud.Far > 0 ? new V2(eye.x, eye.z) : world.Pos);
            if (!podium.Shown) scenery.Shade(sun, cam, dt);
            if (hud.FrontShown) { Mood.Of(world.Circle).Evening(hud.Evenfall).Apply(sun, cam); scenery.Relight(); }
            podium.Here = Mathf.Clamp(Map.ZoneOf(world.Pos), 0, 5);
            podium.Tick(dt, time, hud.Feasting || hud.Unboxing || hud.Waking);
            bool onStage = podium.Shown;
            PlaceCamera(real);
            ShowLand();
            spire.Tick(dt, time, eye, hud.Scene, cam);
            if (world.Wrath > 0 && !world.Dead) fx.Wrath(world.Party, dt);
            bool mends = world.Recovering && !world.InCombat && !world.Dead && !hud.FrontShown;
            mending.Tick(hud.WindowOpen ? 0 : dt, time, mends, world.AtHearth >= 0 ? world.Map.Hearths[world.AtHearth].Pos : world.Pos, world.Hp / world.MaxHp, world.Party);
            scenery.Mend = mending.Power;
            bool won = hud.Triumphing; // босс пал: всё, что он успел выпустить, гаснет вместе с ним
            fx.Tick(dt, won ? noShots : world.Shots);
            fx.Venoms(dt, time, won ? noVenoms : world.Venoms);
            Fires(dt);
            if (world.TitanReady) giant.Prepare();
            giant.Tick(dt, world.IsTitan && !(hud.Rising && riseStep < 2), world.Pos, world.TitanLeft, time);
            altar.Tick(dt, time, eye);
            Actor ahead;
            float tall = Models.Hero(world.Party[0].Hero.Id).Height * Models.HeroScale;
            // Рога и зубцы шлема не должны прятаться за полоской здоровья
            if (heroes.TryGetValue(world.Party[0], out ahead)) tall = Mathf.Clamp(ahead.Crest - 0.1f, tall, tall + 0.4f);
            barHigh = barHigh == 0 ? tall : Mathf.MoveTowards(barHigh, tall, dt * 1.5f);
            tall = barHigh;
            bars.Tick(world, dt, giant.Grown > 0 ? Mathf.Lerp(tall, Giant.Height, giant.Grown) : tall, new V2(eye.x, eye.z));
            beyond.Tick(world, dt);
            bars.Boost.Tick(real, bars.ToUi(Gfx.W(world.Pos, tall + 0.45f)), hud.WindowOpen || hud.Collecting || podium.Shown, hud.Overhead, hud.Brawl);
            hud.OwnBar = bars.Crown.y;
            hud.OwnLid = bars.Lid;
            hud.Written = bars.Around;
            hud.Tick(real, time, cam);
            // Праздник начался в этом кадре: камера сразу у помоста, иначе на миг мелькнуло бы поле без кнопок
            if (podium.Shown && !onStage) { podium.Tick(0, time, true); podium.Shoot(cam); }
            hud.Cover(bars.Taken);
            bars.NewsEdge = hud.NewsLow;
            bars.Boost.Cover(bars.Taken);
            bars.Boost.Cover(bars.Around);
            bool open = !podium.Shown && hud.Zoom <= 0 && !hud.Passing && !hud.Crossing && !hud.Rising && !hud.Triumphing && !hud.FrontShown && !world.Dead; // пока выходит босс, полоски не нужны
            gaps.Flush(cam, (open || world.Dead && !podium.Shown) && !Gfx.Low, hud, bars);
            if (bars.Root.activeSelf != open) bars.Root.SetActive(open);
            if (checkup == null) guide.Tick(real, time);
            Lead(dt);
            music.Tick(real, world, hud.WindowOpen && !hud.FrontShown, scenery.Skies.Rain, scenery.Skies.Gale);
            warm.Tick(real);
            if (checkup != null)
            {
                checkup.Tick(Time.unscaledDeltaTime);
                if (checkup != null && checkup.Done) EndCheckup(true);
                return;
            }

            saveIn -= dt;
            diskIn -= real;
            bleatIn -= dt;
            if (saveIn <= 0) { saveIn = 5; Note(); }
            else if (diskIn <= 0 && (diskIn < -60 || hud.WindowOpen || !world.InCombat && !world.Party[0].Moving)) { diskIn = 30; PlayerPrefs.Save(); }
        }

        /// <summary>Дорожка на земле: к заданию, а когда здоровья мало, к ближайшему горящему очагу.</summary>
        void Lead(float dt)
        {
            V2 goal, raid;
            bool on = world.QuestPoint(out goal);
            hud.Detour = null;
            if (world.InTower) on = false; // на вершине идти некуда
            else if (guide.ToFire)
            {
                float best = 1e9f;
                for (int i = 0; i < world.Lit.Length; i++)
                {
                    V2 p = world.Map.Hearths[i].Pos;
                    if (world.Lit[i] && V2.Dist(p, world.Pos) < best) { best = V2.Dist(p, world.Pos); goal = p; on = true; }
                }
                hud.Detour = goal;
            }
            else if (hud.Seek != null) { hud.Detour = goal = hud.Seek.Pos; on = true; } // дорогу попросили в окне Титана или в окне «Где искать»
            else if (hud.Flag.HasValue) { hud.Detour = goal = hud.Flag.Value; on = true; } // метку поставили на большой карте
            else if (hud.RaidGoal(out raid)) { hud.Detour = goal = raid; on = true; } // посёлок зовёт на помощь
            on &= !world.Dead && !hud.WindowOpen && (guide.ToFire || !world.InCombat);
            Enemy slam = guide.Flee;
            if (slam != null) { trail.Flee(dt, world.WayOut(slam), new Color(1f, 1f, 1f, 1f)); return; }
            trail.Tick(dt, on, goal, guide.ToFire ? new Color(1f, 0.5f, 0.2f, 1f) : new Color(1f, 0.88f, 0.5f, 0.9f));
        }

        void NextCircle()
        {
            world.EnterCircle();
            string save = world.Save(Now()), fog = hud.Map.Atlas.Save();
            StartWorld(save, fog);
            Save();
            Mood mood = Mood.Of(world.Circle);
            Spread();
            hud.BeginLanding();
            hud.Flood(1, mood.Gate);
            hud.Refresh();
            named = false;
            music.Hush(6);
        }

        const float TalkShift = -2f;
        /// <summary>На сколько метров камера уходит вниз, чтобы павший отряд был выше разбора боя.</summary>
        const float FallShift = 2.7f;
        /// <summary>Высота голоса каждого жителя.</summary>
        static readonly float[] Voices = { 0.74f, 1.12f, 1.26f, 0.84f, 1.2f, 0.7f, 0.64f };

        /// <summary>Камера не уезжает за край карты, а на вершине башни держится у середины площадки.</summary>
        static Vector3 OnMap(V2 p)
        {
            if (Map.OnArena(p))
            {
                V2 mid = Map.Arena(Map.ZoneOf(p)), d = p - mid;
                return Gfx.W(mid + new V2(Mathf.Clamp(d.x, -5.4f, 5.4f), Mathf.Clamp(d.y, -3.2f, 2.4f)));
            }
            return new Vector3(Mathf.Clamp(p.x, Map.MinX + 3.5f, Map.MaxX - 3.5f), 0, Mathf.Clamp(p.y, Map.MinY + 5, Map.MaxY - 8));
        }

        /// <summary>Местность, которая попала в кадр, должна стоять: после переноса отряда или когда камера смотрит вдаль, её достраивают сразу.</summary>
        void ShowLand()
        {
            if (podium.Shown || Map.OnArena(new V2(eye.x, eye.z))) return;
            Vector3 at = cam.transform.position;
            float pitch = Mathf.Lerp(LookPitch, FrontPitch, hud.Front), half = cam.fieldOfView * 0.5f, up = pitch - half;
            float near = at.y / Mathf.Tan((pitch + half) * Mathf.Deg2Rad), far = up < 5 ? cam.farClipPlane : Mathf.Min(cam.farClipPlane, at.y / Mathf.Tan(up * Mathf.Deg2Rad));
            scenery.Reveal(at.z + near - 3, at.z + far);
        }

        void PlaceCamera(float dt)
        {
            V2 p = world.Pos;
            Vector3 want = OnMap(p);
            bool talks = hud.TalkFolk >= 0;
            if (talks) want = OnMap((p + world.Map.FolkAt(hud.TalkFolk)) * 0.5f + new V2(0, TalkShift)); // собеседники выше таблички со словами
            // В бою с боссом камера отходит и смотрит немного в его сторону
            Enemy foe = world.Dead ? null : world.Duel;
            V2 lean = foe == null ? new V2(0, 0) : (foe.Pos - p) * 0.3f;
            if (lean.Len > 1.9f) lean = lean.Norm * 1.9f;
            duelShift = duelShift + (lean - duelShift) * (1 - Mathf.Exp(-dt * 2.2f));
            duelZoom = Mathf.MoveTowards(duelZoom, foe != null ? 1 : 0, dt * 0.9f);
            // Одинокого героя видно крупно, с отрядом камера отходит, а в бою с боссом места нужно больше всего
            float room = Mathf.Lerp(Mathf.Lerp(ViewAlone, ViewFull, (world.Party.Count - 1) / 4f), ViewDuel, duelZoom);
            FrameFight(dt, ref room);
            if (!talks) want = OnMap(p + duelShift + new V2(fightLean, fightRise * (1 - hud.Fallen) - FallShift * hud.Fallen)); // павший отряд лежит выше разбора боя
            bool far = (want - focus).sqrMagnitude > 200;
            focus = dt <= 0 || far ? want : Vector3.Lerp(focus, want, 1 - Mathf.Exp(-dt * (talks || hud.Near > 0 ? 5 : 9)));
            eye = hud.Far > 0 ? Vector3.Lerp(focus, OnMap(hud.FarGoal), hud.Far) : focus;
            // Телефон дрожит вместе с камерой, но только от сильных толчков
            if (shake >= 0.4f && shake > felt + 0.1f) Phone.Feel(shake < 0.6f ? Buzz.Light : shake < 0.9f ? Buzz.Medium : Buzz.Heavy);
            felt = shake;
            shake = Mathf.MoveTowards(shake, 0, dt * 1.6f);
            cam.fieldOfView = View;
            if (podium.Shown) { podium.Shoot(cam); return; }
            float low = hud.Front; // на заставке камера сидит у костра вместе с отрядом
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch + FightTilt * fightTilt * fightTilt * (3 - 2 * fightTilt), FrontPitch, low), 0, 0);
            cam.nearClipPlane = Mathf.Lerp(5, 1.5f, low);
            Vector3 jitter = new Vector3(Mathf.Sin(time * 71), Mathf.Sin(time * 83), 0) * (shake * shake * 0.5f);
            view = dt <= 0 || far ? room : Mathf.MoveTowards(view, room, dt * (fightRest > 0 && room > view ? 2 : 1.2f));
            float wide = Mathf.Lerp(view, ViewScene, Mathf.Max(hud.Fallen, Mathf.Max(hud.Near, hud.Zoom))); // разговор, выход босса и разбор боя приближают камеру сами
            // На узком экране камера дальше, чтобы по ширине помещалось одно и то же. На планшете ближе 25 нельзя:
            // сверху и снизу осталось бы слишком мало земли, и враг показывался бы в последний миг
            float aspect = Screen.height > 0 ? Screen.width / (float)Screen.height : 0.5f;
            float distance = Mathf.Clamp(wide / (2 * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * Mathf.Max(0.3f, aspect)), 25, 36) * (1 + 0.14f * giant.Grown) * (1 - 0.22f * hud.Fallen) * (1 - 0.28f * hud.Near * hud.Near * (3 - 2 * hud.Near)) * (1 - 0.3f * hud.Zoom);
            float close = Mathf.Clamp(FrontWide / (2 * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * Mathf.Max(0.3f, aspect)), 16.5f, 23); // весь отряд у огня помещается по ширине
            distance = Mathf.Lerp(distance, close, low);
            // Когда отряд рассказывает новости, низ экрана занимает лист с наградами, и костёр поднимается над ним
            Vector3 aim = Vector3.Lerp(eye + new Vector3(0, 0.4f, 0), Gfx.W(world.Map.Hearths[world.LastHearth].Pos + new V2(0.3f * world.FolkSide, 0), 1.55f - 2 * distance * Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) * hud.HomeLift), low);
            cam.farClipPlane = distance + 30 + 10 * low;
            cam.transform.position = aim - cam.transform.forward * distance + cam.transform.rotation * jitter;
            scenery.Gates.Aside(world.Map.Hearths[world.LastHearth].Pos, hud.FrontShown && low > 0.5f);
            if (hud.FrontShown) Gfx.HoleAt(Gfx.W(world.Map.Hearths[world.LastHearth].Pos), low > 0.5f ? Mathf.Lerp(3.1f, 16, low * 2 - 1) : Mathf.Lerp(1.9f, 3.1f, low), low > 0.5f ? 2.9f : 0); // ни кроны, ни ограда не заслоняют тех, кто сидит у огня: у самой земли перед ним пусто во всю ширину
            else Gfx.HoleAt(hud.Far > 0 ? eye : Gfx.W(p));
            QualitySettings.shadowDistance = distance + 14;
            closing = hud.Far < farWas;
            farWas = hud.Far;
            if (hud.Entering != null) FaceBoss(hud.Entering, hud.Far, distance, aspect, jitter);
            else if (hud.Passing && hud.AtRing) SeeRing(hud.Far, jitter);
            else if (hud.Passing) FlyIn(hud.Far, aspect, jitter);
            else if (hud.CrossGoing) DiveIn(hud.Far, aspect, jitter);
            else if (hud.Crossing) RiseOver(hud.Far, aspect, jitter);
            else if (hud.Rising) LookUp(hud.Far, distance, aspect, jitter);
            else if (hud.Triumphing) FaceFallen(hud.Far, distance, aspect, jitter);
            else vista.Hide();
        }

        const float View = 30;

        /// <summary>
        /// Путь камеры сквозь ворота по секундам: время, метры от ворот, высота, наклон. Сначала она стоит за спиной отряда и видит, как лопается печать,
        /// потом проходит в проём на высоте глаз и поднимается над новой землёй.
        /// </summary>
        static readonly float[] flight = { 0, -17, 4.2f, 5, 0.7f, -13.5f, 3.6f, 4, 1.75f, -2.2f, 2.2f, 2, 2.3f, 1.6f, 2.5f, 2, 3.7f, 3.4f, 8.2f, 10.5f };

        static float Flight(float t, int what) { return Path(flight, t, what); }

        /// <summary>Открылась новая земля: камера опускается к воротам, пролетает сквозь них и показывает, что впереди, до самого горизонта.</summary>
        void FlyIn(float k, float aspect, Vector3 jitter)
        {
            float t = hud.PassFly, last = flight[flight.Length - 4], over = hud.PassOver, rest = Mathf.Max(0, t - last);
            // Отряд остаётся в кадре спиной к камере, где бы он ни добил босса
            float behind = Mathf.Clamp(world.Pos.y - hud.PassGate.y - 4.6f, -23, -14) - flight[1];
            float z = Mathf.Lerp(Flight(t, 1) + behind * Mathf.Clamp01(1 - t / 1.75f), Flight(last, 1), over) + 1.6f * (1 - Mathf.Exp(-rest * 0.25f)) + hud.PassGlide;
            float high = Mathf.Lerp(Flight(t, 2), Flight(last, 2), over), pitch = Mathf.Lerp(Flight(t, 3), Flight(last, 3), over) + Under(0.4f, 1.25f) - Under(0.4f, 0);
            V2 gate = hud.PassGate;
            Vector3 at = Gfx.W(new V2(gate.x, gate.y + z), high);
            cam.fieldOfView = Mathf.Lerp(View, 48, k);
            cam.transform.position = Vector3.Lerp(cam.transform.position, at, k) + jitter * (0.4f * k);
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, pitch, k), Mathf.Sin(rest * 0.35f) * 2.5f * k, 0);
            cam.nearClipPlane = Mathf.Lerp(5, 0.8f, k);
            // Стена воздуха уходит вперёд вместе с камерой, но не дальше логова следующего босса
            float way = Mathf.Clamp01((z + 17) / 20), ahead = Mathf.Lerp(-4, 19.5f, way) + hud.PassGlide;
            float reach = cam.transform.position.y / Mathf.Max(0.2f, Mathf.Sin(Mathf.Lerp(LookPitch, 30, k) * Mathf.Deg2Rad));
            cam.farClipPlane = Mathf.Max(reach + 20 * (1 - k), ahead - z + Vista.Behind + Mathf.Lerp(5, 12, way));
            QualitySettings.shadowDistance = Mathf.Min(cam.farClipPlane, 44);
            Gfx.HoleAt(eye, Mathf.Lerp(1.9f, 0.05f, k)); // здесь никого заслонять не надо, кроны остаются целыми
            vista.Show(k, new V2(gate.x, gate.y + ahead), 0, Mathf.Clamp(hud.PassLand - 1, 0, 5), Mood.Of(world.Circle), cam);
        }

        /// <summary>Наклон камеры, при котором точка на высоте at (0 — середина экрана, 1 — верх) остаётся на своём месте в той части кадра, что не закрыл лист. share — как сильно лист теснит кадр.</summary>
        float Under(float at, float share)
        {
            return Mathf.Atan2((at + hud.PassCover * share) * Mathf.Tan(24 * Mathf.Deg2Rad), 1) * Mathf.Rad2Deg;
        }

        /// <summary>Некромант пал: камера спускается к порталу, кольцо загорается и светит, пока открыт лист.</summary>
        void SeeRing(float k, Vector3 jitter)
        {
            V2 ring = world.Map.Portal;
            float near = Mathf.Clamp01(hud.PassAge / 4.2f), z = Mathf.Lerp(-17.5f, -12.2f, near * near * (3 - 2 * near)) - 2.6f * hud.PassSlide, high = Mathf.Lerp(3.6f, 2.9f, near);
            cam.fieldOfView = Mathf.Lerp(View, 48, k);
            cam.transform.position = Vector3.Lerp(cam.transform.position, Gfx.W(ring + new V2(0, z), high), k) + jitter * (0.4f * k);
            float down = Mathf.Atan2(high - Portal.Middle, -z) * Mathf.Rad2Deg;
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, down + Under(0.05f, 1.05f), k), Mathf.Sin(hud.PassRest * 0.35f) * 2.5f * k, 0);
            cam.nearClipPlane = Mathf.Lerp(5, 0.8f, k);
            cam.farClipPlane = Mathf.Max(cam.farClipPlane, -z + 14 + Vista.Behind);
            QualitySettings.shadowDistance = 34;
            Gfx.HoleAt(eye, Mathf.Lerp(1.9f, 0.05f, k));
            vista.Show(k, ring + new V2(0, 3), 0, 5, Mood.Of(world.Circle), cam);
        }

        /// <summary>Портал загорается: вспышка, круг искр и звон.</summary>
        void Ignite()
        {
            scenery.Portal.Swallow();
            fx.Ring(world.Map.Portal, scenery.Portal.Light, 5, 0.8f);
            sfx.Play("bless", world.Map.Portal, 0.8f);
            shake = Mathf.Max(shake, 0.4f);
        }

        /// <summary>Как показать босса при встрече: высота, на которую смотрит камера, сколько метров поместить по ширине и наклон.</summary>
        static Vector3 BossShot(Body b)
        {
            switch (b)
            {
                case Body.Bear: return new Vector3(1.6f, 3.6f, 12);
                case Body.Golem: return new Vector3(2f, 4.4f, 11);
                case Body.King: return new Vector3(2f, 6f, 12);
                case Body.Dragon: return new Vector3(2.8f, 5.6f, 11);
                case Body.Necro: return new Vector3(3f, 4.3f, 9);
                default: return new Vector3(2.1f, 3.7f, 10);
            }
        }

        /// <summary>До какой высоты достаёт макушка босса, который выше кадра: верхняя шторка в 120 точек не должна срезать ему голову.</summary>
        static float BossCrown(Body b) { return b == Body.Necro ? 6.85f : b == Body.FrostLord ? 5f : b == Body.Bear ? 4.85f : 0; }

        /// <summary>
        /// Пока камера смотрит боссу в лицо, бойцы расступаются к краям кадра: видно и их спины, и его самого. k — насколько камера уже опустилась,
        /// yaw — откуда она смотрит. Правила об этом шаге не знают, после сцены все стоят там же, где были.
        /// </summary>
        void MakeWay(int i, V2 from, V2 boss, float yaw, float k, float shown, ref V2 at, ref V2 dir, ref bool moving)
        {
            float a = yaw * Mathf.Deg2Rad, aspect = Screen.height > 0 ? Screen.width / (float)Screen.height : 0.5f;
            V2 to = new V2(-Mathf.Sin(a), -Mathf.Cos(a)), wing = new V2(to.y, -to.x), off = from - boss, step = new V2(0, 0);
            float ahead = off.x * to.x + off.y * to.y, aside = off.x * wing.x + off.y * wing.y, near = shown / (0.73f * Mathf.Clamp(aspect, 0.3f, 0.72f));
            float want = shown * 0.5f * Mathf.Clamp01(1 - ahead / near) * 0.86f + 0.12f * (i / 2) + 0.5f * giant.Grown;
            if (ahead > 0.6f && ahead < near && Mathf.Abs(aside) < want) step = wing * ((Mathf.Abs(aside) < 0.5f ? (i % 2 == 0 ? -1 : 1) : Mathf.Sign(aside)) * want - aside);
            at = from + step * k;
            moving = step.SqrLen > 0.12f && k > 0.03f && k < 0.96f;
            V2 look = moving ? step * (closing ? -1 : 1) : boss - at;
            if (look.SqrLen > 0.01f) dir = look.Norm;
        }

        float farWas;
        /// <summary>Камера уже возвращается на своё место.</summary>
        bool closing;

        /// <summary>
        /// Встреча с боссом: камера с обычного места опускается за спину отряда и смотрит боссу в лицо, пока он рычит.
        /// Всё, что ближе отряда, она не показывает: иначе в кадр попали бы кроны с края логова.
        /// </summary>
        void FaceBoss(Enemy e, float k, float far, float aspect, Vector3 jitter)
        {
            Vector3 shot = BossShot(e.Def.Body);
            const float open = 40; // шире обычного: босс выглядит больше, а за ним видно горизонт
            float half = Mathf.Tan(open * 0.5f * Mathf.Deg2Rad), at = hud.EnterAt;
            cam.fieldOfView = Mathf.Lerp(View, open, k);
            // На широком экране мерой служит высота: босс не должен уйти под карточку с именем
            float near = Mathf.Clamp(shot.y / (2 * half * Mathf.Clamp(aspect, 0.3f, 0.72f)), 9, 30) * Mathf.Lerp(1.12f, 0.94f, at);
            near = Mathf.Max(near, (BossCrown(e.Def.Body) - shot.x) / (half * (1 - 2 * 120f / Mathf.Max(1280, 720 / aspect))) * Mathf.Cos(shot.z * Mathf.Deg2Rad)); // голова с рогами целиком под верхней шторкой
            float lower = Mathf.Clamp01((aspect - 0.6f) / 0.6f) * near * 0.09f;
            float distance = Mathf.Lerp(far, near, k);
            float yaw = (hud.EnterSide + Mathf.Lerp(-9, 5, at)) * k;
            cam.transform.rotation = Quaternion.Euler(Mathf.Lerp(LookPitch, shot.z, k), yaw, 0);
            Vector3 aim = Vector3.Lerp(focus + new Vector3(0, 0.4f, 0), Gfx.W(e.Pos, shot.x - lower), k);
            cam.transform.position = aim - cam.transform.forward * distance + cam.transform.rotation * jitter * Mathf.Lerp(1, 0.4f, k);
            cam.nearClipPlane = Mathf.Lerp(5, Mathf.Max(1.5f, near - 8.5f), k);
            cam.farClipPlane = distance + 30 + 5 * k; // за стеной воздуха рисовать нечего
            QualitySettings.shadowDistance = distance + 14;
            if (k > 0.2f) Gfx.HoleAt(Gfx.W(e.Pos, shot.x - 0.8f), Mathf.Lerp(1.9f, shot.y * 0.5f, k), 0.6f, 30); // бойцов и зверей это не касается
            vista.Show(k, e.Pos, yaw, Mathf.Clamp(Map.ZoneOf(e.Pos), 0, 5), Mood.Of(world.Circle), cam);
            Actor a = enemies[e.Index];
            if (a != null) { float turn = (hud.EnterSide + 180) * Mathf.Deg2Rad; a.Face(new V2(Mathf.Sin(turn), Mathf.Cos(turn))); }
        }

        /// <summary>Герой начинает коронный приём: своё движение, имя приёма над портретами и свой звук.</summary>
        void Perform(GameEvent e)
        {
            HeroDef h = Content.Hero(e.Id);
            Unit u = world.Party[e.Unit];
            Actor a;
            if (heroes.TryGetValue(u, out a) && a.Go.activeSelf)
            {
                a.Prepared = false;
                a.Target = null;
                a.Face(u.Dir);
                a.AimAt(new V2(0, 0));
                Dance(h.Crown, a, 1.9f);
            }
            Color c = HeroColor(h.Id);
            hud.CallOut(h, c);
            fx.CrownOn(h.Crown, u.Pos, e.To, u.Dir, c);
            sfx.Play(CrownSound(h.Crown), u.Pos);
        }

        /// <summary>Движение приёма: клип, а к нему прыжок или кружение. high — как высоко прыгает Гром.</summary>
        static void Dance(Crown c, Actor a, float high)
        {
            CrownDef d = Content.CrownOf(c);
            a.Act(CrownClip(c), c == Crown.Spears ? d.Delay + 0.1f : c == Crown.Flock ? d.Delay * 0.45f : d.Delay); // Ворон стреляет в небо раньше, чем падают птицы
            if (c == Crown.Whirl) a.Twirl(d.Time + 0.25f, 5);
            if (c == Crown.Spears) a.Twirl(d.Time + 0.2f, 2);
            if (c == Crown.Quake) a.Hop(d.Delay, high);
            if (c == Crown.Harvest) a.Hop(d.Delay * 1.1f, 0.55f);
        }

        static readonly string[] crownSounds = { null, "crown_whirl", "crown_arrows", "crown_roots", "crown_quake", "crown_bolt", "crown_blizzard", "crown_spears", "crown_orbit", "crown_meteor", "crown_cleave", "crown_harvest", "crown_flock" };
        static string CrownSound(Crown c) { return crownSounds[(int)c]; }

        static string CrownClip(Crown c)
        {
            switch (c)
            {
                case Crown.Whirl: return "Whirl";
                case Crown.Arrows: return "SkyBow";
                case Crown.Roots: return "Plant";
                case Crown.Quake: return "Leap";
                case Crown.Bolt: return "Bolt";
                case Crown.Blizzard: return "Storm";
                case Crown.Spears: return "Spin2";
                case Crown.Orbit: return "Throw";
                case Crown.Meteor: return "Call";
                case Crown.Cleave: return "Mow";
                case Crown.Flock: return "Flock";
                default: return "Soar";
            }
        }

        /// <summary>Удар коронного приёма: вспышка, толчок камеры и миг замершего кадра у тяжёлых.</summary>
        void CrownBlow(GameEvent e)
        {
            HeroDef h = Content.Hero(e.Id);
            fx.CrownHit(h.Crown, e.From, e.To, (int)e.Value, HeroColor(h.Id));
            float push = 0.16f;
            switch (h.Crown)
            {
                case Crown.Quake: case Crown.Meteor: push = 0.95f; hitStop = Mathf.Max(hitStop, 0.08f); break;
                case Crown.Harvest: push = 0.7f; hitStop = Mathf.Max(hitStop, 0.06f); break;
                case Crown.Bolt:
                    push = 0.6f;
                    hitStop = Mathf.Max(hitStop, 0.05f);
                    foreach (var kv in heroes) if (kv.Key.Hero == h) kv.Value.Kick((e.From - e.To).Norm * 0.55f);
                    break;
                case Crown.Cleave: case Crown.Spears: push = 0.45f; break;
                case Crown.Blizzard: if (e.Value <= 0) push = 0.4f; break;
                case Crown.Orbit: push = 0; break;
                case Crown.Flock: push = 0.1f; break;
            }
            shake = Mathf.Max(shake, push);
        }

        /// <summary>Замах начинается заранее, чтобы удар на экране совпал с уроном в логике.</summary>
        void Prepare(Unit u, Actor a)
        {
            if (world.Dead) return;
            if (a.Prepared)
            {
                if (u.Cooldown < -0.12f) a.Cancel(); // цель успела уйти
                return;
            }
            bool titan = world.IsTitan && u == world.Party[0];
            if (u.Cooldown <= 0 || u.Cooldown > (titan && world.TitanSlamNext ? SlamLead : a.Look.Lead)) return;
            Enemy target = world.Target(u.Pos, world.RangeOf(u) + 0.3f);
            if (target == null || !titan && world.CrownNext(u, target)) return; // у коронного приёма свой замах
            if (target.Def.Rooted && !titan) a.Hew(u.Cooldown);
            else a.Attack(u.Cooldown, titan ? world.TitanSlamNext : world.Evolved(u.Hero) && (u.Attacks + 1) % world.SpecialEvery(u.Hero) == 0);
            if (!titan) fx.Smite(a, (target.Pos - u.Pos).Norm, u.Cooldown);
            a.Prepared = true;
            a.Target = target;
        }

        /// <summary>Отряд стоит у холодного очага и разжигает его: врагов рядом нет, рубить нечего.</summary>
        bool Kindling { get { return world.AtHearth >= 0 && !world.Lit[world.AtHearth] && !world.InCombat && !world.Dead && !hud.WindowOpen; } }

        /// <summary>Ведущий бьёт клинком по камню очага, чтобы полетели искры.</summary>
        void KindleSwing(float toHit)
        {
            Actor a;
            Unit u = world.Party[0];
            if (!Kindling || u.Moving || world.IsTitan || !heroes.TryGetValue(u, out a) || a.Target != null || a.Busy) return;
            a.Hew(toHit);
        }

        /// <summary>За сколько секунд до удара с двух рук Титан начинает прыжок.</summary>
        const float SlamLead = 0.62f;
        static readonly Color FistGlow = new Color(1f, 0.55f, 0.18f, 1);

        /// <summary>Герой вышел вперёд, прежний ведущий отбежал на его место.</summary>
        void NewLeader(GameEvent e)
        {
            Actor a;
            Color c = Models.StarGlow(e.Id);
            if (heroes.TryGetValue(world.Party[0], out a)) { a.Dash(e.From, e.To); a.Cancel(); a.Glint(c); }
            if (e.Unit < world.Party.Count && heroes.TryGetValue(world.Party[e.Unit], out a)) { a.Dash(e.To, e.From); a.Cancel(); }
            fx.Dust(Gfx.W(e.From), DustColor(e.From), 5, 1f, 0.55f);
            fx.Ring(e.To, Ui.Gold, 2.1f, 0.45f);
            if (!hud.WindowOpen) bars.Say(Gfx.W(e.To, 3.4f), Lang.T("Во главе ") + Content.Hero(e.Id).Name, Ui.Gold, "lead", 1.15f, 1.1f);
            sfx.Play("flag");
            sfx.Play("swing");
            hud.NewLeader(e.Unit);
            dirty = true;
        }

        /// <summary>Отряд давно стоит в поле без дела: раз в несколько секунд кто-нибудь осматривается или потягивается.</summary>
        void Boredom(float dt, bool resting)
        {
            howlIn -= dt;
            if (resting || world.Party[0].Moving || world.InCombat || world.Dead || world.IsTitan || hud.WindowOpen || hud.TalkFolk >= 0) { boredom = 4f; return; }
            boredom -= dt;
            if (boredom > 0) return;
            boredom = 2.5f + Random.value * 3.5f;
            if (pet != null && Random.value < 0.35f) { if (pet.Look.Bored != null) pet.Fidget(); else pet.Yawn(); return; }
            Actor a;
            if (heroes.TryGetValue(world.Party[(int)(Random.value * world.Party.Count) % world.Party.Count], out a) && a.Go.activeSelf) a.Fidget();
        }
        float boredom = 4f;
        /// <summary>Сколько секунд отряд стоит, а врагов рядом нет.</summary>
        float ease;

        void Heroes(float dt)
        {
            bool front = hud.FrontShown;
            bool resting = front || world.AtFire && !world.InCombat && !world.Party[0].Moving && !world.Dead && world.Target(world.Pos, 6f) == null;
            calm = front ? 9 : resting ? calm + dt : 0;
            bool peace = !world.InCombat && !world.Dead && world.Target(world.Pos, 7f) == null;
            ease = peace && !world.Party[0].Moving ? ease + dt : 0;
            Boredom(dt, resting);
            for (int i = 0; i < world.Party.Count; i++)
            {
                Unit u = world.Party[i];
                Actor a;
                if (!heroes.TryGetValue(u, out a))
                {
                    // Павший герой лежит и ждёт, а не уходит в землю, как враги
                    heroes[u] = a = new Actor(Models.Hero(u.Hero.Id), Models.HeroScale, stage, u.Hero.Name) { Rests = true };
                    a.Face(u.Dir);
                    a.Veil(Gfx.Ours);
                    a.Ink(Gfx.InkOurs);
                    a.Reborn(true);
                }
                bool titan = i == 0 && world.IsTitan && !(hud.Rising && riseStep < 2); // пока сцена не дошла до исполина, в огне стоит сам герой
                if (titan) { if (a.Go.activeSelf) a.Go.SetActive(false); a = giant.Body; }
                bool moving = u.Moving && !hud.WindowOpen, walks = hud.Crossing;
                V2 dir = u.Dir, at = u.Pos;
                if (captives.Lingers(u.Hero.Id)) { if (a.Go.activeSelf) a.Go.SetActive(false); continue; } // он ещё стоит у сломанной клетки
                if (walks && !Walk(i, a, ref at, ref dir, ref moving)) { if (a.Go.activeSelf) a.Go.SetActive(false); continue; }
                if (world.Dead && !a.Dying) a.Die();
                if (!a.Go.activeSelf)
                {
                    if (a.Dying) continue;
                    a.Go.SetActive(true);
                    a.Reborn(true);
                }
                if (!titan) Dress(a, u.Hero, i == 0);
                Prepare(u, a);
                Clip rest = null;
                if (a.Target != null)
                {
                    V2 to = a.Target.Pos - u.Pos;
                    if (a.Busy && to.SqrLen > 0.01f) { if (!moving) dir = to.Norm; a.AimAt(moving ? to : new V2(0, 0)); }
                    else a.Target = null;
                }
                if (!moving && a.Target == null && Kindling) { V2 to = world.Map.Hearths[world.AtHearth].Pos - u.Pos; if (to.SqrLen > 0.2f) dir = to.Norm; }
                // Заскучавший смотрит наружу, прочь от своих, вожак — назад на отряд
                if (a.Idling && !moving) { dir = i == 0 ? new V2(0.35f, -1).Norm : (u.Pos - world.Pos).Norm; if (dir.SqrLen < 0.01f) dir = u.Dir; }
                // У огня отряд отдыхает: садится по очереди лицом к костру
                if (hud.Rising) { if (i == 0) dir = RiseFace; else { V2 to = world.Pos - u.Pos; if (to.SqrLen > 0.01f) dir = to.Norm; StandBack(i, ref at, ref dir, ref moving); } }
                else if (hud.Triumphing) Pose(i, u.Pos, ref at, ref dir, ref moving);
                else if (hud.Entering != null) MakeWay(i, u.Pos, hud.Entering.Pos, hud.EnterSide, hud.Far, BossShot(hud.Entering.Def.Body).y, ref at, ref dir, ref moving);
                else if (hud.TalkFolk >= 0) { V2 to = world.Map.FolkAt(hud.TalkFolk) - u.Pos; if (to.SqrLen > 0.01f) dir = to.Norm; }
                else if (front && i == 0) dir = u.Dir;
                else if (!walks && calm > 2.5f + i * 0.35f && !moving) { rest = a.Rest; dir = (world.Map.Hearths[front ? world.LastHearth : world.AtHearth].Pos - u.Pos).Norm; }
                // Врагов рядом нет: каждый стоит по-своему, а не в боевой стойке
                if (rest == null && !moving && a.Target == null && (ease > 0.7f + i * 0.3f || hud.Triumphing)) rest = a.Stand;
                if (!a.Tick(dt, at, dir, moving, world.Speed, time, false, rest)) a.Go.SetActive(false);
                if (titan) fx.Cut(a, FistGlow, Fx.LeadCut, dt); else fx.Cut(a, HeroColor(u.Hero.Id), i == 0 ? Fx.LeadCut : Fx.MateCut, dt);
                if (!titan) a.Chill(world.Slowed > 0 && !world.Dead && !Grabbed ? 0.6f : 0);
                if (i == 0 && !titan && a.Go.activeSelf && !a.Dying && world.Worn[0] != null) fx.Edge(hud.WindowOpen ? 0 : dt, world.Worn[0].Id, a.Edge(0.3f), a.Edge(1f));
                if (!a.Dying) spots.Add(at, titan ? 1.3f : 0.62f);
                if (!a.Dying || world.Dead) gaps.Ours(Gfx.W(at), a.Tall); // павших за домом тоже видно
                if (!titan && !a.Dying && a.Stars == Content.StarLegend) fx.Legend(hud.WindowOpen ? 0 : dt, u.Pos, Models.StarGlow(u.Hero.Id));
                if (a.Skidded > 0 && !titan && !a.Look.Glides)
                {
                    tread.Scuff(at, a.Drift, 0.6f * a.Skidded);
                    fx.Skid(Gfx.W(at), a.Drift, DustColor(at), (a.Look.Heavy ? 1.35f : 1.1f) * a.Skidded);
                    if (i == 0) sfx.Play(Steps[Map.ZoneOf(at)], at, 0.62f, 1.3f * a.Skidded);
                }
                if (a.Stepped && titan) { V2 sole = a.Sole; tread.Sole(sole, u.Dir, 1.05f, 0.62f); giant.Step(sole, DustColor(sole)); shake = Mathf.Max(shake, 0.2f); sfx.Play("titan_step", u.Pos); }
                else if (a.Stepped && a.Look.Glides) fx.Dust(Gfx.W(at - dir * 0.4f), Mist, 2, 0.45f, 0.5f);
                else if (a.Stepped)
                {
                    bool heavy = a.Look.Heavy;
                    tread.Step(at, dir, heavy ? 0.72f : 0.6f, ref a.Foot);
                    fx.Dust(Gfx.W(at), DustColor(at), heavy ? 2 : 1, 0.7f, heavy ? 0.55f : 0.42f);
                    sfx.Play(Steps[Map.ZoneOf(at)], at, heavy ? 0.82f : 1f, i == 0 ? 1f : 0.55f);
                }
            }
            if (heroes.Count == world.Party.Count) return;
            // Отряд собрали заново: прежние бойцы уходят со сцены насовсем
            gone.Clear();
            foreach (var kv in heroes) if (!world.Party.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var u in gone) { heroes[u].Retire(); heroes.Remove(u); }
        }

        /// <summary>Дыхание дракона, огненный дождь, гейзеры и горящие враги.</summary>
        void Fires(float dt)
        {
            Enemy breathing = null;
            foreach (var e in world.Enemies) if (e.Breath > 0 && e.Alive && enemies[e.Index] != null) breathing = e;
            fx.Breath(hud.WindowOpen ? 0 : dt, breathing, breathing == null ? Vector3.zero : enemies[breathing.Index].Mouth);
            fx.Perils(hud.WindowOpen ? 0 : dt, time, hud.Triumphing ? noHazards : world.Hazards);
            fx.Burning(dt, world.Enemies, world.Pos);
            fx.Charms(hud.WindowOpen ? 0 : dt, time, world.Enemies, enemies, world.Pos);
            fx.Crowns(hud.WindowOpen && !podium.Shown ? 0 : dt, time, podium.Shown ? podium.Demo : world.Feats);
            Enemy boss = null, stunned = null, under = null, raging = null, cursed = null;
            foreach (var e in world.Enemies)
            {
                if (e.Hex > 0 && e.Alive && !e.Under && enemies[e.Index] != null) cursed = e;
                if (!e.Def.Boss || !e.Alive || enemies[e.Index] == null || V2.Dist(e.Pos, world.Pos) > 20) continue;
                boss = e;
                if (e.Stun > 0) stunned = e;
                if (e.Under) { if (e.Act == BossMove.Burrow) under = e; } else if (e.Enraged) raging = e;
            }
            float still = hud.WindowOpen ? 0 : dt;
            fx.Dig(still, time, under);
            fx.Dizzy(time, stunned, boss == null ? 0 : enemies[boss.Index].Tall + 0.35f);
            fx.Regalia(still, time, boss != null && !boss.Under ? boss : null, world.FormOf(boss), boss == null ? 0 : enemies[boss.Index].Tall);
            bool dark = boss != null && boss.Def.Body == Body.Necro && !boss.Under;
            fx.Court(still, time, dark ? boss : null, dark ? enemies[boss.Index] : null);
            fx.Rage(still, raging, boss == null ? 0 : enemies[boss.Index].Tall);
            fx.Frost(still, world.Slowed > 0 && !world.Dead && !Grabbed, world.Pos);
            fx.Hold(still, world.Slowed > 0 && !world.Dead && Grabbed, world.Pos);
            fx.Leash(still, boss != null && !boss.Under && world.Shielded(boss) ? boss : null, world.Enemies, boss == null ? 0 : enemies[boss.Index].Tall);
            fx.SetAura(still, world.Dead || world.IsTitan ? -1 : world.SetOn, world.Pos);
            fx.Hasten(still, world.Haste > 0 && !world.Dead, world.Party);
            fx.Curse(still, time, cursed, cursed == null ? 0 : enemies[cursed.Index].Tall + 0.95f);
            if (boss != null && boss.Act == BossMove.Rush && boss.Step > 0) { fx.Dust(Gfx.W(boss.Pos - boss.Dir * 0.8f, 0.1f), DustColor(boss.Pos), 1, 2.2f, 1.5f); shake = Mathf.Max(shake, 0.28f); }
            if (under != null) shake = Mathf.Max(shake, 0.2f);
            if (breathing != null && breathing.Breath < Content.BreathTime) shake = Mathf.Max(shake, 0.22f);
        }

        /// <summary>Отряд держат руки мертвецов, а не холод.</summary>
        bool Grabbed { get { return world.Duel != null && world.Duel.Def.Body == Body.Necro; } }

        /// <summary>Следит за обликом: звёзды меняют его каждому герою, а вещи носит тот, кто ведёт отряд.</summary>
        void Dress(Actor a, HeroDef h, bool leads)
        {
            int stars = a.Stars >= 0 && hud.Awaits(h.Id) ? a.Stars : world.StarsOf(h);
            attire.PutOn(a, h, stars, leads, true);
        }

        /// <summary>Новые вещи на ведущем. Пока открыто окно, поля не видно, поэтому ведущий красуется, когда оно закроется.</summary>
        void Flaunt()
        {
            Actor a;
            if (!flaunt || hud.WindowOpen || hud.Scene || world.Dead || world.IsTitan || !heroes.TryGetValue(world.Party[0], out a)) return;
            flaunt = false;
            a.Hit(Color.white, new V2(0, 0));
            GearDef g = world.Worn[(int)GearSlot.Weapon];
            fx.Rise(Gfx.W(world.Pos, 0.2f), g == null ? Ui.Gold : Ui.RarityColor(g.Rarity), 14, 0.7f);
            if (!world.InCombat && !world.Party[0].Moving) a.Cheer();
        }

        /// <summary>Набор собран или разобран: первому радуемся, кнопку снаряжения обновляем в любом случае.</summary>
        void WatchGear()
        {
            Flaunt();
            bool same = true;
            for (int i = 0; i < outfit.Length; i++) { same &= outfit[i] == world.Worn[i]; outfit[i] = world.Worn[i]; }
            if (same) return;
            bool first = wornSet == int.MinValue;
            int set = world.SetOn;
            if (!first && set > 0 && set != wornSet)
            {
                hud.SetNews(set);
                fx.Ring(world.Pos, Ui.Gold, 3f, 0.6f);
                fx.Rise(Gfx.W(world.Pos, 0.2f), new Color(1f, 0.85f, 0.45f, 1f), 26, 0.8f);
                sfx.Play("star_up");
            }
            wornSet = set;
            flaunt = !first;
            hud.Refresh();
        }

        const float FireSide = 1.75f;
        V2 petAside;
        float napIn, snoreIn;
        bool snoreBig;

        void Pet(float dt)
        {
            Companion p = world.Buddy;
            string id = p == null ? null : p.Def.Id;
            if (id != petId)
            {
                if (pet != null) { fx.Dust(pet.Go.transform.position, DustColor(world.Pos), 6, 1f, 0.6f); Destroy(pet.Go); }
                pet = null;
                petId = id;
                hud.Refresh();
                if (id == null) return;
                pet = new Actor(Models.Pet(id), Models.Pet(id).Scale, stage, p.Def.Name) { Rests = true };
                pet.Face(p.Dir);
                pet.Veil(Gfx.Ours);
                pet.Ink(Gfx.InkOurs);
                pet.Reborn(true);
            }
            if (pet == null) return;
            bool hides = hud.PetComing(id);
            if (hides || !pet.Go.activeSelf && !pet.Dying && !hud.Crossing) pet.Go.SetActive(!hides);
            if (hides) return;
            pet.Grown = Podium.Growth(world.PetLevel(id));
            if (world.Dead && !pet.Dying) pet.Die();
            else if (!world.Dead && pet.Dying) pet.Reborn(true);
            bool moving = p.Moving && !hud.WindowOpen;
            V2 at = p.Pos, dir = p.Dir;
            if (hud.Crossing)
            {
                bool seen = Walk(world.Party.Count, pet, ref at, ref dir, ref moving);
                if (pet.Go.activeSelf != seen) { pet.Go.SetActive(seen); if (seen) pet.Reborn(true); }
                if (!seen) return;
            }
            // в самом костре не стоит: если остановился у пламени, отходит к краю камней
            V2 aside = new V2(0, 0);
            if (!moving && !pet.Dying)
                foreach (HearthDef h in world.Map.Hearths)
                {
                    V2 away = at - h.Pos;
                    float d = away.Len;
                    if (d < FireSide) aside = (d < 0.05f ? p.Dir * -1f : away.Norm) * (FireSide - d);
                }
            petAside = petAside + (aside - petAside) * Mathf.Min(1, dt * 5f);
            at = at + petAside;
            // У огня питомец потягивается, зевает и ложится боком к теплу. Летун спускается на землю
            Clip nap = null;
            if (hud.Triumphing) Pose(world.Party.Count, p.Pos, ref at, ref dir, ref moving);
            bool warm = calm > 2f && !moving && !hud.Crossing && !hud.Rising && !hud.Triumphing && hud.TalkFolk < 0 && !pet.Dying;
            if (!warm) napIn = 0;
            else
            {
                bool front = hud.FrontShown;
                if (napIn == 0 && !front) pet.Yawn();
                napIn += dt;
                V2 fire = (world.Map.Hearths[front ? world.LastHearth : world.AtHearth].Pos - at).Norm;
                V2 side = new V2(-fire.y, fire.x);
                if (side.y > 0) side = side * -1f; // мордой к игроку
                dir = (fire * 0.45f + side).Norm;
                if (front || napIn > 2.2f) nap = pet.Rest;
            }
            if (nap == null && (p.Foe == null && ease > 0.7f || hud.Triumphing || hud.Crossing || hud.WindowOpen)) nap = pet.Stand; // боевая стойка только рядом с врагом
            pet.Tick(dt, at, dir, moving, world.Speed * (p.Foe != null ? 1.35f : 1f), time, false, nap);
            if (pet.Doze > 0.95f && (snoreIn -= dt) <= 0)
            {
                snoreIn = snoreBig ? 1.9f : 0.55f;
                snoreBig = !snoreBig;
                if (nap != null && nap.Name == "Nap") fx.Snore(pet.HeadAt + new Vector3(0.12f, 0.22f, 0), !snoreBig, hud.FrontShown ? 1 : 1.55f); // сверху камера дальше
            }
            Antics(pet, at, dir, dt);
            if (!pet.Dying) spots.Add(at, 0.6f);
            if (pet.Stepped && !p.Def.Flies) tread.Step(at, p.Dir, 0.36f, ref pet.Foot);
            if (pet.Stepped && !p.Def.Flies) fx.Dust(Gfx.W(at), DustColor(at), 1, 0.5f, 0.28f);
            if (id != "fire" && id != "fawn" && id != "drake" && id != "mosol" || world.Dead) return;
            petTrail += dt;
            if (petTrail < (id == "fire" ? 0.04f : id == "drake" || id == "mosol" ? 0.12f : moving ? 0.07f : 0.2f)) return;
            petTrail = 0;
            if (id == "fire") fx.PetTrail(Gfx.W(at - p.Dir * 0.75f, Models.Pet(id).Lift + 0.25f), new Color(1f, 0.5f, 0.12f, 1f), 0.2f, -0.5f);
            else if (id == "drake") fx.PetTrail(Gfx.W(at + p.Dir * 0.4f, Models.Pet(id).Lift + 0.5f), new Color(1f, 0.45f, 0.12f, 1f), 0.12f, 0.6f); // дымит ноздрями
            else if (id == "mosol") fx.PetTrail(Gfx.W(at + p.Dir * 0.3f, 0.75f), Fx.SoulGreen, 0.1f, 0.5f); // тлеют глазницы
            else fx.PetTrail(Gfx.W(at, 0.7f), new Color(0.75f, 0.85f, 1f, 1f), 0.13f, 0.5f);
        }

        /// <summary>Мертвец на стороне отряда: Id говорит, какой это Servant, 0 — тело свободно и ждёт следующего.</summary>
        class Risen { public int Id; public Actor Body; public V2 At; }
        readonly List<Risen> risers = new List<Risen>();
        static readonly Color ServantTint = new Color(0.72f, 1f, 0.9f, 1f), ServantOver = new Color(0.3f, 1f, 0.75f, 0.2f);
        float servantTrail;

        /// <summary>Скелеты набора погоста: встают из земли, идут за отрядом, бьют врагов и рассыпаются.</summary>
        void Servants(float dt)
        {
            servantTrail += dt;
            bool glow = servantTrail > 0.14f;
            if (glow) servantTrail = 0;
            foreach (var s in world.Servants)
            {
                Risen r = Rouse(s);
                bool moving = s.Moving && !hud.WindowOpen;
                r.Body.Tick(dt, s.Pos, s.Dir, moving, world.Speed * (s.Foe != null ? 1.25f : 1f), time, false, s.Foe == null && ease > 0.7f ? r.Body.Stand : null);
                spots.Add(s.Pos, 0.5f);
                if (r.Body.Stepped) tread.Step(s.Pos, s.Dir, 0.5f, ref r.Body.Foot);
                if (r.Body.Stepped) fx.Dust(Gfx.W(s.Pos), DustColor(s.Pos), 1, 0.5f, 0.3f);
                if (glow) fx.PetTrail(Gfx.W(s.Pos + s.Dir * 0.15f, 1.55f), Fx.SoulGreen, 0.11f, 0.6f); // тлеют глазницы
            }
            foreach (var r in risers)
            {
                if (r.Id == 0 || Serves(r.Id)) continue;
                if (!r.Body.Dying) r.Body.Die(new V2(0, 0));
                if (r.Body.Tick(dt, r.At, new V2(0, 1), false, 0, time, false)) { fx.Crumble(r.Body, dt); continue; }
                r.Body.Go.SetActive(false);
                r.Id = 0;
            }
        }

        bool Serves(int id) { foreach (var s in world.Servants) if (s.Id == id) return true; return false; }
        Risen RisenOf(int id) { foreach (var r in risers) if (r.Id == id) return r; return null; }

        Risen Rouse(Servant s)
        {
            Risen r = RisenOf(s.Id) ?? RisenOf(0);
            if (r == null)
            {
                EnemyDef d = Content.Enemy(Content.ThrallId);
                risers.Add(r = new Risen { Body = new Actor(Models.Enemy(d), 0.95f, stage, "servant") });
                r.Body.Gild(ServantTint, ServantOver);
                r.Body.Veil(Gfx.Ours);
                r.Body.Ink(Gfx.InkOurs);
            }
            r.At = s.Pos;
            if (r.Id == s.Id) return r;
            r.Id = s.Id;
            r.Body.Go.SetActive(true);
            r.Body.Face(s.Dir);
            r.Body.Unearth();
            return r;
        }

        const float ThroughTrees = 9;
        /// <summary>На какой секунде листа с новостями хозяин новой земли подаёт голос.</summary>
        const float HostRoars = 1.3f;
        bool hosted;

        void Enemies(float dt)
        {
            Beckon(dt);
            V2 c = new V2(eye.x, eye.z), goal = c;
            // Пока идёт разговор, по одному готовим тех, кого покажет облёт. В самом полёте новых не собираем, чтобы камера шла ровно
            bool soon = hud.TalkFolk >= 0 && world.QuestGoal(out goal) || hud.Leaving(out goal), flying = hud.Far > 0 && hud.Far < 0.98f && hud.Zoom <= 0;
            // За краем экрана есть запас, поэтому новых хватает по одному за кадр. Всех разом собираем, только когда камера перескочила
            bool room = true, jumped = V2.Dist(c, seenFrom) > 3;
            seenFrom = c;
            float deep = hud.Passing ? 30 : 17; // над новой землёй камера видит дальше, до логова её хозяина
            Enemy host = hud.Passing ? hud.PassHost : null;
            if (host == null) hosted = false;
            else if (!hosted && hud.PassRest > HostRoars && enemies[host.Index] != null)
            {
                hosted = true;
                enemies[host.Index].Act("Roar", 0.4f);
                fx.Roar(host.Pos, DustColor(host.Pos), false);
                shake = Mathf.Max(shake, 0.35f);
                sfx.Play(Voice(host.Def), host.Pos, 0.8f, 0.55f);
            }
            foreach (var e in world.Enemies)
            {
                Actor a = enemies[e.Index];
                bool near = Mathf.Abs(e.Pos.x - c.x) < 11 && e.Pos.y - c.y > -11 && e.Pos.y - c.y < deep;
                if (a == null)
                {
                    if (near && e.Alive && !room && !jumped) continue;
                    bool rose = unseen[e.Index] && near;
                    unseen[e.Index] = near && !e.Alive;
                    if (!e.Alive) continue;
                    bool ahead = soon && Mathf.Abs(e.Pos.x - goal.x) < 9 && e.Pos.y - goal.y > -10 && e.Pos.y - goal.y < 15;
                    if (ahead) soon = false; else if (!near || flying) continue;
                    room = false;
                    enemies[e.Index] = a = new Actor(Models.Enemy(e.Def), e.Def.Scale, stage, e.Def.Name);
                    a.Face(e.Def.Rooted ? thicket.Lean(e) : e.Dir);
                    if (!e.Def.Static) a.Ink(Gfx.InkTheirs);
                    if (e.Def.Rooted && Thicket.Of(e.Def).Topples) a.Shelter(); // валуны и кристаллы низкие, а клетка решётчатая: за ними бойца и так видно
                    if (Thicket.Takes(e.Def)) thicket.Trim(e, a);
                    if (rose) { if (e.Def.Rooted) a.Regrow(); else a.Reborn(true); }
                    if (e.Def.Vip > 0) a.Gild(Scenery.Gilt, Color.clear);
                    if (world.FormOf(e) != null) { Aspect look = Aspect.Of(world.FormOf(e)); a.Gild(look.Tint, look.Over); }
                    if (world.HoldsGem(e)) { Color g = Altar.Colors[e.Def.Gem - 1]; a.Gild(Color.white, new Color(g.r, g.g, g.b, 0.2f)); }
                    if (e.Def.Body == Body.Cage) captives.Settle(e, a);
                }
                if (e.Def.Kin != null) WearColours(e, a);
                if (e.Alive && a.Dying) { if (e.Def.Rooted) { a.Regrow(); thicket.Trim(e, a); } else { a.Reborn(true); Comeback(e, a); } }
                else if (!e.Alive && !a.Dying) { a.Go.SetActive(false); continue; }
                a.Soars = e.Rain > 0 && e.Alive;
                bool on = near && !e.Under && !InLens(e.Pos, 2) && (e.Alive || a.Dying && a.Go.activeSelf);
                if (a.Go.activeSelf != on) a.Go.SetActive(on);
                if (on && !e.Def.Boss && !e.Def.Static) { a.KeepOff(dt, e.Alive && e.Angry && V2.Dist(e.Pos, world.Pos) < 4.5f, e.Def.Radius + Mathf.Min(e.Def.Range, e.Def.Shoots ? e.Def.Range : 1.3f)); Gfx.Stand(e, a.Berth); }
                if (on && !a.Tick(dt, e.Pos, e.Def.Rooted ? thicket.Lean(e) : e == host ? new V2(0, -1) : e.Dir, e.Moving && e.Alive, e.Act == BossMove.Rush ? Content.RushSpeed : e.Raid ? RaidPace(e) : e.Round != null ? RidePace(e) : e.Dash > 0 ? World.DashSpeed(e) * e.Pace : e.Angry || V2.Dist(e.Pos, e.Home) > 3 ? e.Def.Speed * e.Pace : e.Def.Speed * 0.45f, time, e.Def.Body == Body.Cage, e.Stun > 0 ? a.Dizzy : a.Look.Eases && !e.Angry && !e.Raid && e.Scared <= 0 ? a.Stand : null)) a.Go.SetActive(false);
                if (on && a.Stepped && !a.Soars && !a.Look.Glides) { if (a.Fours) tread.Paws(Gfx.Stands(e), e.Dir, Mathf.Clamp(a.Width, 0.35f, 2.2f), ref a.Foot); else tread.Step(e.Pos, e.Dir, Mathf.Clamp(a.Width, 0.35f, 1.8f), ref a.Foot); }
                if (on && e.Round != null) Ride(e, a);
                if (on && a.Dying) fx.Crumble(a, dt);
                if (on && e.Alive) fx.Cut(a, e.Def, dt);
                if (on && e.Alive) Coat(e, a);
                if (on && e.Alive) fx.Essences(a, hud.WindowOpen ? 0 : dt);
                if (on && e.Alive) fx.Gaze(a, hud.WindowOpen && !hud.Scene ? 0 : dt);
                if (on && e.Alive && e.Def.Vip > 0 && !hud.WindowOpen) fx.Gilded(a, e.Pos, e.Def.Radius, dt);
                if (on && e.Alive && Thicket.Takes(e.Def)) thicket.Trim(e, a);
                if (on) a.Chill(!e.Alive ? 0 : e.Frozen > 0 && a.Iced ? 1 : e.Chill > 0 ? 0.6f : 0);
                // Врага за деревом видно, пока он рядом или гонится за отрядом
                if (on && !e.Def.Static) a.Veil(e.Angry || V2.Dist(e.Pos, world.Pos) < ThroughTrees ? Gfx.Theirs : null);
                if (on) gaps.Foe(e, Gfx.W(e.Pos), a.Tall, e.Alive && (e.Angry && !e.Def.Static || e.SinceHurt < 1.5f), e.Alive && !e.Def.Static && !e.Def.Rooted, dt, world.Pos);
                a.Frozen = e.Frozen > 0 && e.Alive;
                if (on && e.Alive && e.Habit != Habit.None) Meet(e);
                if (on && e.Alive && a.Look.Bored != null) { a.Loaf(dt, e.Angry || e.Scared > 0, e.Moving || a.Frozen || e.Stun > 0); Antics(a, e.Pos, e.Dir, dt); }
                if (on && e.Def.Boss) a.Wrath(e.Enraged && e.Alive);
                if (on && e.Alive) spots.Add(Gfx.Stands(e), a.Width);
            }
            captives.Tick(dt, time, c, spots);
        }

        /// <summary>Перекрашивает зверя, когда в нём поселилась душа, за него назначили награду или новый круг дал ему повадку.</summary>
        void Coat(Enemy e, Actor a)
        {
            int coat = e.Haunted ? 1 : e.Wanted ? 2 : e.Habit != Habit.None ? 2 + (int)e.Habit : 0;
            if (a.Coat == coat) return;
            a.Coat = coat;
            a.Grown = e.Wanted ? 1.22f : 1;
            Color tint = Color.white, over = Color.clear;
            if (e.Haunted) { tint = Grove.HauntTint; over = Grove.Haunt; }
            else if (e.Wanted) { tint = WantedTint; over = WantedGlow; }
            else if (coat > 0) Fx.Coat(e.Habit, out tint, out over);
            a.Gild(tint, over);
        }

        /// <summary>Первая встреча с новой повадкой за игру: чем она опасна и что делать.</summary>
        void Meet(Enemy e)
        {
            int i = (int)e.Habit;
            if (toldHabit[i] || hud.WindowOpen || hud.Far > 0 || V2.Dist(e.Pos, world.Pos) > 6.5f) return;
            toldHabit[i] = true;
            HabitDef habit = Content.HabitOf(e.Habit);
            hud.Toast(habit.Icon, World.Called(e), habit.Hint, Urge.Now);
        }
        bool[] toldHabit = new bool[4];

        /// <summary>Ватага шагает, в драке и на отходе бежит.</summary>
        float RaidPace(Enemy e) { return e.Angry ? e.Def.Speed * e.Pace : world.RaidStage == RaidStage.Leave ? e.Def.Speed * 1.15f : Mathf.Min(2.3f, e.Def.Speed); }

        /// <summary>Чьи цвета сейчас на каждом меченом звере.</summary>
        readonly Dictionary<int, string> colours = new Dictionary<int, string>();

        /// <summary>Попона в цветах героя, чью копию даёт зверь. Когда в отряде появляется новый герой, она меняется.</summary>
        void WearColours(Enemy e, Actor a)
        {
            string hero = world.HeroOf(e), now;
            if (colours.TryGetValue(e.Index, out now) && now == hero) return;
            colours[e.Index] = hero;
            a.Drape(Models.Cloth(hero));
        }

        float shine;

        /// <summary>Под мечеными рядом с отрядом расходится круг в цвет героя, чтобы глаз их сразу находил.</summary>
        void Beckon(float dt)
        {
            shine -= dt;
            if (shine > 0) return;
            shine = 1.5f;
            foreach (var e in world.Enemies)
            {
                if (e.Def.Kin == null || !e.Alive || e.Angry || V2.Dist(e.Pos, world.Pos) > 10) continue;
                Color c = Color.Lerp(Models.Cloth(world.HeroOf(e)), Color.white, 0.35f);
                fx.Ring(e.Pos, new Color(c.r, c.g, c.b, 0.8f), 1.7f, 0.9f);
            }
        }

        /// <summary>Звук шага по земле каждой локации.</summary>
        /// <summary>Дымка, которая остаётся за плывущей Марой.</summary>
        static readonly Color Mist = new Color(0.62f, 0.52f, 0.86f, 0.6f);
        static readonly string[] Steps = { "grass", "gravel", "crunch", "sand", "ash", "grass" };

        /// <summary>Люди и гоблины машут железом, а не кусают.</summary>
        static bool Armed(EnemyDef d) { return d.Body >= Body.Bandit && d.Body != Body.Rider || d.Body == Body.Imp || d.Body == Body.Stoker; }

        static bool Stony(EnemyDef d) { return d.Body == Body.Golem || d.Body == Body.Beetle || d.Body == Body.Mummy || d.Body == Body.FrostLord || d.Body == Body.Turtle || d.Body == Body.Stoker; }

        /// <summary>Скелеты стучат костями.</summary>
        static bool Bony(EnemyDef d) { return d.Body == Body.Skeleton || d.Body == Body.BoneArcher || d.Body == Body.BoneMage || d.Body == Body.GraveGuard; }

        /// <summary>Чем звучит гибель: стуком костей, камнями, звоном льда, шипением углей, шорохом песка.</summary>
        void DeathSound(EnemyDef d, Actor a, V2 at)
        {
            Ending of = a != null ? a.Look.Ends : Ending.Chunks;
            if (Bony(d)) sfx.Play("bones", at);
            else if (of == Ending.Ice) sfx.Play("shatter", at, 1.25f, 0.55f);
            else if (Stony(d)) sfx.Play("rubble", at, 1, 0.6f);
            else sfx.Play("fall", at);
            if (of == Ending.Embers) sfx.Play("ash", at, 1.2f, 0.4f);
            else if (of == Ending.Wisps) sfx.Play("soul", at, 0.8f, 0.5f);
            else if (of == Ending.Sand) sfx.Play("sand", at, 1.1f, 0.6f);
            else if (of == Ending.Feathers) sfx.Play("flutter", at, 1, 0.6f);
        }

        /// <summary>Чем звучит попадание: костью, камнем панциря или тем, чем ударили.</summary>
        static string HitSound(EnemyDef d, DamageType t) { return Bony(d) && t != DamageType.Magic ? "bone" : Stony(d) && t != DamageType.Magic ? "stone" : t == DamageType.Melee ? "hit" : t == DamageType.Ranged ? "thud" : "spark"; }

        static string Voice(EnemyDef d) { return d.Body == Body.Dragon ? "dragon" : d.Body == Body.Necro ? "wail" : d.Body == Body.King || d.Body == Body.Scorpion ? "screech" : "roar"; }

        public static Color DustColor(V2 p) { int z = Map.ZoneOf(p); return MeshKit.Hex(z == 0 ? 0xA8926A : z == 1 ? 0xBBAA94 : z == 2 ? 0xF2F8FF : z == 3 ? 0xE3BF85 : z == 5 ? 0x7A6E60 : 0x8E7F7A); }

        float bleatIn;
        /// <summary>Вскрикивает с перепугу. Голос один на всех, но у большого зверя он ниже; кролик молчит, птица кудахчет.</summary>
        void Bleat(Enemy e, Actor a)
        {
            if (e.Def.Body == Body.Rabbit) return;
            if (e.Def.Body == Body.Bird) sfx.Play("cluck", e.Pos, 1.05f + Random.value * 0.15f, 0.5f);
            else sfx.Play("bleat", e.Pos, Mathf.Clamp(1.12f / Mathf.Pow(Mathf.Max(0.5f, a.Tall), 0.55f), 0.5f, 1.3f) * (0.95f + Random.value * 0.1f), 0.42f);
        }

        static Color HitColor(DamageType t) { return t == DamageType.Magic ? new Color(0.55f, 0.85f, 1f, 1f) : t == DamageType.Ranged ? new Color(1f, 0.85f, 0.5f, 1f) : new Color(1f, 0.66f, 0.3f, 1f); }

        Vector3 Above(Enemy e) { return Gfx.W(Gfx.Stands(e), Models.Enemy(e.Def).Height * e.Def.Scale + 0.5f); }

        static Color ColorOf(EnemyDef d)
        {
            switch (d.Body)
            {
                case Body.Sheep: return MeshKit.Hex(0xF3E9D8);
                case Body.Hedgehog: return MeshKit.Hex(0x6B5140);
                case Body.Turtle: return MeshKit.Hex(0x8A8378);
                case Body.Owl: return MeshKit.Hex(0xE6EDF6);
                case Body.Rabbit: return MeshKit.Hex(0xD9B48F);
                case Body.Bird: return MeshKit.Hex(0x2D4654);
                case Body.Cage: return MeshKit.Hex(0x6B4326);
                case Body.Deer: return MeshKit.Hex(0xB9713C);
                case Body.Golem: case Body.Beetle: return MeshKit.Hex(0x8B8178);
                case Body.Yeti: case Body.Spirit: case Body.FrostLord: return MeshKit.Hex(0xBFEFFF);
                case Body.Camel: case Body.Mummy: return MeshKit.Hex(0xDDBB82);
                case Body.Lizard: case Body.Cactus: return MeshKit.Hex(0x7E9A4C);
                case Body.Scorpion: return MeshKit.Hex(0x9A3626);
                case Body.Djinn: return MeshKit.Hex(0x7A4CB4);
                case Body.King: return MeshKit.Hex(0x4A3860);
                case Body.Hound: case Body.Stoker: return MeshKit.Hex(0x4A3E44);
                case Body.Salamander: case Body.Cinder: return MeshKit.Hex(0xE8641E);
                case Body.Dragon: return MeshKit.Hex(0x9C2A20);
                case Body.Goblin: case Body.Rider: return MeshKit.Hex(0x7E9A3C);
                case Body.Bandit: case Body.Robber: case Body.Chief: case Body.Brute: case Body.Bowman: case Body.Raider: case Body.Hunter: return MeshKit.Hex(0x7A5A3E);
                case Body.Skeleton: case Body.BoneArcher: case Body.GraveGuard: case Body.BoneMage: return MeshKit.Hex(0xD8CCAC);
                case Body.Ghost: return MeshKit.Hex(0x9CEFE4);
                case Body.Butcher: return MeshKit.Hex(0x8E5A4C);
                case Body.Necro: return MeshKit.Hex(0x3C3050);
                case Body.Zealot: case Body.Pyro: case Body.Smith: return MeshKit.Hex(0x6A3A2A);
                default: return MeshKit.Hex(0x6F6A70);
            }
        }

        /// <summary>След удара Искры берёт цвет её клинка. Когда ведёт не она, клинок отряда у другого.</summary>
        Color BladeColor(bool leads)
        {
            GearDef g = leads ? world.Worn[(int)GearSlot.Weapon] : null;
            switch (g == null ? "" : g.Id)
            {
                case "cleaver": return new Color(1f, 0.52f, 0.38f, 0.95f);
                case "icicle": return new Color(0.5f, 0.9f, 1f, 1f);
                case "sun": return new Color(1f, 0.86f, 0.3f, 1f);
                case "fang": return new Color(1f, 0.46f, 0.12f, 1f);
                case "sickle": return new Color(0.42f, 1f, 0.6f, 1f);
                default: return new Color(1f, 0.74f, 0.38f, 0.95f);
            }
        }

        Color HeroColor(string id)
        {
            switch (id)
            {
                case "iskra": return BladeColor(world.Party[0].Hero.Id == id);
                case "grom": return new Color(0.6f, 0.8f, 1f, 0.95f);
                case "veresk": return new Color(0.55f, 0.95f, 0.63f, 1f);
                case "sever": return new Color(0.7f, 0.93f, 1f, 1f);
                case "yara": return new Color(0.4f, 1f, 0.9f, 1f);
                case "bulat": return new Color(1f, 0.55f, 0.22f, 1f);
                case "zola": return new Color(1f, 0.5f, 0.12f, 1f);
                case "mara": return Fx.Reaping;
                case "voron": return new Color(0.5f, 0.66f, 1f, 1f);
                default: return new Color(1f, 0.93f, 0.8f, 1f);
            }
        }

        /// <summary>Зелёная волна и искры: кто-то в отряде стал сильнее.</summary>
        void Grown(V2 at)
        {
            fx.Ring(at, new Color(0.5f, 1f, 0.55f, 1f), 2.2f, 0.5f);
            fx.Rise(Gfx.W(at, 0.2f), new Color(0.6f, 1f, 0.55f, 1f), 18, 0.6f);
        }

        /// <summary>Зверь вернулся на глазах у отряда: кольцо раскрылось на земле, и он выскочил из него.</summary>
        void Comeback(Enemy e, Actor a)
        {
            if (V2.Dist(e.Pos, world.Pos) > 14 || e.Def.Static) return;
            float wide = Mathf.Clamp(e.Def.Radius, 0.4f, 2);
            fx.Ring(e.Pos, new Color(0.45f, 1f, 0.35f, 1f), 1 + wide * 1.8f, 0.45f);
            fx.Rise(Gfx.W(e.Pos, 0.1f), new Color(0.65f, 1f, 0.45f, 1f), e.Def.Boss ? 24 : 10, wide);
            fx.Dust(Gfx.W(e.Pos, 0.1f), DustColor(e.Pos), e.Def.Boss ? 14 : 6, 1.6f, 0.6f + wide * 0.3f);
            if (!e.Def.Boss) a.Hop(0.42f, 0.45f);
        }

        /// <summary>Прибавка за врага долетела: отряд вспыхивает её цветом, а несколько подряд звучат всё выше.</summary>
        void Gained(Stat s, float value)
        {
            Color c = Gains.Glow(s);
            bars.Numbers.Gain(s, value);
            bool again = time - gainedAt < 1.8f;
            // Побед подряд много, и герои не должны всё время ходить розовыми: заливка только у первой, дальше кольцо у ног
            if (!again) foreach (var kv in heroes) if (!kv.Value.Dying) kv.Value.Glint(c, 0.4f);
            fx.Ring(world.Pos, new Color(c.r, c.g, c.b, again ? 0.55f : 1), 1.9f, 0.34f);
            fx.Rise(Gfx.W(world.Pos, 0.3f), c, again ? 5 : 9, 0.55f);
            streak = again ? Mathf.Min(streak + 1, Tune.Length - 1) : 0;
            gainedAt = time;
            sfx.Play("pick", Tune[streak]);
        }

        static readonly float[] Tune = { 1f, 1.122f, 1.26f, 1.498f, 1.682f, 2f };
        int streak;
        float gainedAt = -9;

        void CheerAll() { foreach (var u in world.Party) { Actor a; if (heroes.TryGetValue(u, out a) && !u.Moving) a.Cheer(); } PetGlad(); }

        /// <summary>Питомец радуется вместе с отрядом: прыгает, а летун делает круг.</summary>
        void PetGlad()
        {
            if (pet == null || pet.Dying || !pet.Go.activeSelf) return;
            pet.Smile(1.4f);
            if (napIn > 0) napIn = 0.01f; // проснулся и снова устраивается
            if (petId == "stone") pet.Cheer();
            else if (Content.Pet(petId).Flies) pet.Twirl(0.9f, 1);
            else pet.Hop(0.42f, 0.34f);
            fx.Hearts(pet.Go.transform.position + new Vector3(0, pet.Tall * 0.9f, 0), 4, 0.26f);
        }

        // ---------- Боссы ----------
        /// <summary>Рык: клип, волны по земле, дрожь и голос.</summary>
        void Bellow(Enemy e, float toHit)
        {
            Actor a = enemies[e.Index];
            if (a != null) a.Act("Roar", toHit);
            fx.Roar(e.Pos, DustColor(e.Pos), e.Def.Body == Body.Necro);
            shake = 1f;
            sfx.Play(Voice(e.Def), e.Pos, 0.85f);
        }

        /// <summary>Босс готовит свой приём: замах, звук и подсказка, куда деться.</summary>
        void Prelude(Enemy e)
        {
            Actor a = enemies[e.Index];
            string head, text, clip;
            float hit;
            switch (e.Act)
            {
                case BossMove.Rush: head = Lang.T("Рывок!"); text = Lang.T("Уйди с дороги: врежется и упадёт"); clip = "Roar"; hit = 0.6f; break;
                case BossMove.Cracks: head = Lang.T("Трещины!"); text = Lang.T("Встань между полосами"); clip = "Pound"; hit = Content.CrackWarn; break;
                case BossMove.Ring: head = Lang.T("Ледяное кольцо!"); text = Lang.T("Беги вплотную к нему, потом прочь"); clip = "Raise"; hit = Content.RingWarn; break;
                case BossMove.Grasp: head = Lang.T("Руки мертвецов!"); text = Lang.T("Уйди в сторону: схватят и удержат"); clip = "Cast"; hit = Content.GraspWarn; break;
                case BossMove.Shards: case BossMove.Brand: case BossMove.Beams:
                    var form = Content.FormOf(e.Act);
                    head = form.Trick + "!"; text = form.Hint;
                    clip = e.Act == BossMove.Shards ? "Raise" : e.Act == BossMove.Brand ? "Cast" : "Roar";
                    hit = e.Act == BossMove.Beams ? Content.BeamWarn : Content.ShardWarn; break;
                case BossMove.Raise: head = Lang.T("Поднимает мёртвых!"); text = Lang.T("Убей слуг: они прикрывают его"); clip = "Raise"; hit = Content.FadeTime; break;
                default: head = Lang.T("Ушёл под песок!"); text = Lang.T("Не стой на месте: ударит снизу"); clip = "Dive"; hit = Content.DiveTime; break;
            }
            if (a != null) a.Act(clip, hit);
            Tell(head, text);
            sfx.Play("warn");
            sfx.Play(e.Act == BossMove.Burrow ? "dig" : Voice(e.Def), e.Pos, 1, e.Act == BossMove.Burrow ? 1 : 0.6f);
        }

        /// <summary>Крупные слова о приёме. Что делать, пишем первые три раза, потом хватает одного названия.</summary>
        void Tell(string head, string text)
        {
            int told;
            cues.TryGetValue(head, out told);
            cues[head] = told + 1;
            hud.Cue(head, told < 3 ? text : null);
        }

        /// <summary>Великан ударил по земле: трава ложится, а тем, кто рядом, это слышно и видно по камере.</summary>
        void Pounded(V2 at, float wide, float jolt)
        {
            tread.Press(at, wide, 0.9f);
            if (V2.Dist(at, world.Pos) > 9) return;
            shake = Mathf.Max(shake, jolt);
            if (jolt > 0.2f) sfx.Play("thud", at, 0.8f, 0.8f);
        }

        /// <summary>Земля под отрядом дрогнула: кто стоял в круге, того подбросило, кто рядом, тот едва подскочил.</summary>
        void Toss(V2 at, float radius)
        {
            if (world.IsTitan) return;
            Actor a;
            foreach (var u in world.Party)
            {
                float far = V2.Dist(u.Pos, at) - radius;
                if (far < 1.6f && heroes.TryGetValue(u, out a) && !a.Dying) a.Hop(far < 0.3f ? 0.46f : 0.28f, far < 0.3f ? 0.6f : 0.16f);
            }
        }

        /// <summary>Люди горы готовят приём: горшок уже летит, молот занесён.</summary>
        void Threat(GameEvent e)
        {
            if (e.Id == "Hands" || e.Id == "Grave") { if (time != stirred) { stirred = time; sfx.Play("grave", e.From, e.Id == "Hands" ? 1.2f : 0.9f, 0.7f); } return; }
            if (e.Id == "Pot")
            {
                sfx.Play("fireball", e.Enemy.Pos, 1.25f, 0.5f);
                if (!toldPot) { toldPot = true; hud.Toast("skull", Lang.T("Горшок с огнём"), Lang.T("Уйди из круга, пока он не разбился"), Urge.Now); }
                return;
            }
            Actor a = enemies[e.Enemy.Index];
            if (e.Id == "Leap")
            {
                if (a != null) { a.Hop(Content.LeapTime, 1.5f + 0.3f * a.Tall); a.Attack(Content.LeapTime, false); }
                sfx.Play("rush", e.Enemy.Pos, 1.5f, 0.45f);
                sfx.Play(Voice(e.Enemy.Def), e.Enemy.Pos, 1.15f, 0.5f);
                return;
            }
            if (e.Id == "Flare") { sfx.Play("inhale", e.From, 1.35f, 0.6f); return; }
            if (a != null) a.Act("Pound", Content.QuakeWarn);
            sfx.Play("warn", e.From, 0.8f, 0.6f);
            if (!toldQuake) { toldQuake = true; hud.Toast("skull", e.Enemy.Def.Id == "butcher" ? Lang.T("Мясник заносит тесак") : Lang.T("Кузнец заносит молот"), Lang.T("Отбеги, пока он не ударил в землю"), Urge.Now); }
        }

        /// <summary>Горшок разбился или молот ударил в землю.</summary>
        void Landed(GameEvent e)
        {
            bool near = V2.Dist(e.From, world.Pos) < 9;
            if (e.Id == "Hands")
            {
                fx.Grab(e.From, e.Value);
                if (near) shake = Mathf.Max(shake, 0.3f);
                sfx.Play("bone", e.From, 0.7f, 0.8f);
                sfx.Play("emerge", e.From, 1.5f, 0.35f);
                return;
            }
            if (e.Id == "Pot")
            {
                fx.Shatter(e.From, e.Value);
                sfx.Play("crack", e.From, 1.4f, 0.55f);
                sfx.Play("fire", e.From, 1.1f, 0.6f);
                return;
            }
            if (e.Id == "Leap")
            {
                fx.Pounce(e.From, e.Value, DustColor(e.From));
                tread.Press(e.From, e.Value * 0.6f, 0.75f);
                if (near) shake = Mathf.Max(shake, 0.28f);
                sfx.Play("thud", e.From, 0.8f, 0.9f);
                return;
            }
            if (e.Id == "Flare")
            {
                fx.BlowUp(e.From, e.Value);
                if (near) shake = Mathf.Max(shake, 0.4f);
                sfx.Play("boom", e.From, 1.2f, 0.8f);
                return;
            }
            fx.Quake(e.From, e.Value);
            if (near) shake = Mathf.Max(shake, 0.5f);
            sfx.Play("slam", e.From, 1.15f, 0.8f);
        }

        /// <summary>Приём сработал. Несколько полос бьют в один миг, замах для следующей волны начинается один раз.</summary>
        void Struck(GameEvent e)
        {
            BossMove of = (BossMove)System.Enum.Parse(typeof(BossMove), e.Id);
            if (of == BossMove.Raise) { shake = Mathf.Max(shake, 0.4f); return; } // дальше мертвеца показывает Ev.Raised
            fx.Strike(of, (HazardShape)e.Unit, e.From, e.To, e.Value);
            if ((HazardShape)e.Unit == HazardShape.Circle) tread.Press(e.From, e.Value * 0.8f, 0.75f);
            shake = Mathf.Max(shake, of == BossMove.Burrow ? 1f : of == BossMove.Shards ? 0.45f : 0.8f);
            if (time == struck) return;
            struck = time;
            sfx.Play(of == BossMove.Cracks ? "crack" : of == BossMove.Ring || of == BossMove.Shards ? "ice" : of == BossMove.Brand ? "boom" : "emerge", e.From, of == BossMove.Shards ? 1.35f : 1);
            sfx.Play("slam", e.From, 1.05f, 0.6f);
            Actor a = enemies[e.Enemy.Index];
            float next = 0;
            foreach (var h in world.Hazards) if (h.Of == of && !h.Mark) next = h.Warn;
            if (next > 0 && a != null) a.Act("Pound", next);
        }

        void Show(GameEvent e)
        {
            Actor a;
            switch (e.Type)
            {
                case Ev.HeroAttack:
                    bool armed = false;
                    float muzzle = Fx.MuzzleHigh;
                    if (e.Unit < world.Party.Count && heroes.TryGetValue(world.Party[e.Unit], out a))
                    {
                        if (!a.Prepared) { a.Attack(0.06f, e.Crit); a.Target = world.Nearest(e.From, 9f); }
                        a.Prepared = false;
                        armed = a.Armed;
                        if (a.Doing == "Kneel") muzzle = Fx.MuzzleKneel;
                        if (a.Throwing != 0) fx.Boomerang(a, e.From, e.To, a.Doing == "Gale");
                    }
                    if (e.Damage == DamageType.Melee && Content.Hero(e.Id).Pierce > 0) { if (!e.Crit) fx.Thrust(e.From, e.To, HeroColor(e.Id), false); sfx.Play("spear", e.From); }
                    else if (e.Damage == DamageType.Melee) { if (!armed) fx.Slash(e.From, e.To - e.From, HeroColor(e.Id), e.Id == "bulat" ? 1.35f : e.Id == "grom" ? 1.2f : 1f, flip = !flip); sfx.Play("swing", e.From, e.Id == "bulat" ? 0.7f : e.Id == "grom" ? 0.78f : 1f); }
                    else if (Content.Hero(e.Id).Scatter > 0) { if (!e.Crit) { fx.Muzzle(e.From, (e.To - e.From).Norm, 1, muzzle); sfx.Play("musket", e.From); } } // у картечи свой залп, см. Scatter
                    else { if (e.Damage == DamageType.Magic) fx.Cast(e.From, (e.To - e.From).Norm, HeroColor(e.Id)); sfx.Play(e.Id == "vikhr" ? "disc" : e.Damage == DamageType.Ranged ? "bow" : e.Id == "veresk" ? "leaf" : e.Id == "zola" ? "fireball" : e.Id == "mara" ? "reap" : "cast", e.From, e.Id == "klyk" ? 0.85f : 1f); }
                    break;
                case Ev.Pierce:
                    fx.Thrust(e.From, e.To, HeroColor(e.Id), true);
                    sfx.Play("crit", 0.8f);
                    break;
                case Ev.Scatter:
                    fx.Volley(e.From, e.To);
                    sfx.Play("buckshot", e.From);
                    shake = Mathf.Max(shake, 0.32f);
                    foreach (var kv in heroes) if (kv.Key.Hero.Id == e.Id) kv.Value.Kick((e.From - e.To).Norm * 0.4f);
                    break;
                case Ev.Special:
                    if (world.Party[e.Unit].Hero.Scatter > 0) break;
                    if (e.Damage == DamageType.Melee && world.Party[e.Unit].Hero.Pierce > 0) { shake = Mathf.Max(shake, 0.25f); break; } // у копья свой след, см. Pierce
                    fx.Ring(e.From, e.Damage == DamageType.Melee ? new Color(1f, 0.6f, 0.2f, 1f) : e.Damage == DamageType.Magic ? new Color(0.5f, 1f, 0.6f, 1f) : new Color(1f, 0.9f, 0.6f, 1f), e.Damage == DamageType.Melee ? 3.2f : 1.8f, 0.35f);
                    if (e.Damage == DamageType.Melee) shake = Mathf.Max(shake, 0.35f);
                    break;
                case Ev.LeaderSet: NewLeader(e); break;
                case Ev.CrownOn: Perform(e); break;
                case Ev.CrownHit: CrownBlow(e); break;
                case Ev.Ascended:
                    hud.Celebrate(e.Id, Hud.Ascent);
                    dirty = true;
                    break;
                case Ev.EnemyAttack:
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Attack(e.Enemy.Def.Boss ? 0.5f : 0.35f, false);
                    fx.Heave(e.Enemy, enemies[e.Enemy.Index], (e.To - e.From).Norm, e.Enemy.Def.Boss ? 0.5f : 0.35f);
                    fx.Swing(e.Enemy, (e.To - e.From).Norm, e.Enemy.Def.Boss ? 0.5f : 0.35f, enemies[e.Enemy.Index] != null && enemies[e.Enemy.Index].Armed);
                    if (!e.Enemy.Def.Shoots && Armed(e.Enemy.Def)) sfx.Play("swing", e.Enemy.Pos, e.Enemy.Def.Radius > 0.5f ? 0.72f : 0.92f, 0.8f);
                    else if (!e.Enemy.Def.Shoots) sfx.Play("bite", e.Enemy.Pos, Mathf.Clamp(1.35f - e.Enemy.Def.Radius * 0.55f, 0.55f, 1.2f), e.Enemy.Def.Boss ? 1.4f : 0.7f);
                    else sfx.Play(e.Enemy.Def.Body == Body.Spirit || e.Enemy.Def.Body == Body.Djinn || e.Enemy.Def.Body == Body.Ghost || e.Enemy.Def.Body == Body.BoneMage || e.Enemy.Def.Body == Body.Necro ? "cast" : e.Enemy.Def.Body == Body.Cinder || e.Enemy.Def.Body == Body.Salamander ? "fireball" : "bow", e.Enemy.Pos, 0.8f, 0.7f);
                    break;
                case Ev.EnemyHit:
                    V2 push = (e.To - e.From).Len > 0.01f ? (e.To - e.From).Norm : (e.To - world.Pos).Norm;
                    a = enemies[e.Enemy.Index];
                    bool fist = world.IsTitan && e.Id == null;
                    if (fist) push = giant.Throw(e.Enemy.Def, a, push);
                    if (a != null) a.Hit(Fx.Spark(e.Id), e.Enemy.Def.Static ? new V2(0, 0) : push * (e.Crit ? 1.5f : 1), e.Crit, fist ? giant.Manner : Actor.Manner(e.Id, e.Damage));
                    if (fist) push = push.Norm;
                    bars.Numbers.Damage(e.Enemy, Gfx.W(e.To, Models.Enemy(e.Enemy.Def).Height * e.Enemy.Def.Scale * 0.55f), e.To.x - world.Pos.x, e.Value, e.Damage, e.Crit, e.Enemy.Def.Rooted ? 1 : e.Enemy.Def.Versus(e.Damage));
                    float side = e.Enemy.Def.Radius * 0.7f;
                    fx.Impact(Gfx.W(e.To - push * side, Mathf.Min(1.3f, Models.Enemy(e.Enemy.Def).Height * 0.55f)), push, HitColor(e.Damage), e.Crit);
                    fx.Strike(e.Id, e.Enemy, a, push, e.Crit);
                    bool takes = Thicket.Takes(e.Enemy.Def);
                    if (takes) { int off = thicket.Strike(e.Enemy, a, push, e.Crit); if (!e.Enemy.Def.Rooted) captives.Struck(e.Enemy, off); }
                    if (e.Crit || !takes) sfx.Play(e.Crit ? "crit" : HitSound(e.Enemy.Def, e.Damage), e.To);
                    if (e.Crit) { hitStop = 0.05f; shake = Mathf.Max(shake, 0.28f); }
                    break;
                case Ev.ShellHit:
                    if (enemies[e.Enemy.Index] == null) break;
                    a = enemies[e.Enemy.Index];
                    bool broken = e.Value <= 0;
                    V2 blown = (e.To - world.Pos).Norm;
                    if (broken) a.Hit(Fx.HabitColor(Habit.Shell), blown);
                    fx.Shell(Gfx.W(e.To - blown * (broken ? 0 : a.Width), a.Tall * 0.55f), a.Width, e.Crit, broken);
                    if (broken) { shake = Mathf.Max(shake, 0.2f); sfx.Play("shatter", e.To, 1.3f, 0.7f); }
                    else sfx.Play("tink", e.To, e.Crit ? 0.8f : 1.1f, e.Crit ? 0.7f : 0.45f);
                    break;
                case Ev.PlayerHit:
                    if (world.IsTitan) { giant.Body.Hit(Ui.Red, new V2(0, 0)); if (e.Enemy != null && !e.Crit) fx.Maul(e.Enemy, giant.Body, e.To); }
                    else if (heroes.TryGetValue(world.Party[Mathf.Min(e.Unit, world.Party.Count - 1)], out a)) { a.Hit(Ui.Red, e.Enemy != null && !e.Crit ? (e.To - e.Enemy.Pos).Norm * 0.7f : new V2(0, 0)); if (e.Enemy != null && !e.Crit) fx.Maul(e.Enemy, a, e.To); }
                    // Тяжёлый удар выбивает из земли пыль
                    if (e.Enemy != null && !e.Crit && !e.Enemy.Def.Shoots && e.Enemy.Def.Radius > 0.7f) fx.Dust(Gfx.W(e.To, 0.1f), DustColor(e.To), e.Enemy.Def.Boss ? 7 : 4, e.Enemy.Def.Boss ? 2.6f : 1.8f, e.Enemy.Def.Boss ? 1.1f : 0.75f);
                    bars.Numbers.Hurt(e.Value, world.Armor(e.Damage) > 0 ? Ui.ArmorIcon(e.Damage) : null);
                    hud.Hurt(e.Value / world.MaxHp);
                    shake = Mathf.Max(shake, e.Value > world.MaxHp * 0.15f ? 0.6f : 0.3f);
                    sfx.Play("hurt");
                    break;
                case Ev.EnemyDied:
                    if (e.Enemy.Def.Rooted) { thicket.Fell(e.Enemy, enemies[e.Enemy.Index]); dirty = true; break; }
                    if (e.Enemy.Def.Body == Body.Cage)
                    {
                        thicket.Smash(e.Enemy, enemies[e.Enemy.Index]);
                        captives.Free(e.Enemy);
                        hitStop = Mathf.Max(hitStop, 0.07f);
                        dirty = true;
                        break;
                    }
                    V2 flung = (e.From - world.Pos).Norm;
                    if (world.IsTitan && !e.Enemy.Def.Boss) flung = giant.Fling(flung);
                    if (enemies[e.Enemy.Index] != null) { enemies[e.Enemy.Index].Die(flung, e.Enemy.Def.Boss); hitStop = Mathf.Max(hitStop, 0.045f); }
                    tread.Press(e.From, Mathf.Max(0.5f, e.Enemy.Def.Radius * 1.3f), 0.8f);
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), e.Enemy.Def.Boss ? 16 : 6, e.Enemy.Def.Boss ? 3.4f : 1.6f, e.Enemy.Def.Boss ? 1.6f : 0.8f);
                    fx.Rise(Gfx.W(e.From, 0.3f), new Color(1f, 0.85f, 0.5f, 1f), e.Enemy.Def.Boss ? 30 : 8, e.Enemy.Def.Radius);
                    if (e.Enemy.Def.Boss && enemies[e.Enemy.Index] != null) fx.Spray(enemies[e.Enemy.Index], 40);
                    if (e.Enemy.Def.Boss) CheerAll();
                    if (e.Enemy.Def.Boss) { fx.StopWarn(); fx.Ring(e.From, Ui.Gold, 6f, 0.6f); shake = 1f; slowmo = 0.9f; music.Hush(4); hud.BeginSpoils(e.Enemy.Def); Vanquish(e.Enemy); }
                    if (e.Enemy.Def.Id == Content.TowerKey && !e.Enemy.Bare && world.TimesBeaten(Content.TowerKey) == 1) hud.Toast("tower", Lang.T("Башня боссов открыта!"), Lang.T("Она стоит у первого лагеря. За каждый этаж награда"), Urge.Later);
                    if (e.Enemy.Def.Boss) { sfx.Play(Voice(e.Enemy.Def), e.From, 0.75f, 0.75f); sfx.Play("rubble", e.From, 0.8f, 0.8f); }
                    else DeathSound(e.Enemy.Def, enemies[e.Enemy.Index], e.From);
                    if (e.Enemy.RevivesLeft == 0 && !e.Enemy.Bare && !toldTomorrow) { toldTomorrow = true; hud.Toast("moon", e.Enemy.Def.Name + Lang.T(": до завтра"), Lang.T("Возрождения на сегодня кончились, запас вернётся в полночь"), Urge.Later); }
                    dirty = true;
                    break;
                case Ev.Reward:
                    if (hud.Collecting) bars.Numbers.Gain(e.Stat, e.Value); // добычу с босса показывает своя сцена
                    else { gains.Drop(e.From, world.Pos, e.Stat, e.Value); hud.Win(); }
                    if (hud.Collecting) hud.SpoilStat(e.Stat, e.Value);
                    // Первая такая прибавка за игру: показываем, что она меняет
                    if ((e.Stat == Stat.Crit || e.Stat == Stat.Edge) && e.Value > 0 && world.Bonus[(int)e.Stat] <= e.Value * 1.01f)
                        bars.Boost.Show(Ui.StatIcon(e.Stat), -1, "", Hud.StatName(e.Stat), Ui.Value(e.Stat, world.Total(e.Stat) - e.Value), Ui.Value(e.Stat, world.Total(e.Stat)), Lang.T("Остаётся с отрядом навсегда"));
                    dirty = true;
                    break;
                case Ev.HeroGained:
                    HeroDef h = Content.Hero(e.Id);
                    int n = (int)e.Value;
                    if (e.Crit) hud.Celebrate(e.Id, 0);
                    dirty = true;
                    if (hud.Unpacking) { hud.FindHero(e.Id, n, e.Crit); break; } // герой из сундука: его покажет сцена открытия
                    bars.Reward(Gfx.W(e.From), e.Id);
                    if (!e.Crit && System.Array.IndexOf(Content.StarCopies, n) < 0)
                    {
                        string had, has;
                        Ui.Pair(world.HeroDamage(h, n - 1), world.HeroDamage(h, n), out had, out has);
                        bars.Boost.Show("hero_" + e.Id, (int)h.Rarity, "×" + n, Lang.T("Урон"), had, has, Content.NextStar(n) > 0 ? Lang.T("до звезды ещё ") + (Content.NextStar(n) - n) : "");
                    }
                    if (!e.Crit && !captives.Comes(e.Id)) Grown(e.From); // из клетки он прибежит сам
                    sfx.Play("grow");
                    if (e.Crit) music.Hush(3);
                    break;
                case Ev.StarUp:
                    hud.Celebrate(e.Id, (int)e.Value);
                    music.Hush(2);
                    dirty = true;
                    break;
                case Ev.HearthLit:
                    fx.Rise(Gfx.W(e.From, 0.4f), new Color(1f, 0.6f, 0.2f, 1f), 40, 1.6f);
                    CheerAll();
                    hud.Map.Atlas.RevealAll();
                    hud.Toast("fire", Lang.T("Очаг разожжён"), world.Map.Hearths[(int)e.Value].Name + Lang.T(": лечит и возвращает отряд"));
                    sfx.Play("fire");
                    dirty = true;
                    break;
                case Ev.GateOpened:
                    hud.SpoilLand((int)e.Value);
                    break;
                case Ev.HeroOpened:
                    dirty = true;
                    hud.SpoilHeroes(e.Id);
                    break;
                case Ev.StatFilled:
                    hud.Toast(Ui.StatIcon(e.Stat), Hud.StatName(e.Stat) + Lang.T(": предел круга"), Lang.T("Эти враги теперь дают здоровье"), Urge.Later);
                    sfx.Play("luck");
                    break;
                case Ev.Lucky:
                    bars.Say(Gfx.W(e.From, 2.2f), Lang.T("Удача ×") + (int)e.Value, Ui.Gold, "vip", 1.35f, 1.3f);
                    fx.Rise(Gfx.W(e.From, 0.3f), new Color(1f, 0.8f, 0.3f, 1f), 16, 0.8f);
                    sfx.Play("luck");
                    break;
                case Ev.Crystals:
                    dirty = true;
                    if (hud.Unpacking) { hud.FindCrystals(e.Value, Lang.T("Вещь уже на последнем\nуровне, вместо неё кристаллы")); break; }
                    if (e.Id != null) hud.Toast("pack_" + e.Id.Replace("_", ""), "+" + Ui.Num(e.Value) + Lang.T(" кристаллов"), Purchases.Test ? Lang.T("Тестовая покупка, деньги не списаны") : Lang.T("Спасибо за покупку!"));
                    else bars.Say(Gfx.W(e.From, 1.2f), "+" + Ui.Num(e.Value), MeshKit.Hex(0x7DEBEE), "crystal", 1.1f, 1.2f);
                    sfx.Play("gem");
                    break;
                case Ev.VipUp:
                    fx.Ring(e.From, Ui.Gold, 6f, 0.8f);
                    fx.Rise(Gfx.W(e.From, 0.3f), new Color(1f, 0.8f, 0.3f, 1f), 34, 1.5f);
                    hud.VipRise(e.Unit, (int)e.Value);
                    CheerAll();
                    sfx.Play("win");
                    music.Hush(4);
                    dirty = true;
                    break;
                case Ev.DailyTaken:
                    hud.FindCrystals(e.Value, Lang.T("Кристаллы. Следующий\nсундук будет завтра"));
                    Save(); // сундук за сегодня взят, записываем сразу
                    dirty = true;
                    break;
                case Ev.NewDay:
                    hud.DayBegins();
                    if (greet || hud.Returning) break; // об этом расскажет сцена у костра
                    hud.Toast("moon", Lang.T("Новый день"), Lang.T("Запас возрождений у всех врагов снова полный"), Urge.Later);
                    if (world.TributeReady) hud.Toast("tower", Lang.T("Башня собрала дань"), Lang.T("Она ждёт у двери, за каждый пройденный этаж"), Urge.Later);
                    break;
                case Ev.LandEntered: hud.ShowLand((int)e.Value); break;
                case Ev.PlaceEntered: hud.ShowPlace(e.Unit); break;
                case Ev.QuestTaken:
                    if (world.CurrentQuest != null && world.CurrentQuest.Title == e.Id) hud.Accept(world.CurrentQuest);
                    dirty = true;
                    Save(); // разговор состоялся, повторять его после перезапуска не нужно
                    break;
                case Ev.Thanked:
                    fx.Rise(Gfx.W(e.From, 0.6f), new Color(0.5f, 1f, 1f, 1f), 30, 1f);
                    fx.Ring(e.From, new Color(0.5f, 1f, 1f, 1f), 3f, 0.6f);
                    hud.Toast("crystal", "+" + Ui.Num(e.Value) + Lang.T(" кристаллов"), Story.Folk[e.Unit].Name + Lang.T(" благодарит отряд за победу"));
                    sfx.Play("gem");
                    dirty = true;
                    Save(); // подарок даётся раз за круг, записываем сразу
                    break;
                case Ev.QuestDone:
                    hud.QuestPulse();
                    if (hud.Collecting) hud.SpoilQuest(e.Id, e.Value);
                    else hud.Toast("check", e.Id, Lang.T("Задание выполнено, +") + (int)e.Value + Lang.T(" кристаллов"));
                    if (!hud.Collecting) sfx.Play("quest");
                    CheerAll();
                    dirty = true;
                    break;
                case Ev.StepDone:
                    hud.QuestPulse();
                    hud.Toast("check", e.Id, Lang.T("Шаг выполнен, +") + (int)e.Value + Lang.T(" кристаллов"));
                    if (!hud.Collecting) sfx.Play("quest");
                    dirty = true;
                    break;
                case Ev.OrderDone:
                {
                    Order order = world.OrderAt(e.Unit, (int)e.To.x);
                    hud.Toast("who_" + order.Prey.Id, order.Beast ? order.Name + ": " + Lang.T("пойман") : Lang.T("Заказ выполнен"), Lang.T("Посёлок платит: ") + Ui.Amount(order.Stat, order.Amount) + Lang.T(" и кристаллы +") + (int)e.Value);
                    if (order.Beast) { fx.Rise(Gfx.W(e.From, 0.3f), Ui.Gold, 26, 0.9f); fx.Ring(e.From, Ui.Gold, 3f, 0.6f); }
                    sfx.Play("stamp");
                    dirty = true;
                    break;
                }
                case Ev.BoardDone:
                    hud.Cue(Lang.T("Все заказы выполнены!"), Content.Hamlets[e.Unit].Name + Lang.T(" дарит двойных побед: +") + (int)e.Value, Ui.Gold, 0.8f);
                    CheerAll();
                    dirty = true;
                    break;
                case Ev.RaidCame:
                    raiders.Alarm();
                    Tell(Lang.T("Набег!"), Content.Hamlets[e.Unit].Name + Lang.T(": ватага идёт на посёлок, отбей её"));
                    shake = Mathf.Max(shake, 0.3f);
                    music.Hush(2);
                    break;
                case Ev.RaidBlow: raiders.Blow(e, enemies[e.Enemy.Index]); break;
                case Ev.RaidBeaten:
                    fx.Ring(e.From, Ui.Gold, 6f, 0.8f);
                    fx.Rise(Gfx.W(e.From, 0.4f), new Color(0.55f, 0.95f, 1f, 1f), 34, 1.2f);
                    bars.Say(Gfx.W(e.From, 2.3f), "+" + Ui.Num(e.Value), MeshKit.Hex(0x7DEBEE), "crystal", 1.7f, 1.7f);
                    hud.Toast("raid", Lang.T("Посёлок спасён!"), Lang.T("Жители дарят: +") + Ui.Num(e.Value) + Lang.T(" кристаллов и двойных побед: +") + Content.RaidRest);
                    CheerAll();
                    shake = Mathf.Max(shake, 0.4f);
                    music.Hush(2);
                    sfx.Play("rout");
                    Save(); // награда одна на день, записываем сразу
                    break;
                case Ev.RaidLost:
                    hud.Toast("raid", Lang.T("Посёлок разграблен"), Lang.T("Ватага уходит с добычей. Завтра она вернётся"));
                    sfx.Play("horn", 0.7f, 0.5f);
                    dirty = true;
                    break;
                case Ev.TeamReady:
                    hud.QuestPulse();
                    Den camp = world.CampOf(e.Enemy);
                    hud.Cue(Lang.T("Отряд готов!"), Lang.T("Противник: ") + (camp != null ? camp.Def.Name : world.NameOf(e.Enemy)), Ui.Gold, 0.6f);
                    CheerAll();
                    dirty = true;
                    break;
                case Ev.TeamShaken:
                    hud.QuestPulse();
                    hud.Cue(Lang.T("Нужно больше сил"), Lang.T("Противник залечил раны. Подготовься и возвращайся"), Ui.Cream, 0.6f);
                    dirty = true;
                    break;
                case Ev.PlayerDied:
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), 8, 1.8f, 0.9f);
                    if (giant.Shown) { giant.Leave(e.From); if (heroes.TryGetValue(world.Party[0], out a)) { a.Go.SetActive(true); a.Reborn(true); } } // исполин рассыпается, падает уже человек
                    foreach (var kv in heroes) kv.Value.Die();
                    fx.StopWarn();
                    slowmo = 0.5f;
                    if (world.Slayer != null && world.Slayer.Def.Boss && world.Slayer.Alive) Bellow(world.Slayer, 0.9f); // босс рычит над павшими
                    hud.ShowDead();
                    sfx.Play("dead");
                    break;
                case Ev.PlayerRevived:
                    fx.Ring(e.From, new Color(1f, 0.7f, 0.3f, 1f), 3.5f, 0.7f);
                    fx.Rise(Gfx.W(e.From, 0.2f), new Color(1f, 0.7f, 0.3f, 1f), 26, 1.4f);
                    foreach (var kv in heroes) { kv.Value.Face(new V2(0, 1)); kv.Value.Reborn(true); }
                    sfx.Play("fire");
                    break;
                case Ev.Traveled:
                    // Отряд уходит искрами в огонь одного очага и выходит из другого
                    hud.Flood(1, new Color(1f, 0.6f, 0.2f, 1f));
                    fx.Ring(e.To, new Color(1f, 0.7f, 0.3f, 1f), 4.5f, 0.8f);
                    fx.Rise(Gfx.W(e.To, 0.2f), new Color(1f, 0.65f, 0.25f, 1f), 36, 1.6f);
                    foreach (var kv in heroes) { kv.Value.Face(new V2(0, 1)); kv.Value.Reborn(true); }
                    sfx.Play("travel");
                    dirty = true;
                    break;
                case Ev.SlamWarn:
                    fx.Warn(e.From);
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Slam(World.SlamTime);
                    sfx.Play("warn");
                    sfx.Play(Voice(e.Enemy.Def), e.Enemy.Pos, 1, 0.6f);
                    break;
                case Ev.Dodged:
                    guide.Learned();
                    if (!hud.WindowOpen) bars.Say(Gfx.W(e.From, 3.1f), Lang.T("Мимо!"), MeshKit.Hex(0xB8F27A), null, 1.35f, 0.9f);
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), 6, 2.5f, 0.8f);
                    sfx.Play("swing");
                    break;
                case Ev.Slam:
                    fx.Ring(e.From, new Color(1f, 0.45f, 0.25f, 1f), World.SlamRadius * 1.25f, 0.4f);
                    fx.Slammed(e.Enemy, e.From, World.SlamRadius);
                    Toss(e.From, World.SlamRadius);
                    tread.Press(e.From, World.SlamRadius * 0.9f, 1);
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), 18, 5f, 1.5f);
                    shake = Mathf.Max(shake, 0.9f);
                    sfx.Play("slam");
                    break;
                case Ev.Venom:
                    fx.Burst(Gfx.W(e.From, 0.3f), MeshKit.Hex(0x7FE04A), 12, 4f, 0.16f);
                    sfx.Play("venom", e.From);
                    if (!toldVenom) { toldVenom = true; hud.Toast("skull", Lang.T("Берегись яда"), Lang.T("Лужа жжёт, пока отряд в ней стоит. Отойди в сторону"), Urge.Now); }
                    break;
                case Ev.BreathWarn:
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Breath(Content.BreathWarn);
                    Tell(Lang.T("Огненное дыхание!"), Lang.T("Выйди из красного сектора"));
                    sfx.Play("warn");
                    sfx.Play("inhale", e.From);
                    break;
                case Ev.Breath:
                    shake = Mathf.Max(shake, 0.5f);
                    sfx.Play("breath", e.From);
                    break;
                case Ev.RainStart:
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), 20, 5f, 1.6f);
                    fx.Ring(e.From, new Color(1f, 0.6f, 0.3f, 1f), 5f, 0.5f);
                    sfx.Play("dragon", e.From, 1.1f);
                    Tell(Lang.T("Огненный дождь!"), Lang.T("Не стой на месте: огонь падает в круги"));
                    break;
                case Ev.HazardWarn:
                    if (e.Enemy == null) sfx.Play("vent", e.From);
                    else if (e.Id != null) Threat(e);
                    break;
                case Ev.HazardHit:
                    if (e.Id == "Pot" || e.Id == "Quake" || e.Id == "Hands" || e.Id == "Leap" || e.Id == "Flare") { Landed(e); break; }
                    if (e.Id != null) { Struck(e); break; }
                    fx.Erupt(e.From, e.Value, e.Enemy == null);
                    if (V2.Dist(e.From, world.Pos) < 9) shake = Mathf.Max(shake, e.Enemy == null ? 0.3f : 0.45f);
                    sfx.Play("boom", e.From, e.Enemy == null ? 1.15f : 0.95f);
                    break;
                case Ev.Burned:
                    bars.Numbers.Burn(e.Enemy, Gfx.W(e.To, Models.Enemy(e.Enemy.Def).Height * e.Enemy.Def.Scale * 0.8f), e.Value);
                    break;
                case Ev.Blast:
                    fx.Blast(e.From, e.Value);
                    sfx.Play("boom", e.From, 1.5f, 0.45f);
                    break;
                case Ev.GearGained:
                    GearDef thing = Content.GearItem(e.Id);
                    dirty = true;
                    if (hud.Unpacking) { hud.FindGear(e.Id, (int)e.Value, e.Crit); hud.GearNews(e.Id, e.Crit); break; } // вещь из сундука мастера: её покажет сцена открытия
                    fx.Ring(e.From, Ui.Gold, 2.6f, 0.5f);
                    fx.Rise(Gfx.W(e.From, 0.3f), new Color(1f, 0.85f, 0.45f, 1f), 26, 0.8f);
                    if (hud.GearNews(e.Id, e.Crit)) { }
                    else if (!e.Crit && !hud.Collecting) bars.Boost.Show("gear_" + e.Id, (int)thing.Rarity, Lang.T("ур. ") + (int)e.Value, thing.Slot == GearSlot.Shield ? Lang.T("Защита отряда") : Hud.GearWord(thing), Hud.Percent(thing.Power((int)e.Value - 1)), Hud.Percent(thing.Power((int)e.Value)), thing.Name);
                    else hud.Toast("gear_" + e.Id, e.Crit ? Lang.T("Новая вещь: ") + thing.Name : thing.Name + Lang.T(", уровень ") + (int)e.Value, Hud.GearMain(thing, (int)e.Value) + (!e.Crit || thing.Trait == GearTrait.None ? "" : world.Worn[(int)thing.Slot] == thing ? ". " + Hud.GearHelp(thing, 1) : Lang.T(". Лежит в снаряжении, чтобы не разбить набор")));
                    if (!hud.Collecting) sfx.Play(e.Crit ? "hero" : "grow");
                    if (e.Crit) music.Hush(2);
                    break;
                case Ev.SoulGained:
                    dirty = true;
                    if (hud.Collecting) { hud.SpoilSouls((int)e.Value); }
                    else if (!hud.WindowOpen) bars.Say(Gfx.W(e.From, 1.5f), "+" + (int)e.Value, MeshKit.Hex(0x9CF6FF), "soul", 1.5f, 1.3f);
                    if (hud.WindowOpen) sfx.Play("soul"); else grove.Fly(e.From, (int)e.Value);
                    break;
                case Ev.SoulBurst:
                    fx.Ring(e.From, Grove.Light, Content.BurstRadius, 0.35f);
                    fx.Burst(Gfx.W(e.From, 0.7f), MeshKit.Hex(0x6FE9FF), 16, 5f, 0.14f);
                    fx.Rise(Gfx.W(e.From, 0.2f), Grove.Violet, 24, 1.4f);
                    shake = Mathf.Max(shake, 0.18f);
                    sfx.Play("soul_burst", e.From);
                    break;
                case Ev.VeilReady:
                    fx.Rise(Gfx.W(e.From, 0.2f), Grove.Light, 14, 0.7f);
                    sfx.Play("soul", 0.7f, 0.5f);
                    break;
                case Ev.VeilBlocked:
                    bars.Say(Gfx.W(e.From, 1.9f), Lang.T("Щит душ"), MeshKit.Hex(0x9CF6FF), "veil", 1.05f, 0.9f);
                    fx.Ring(e.From, Grove.Light, 2.1f, 0.35f);
                    fx.Burst(Gfx.W(e.From, 1f), MeshKit.Hex(0x6FE9FF), 8, 3f, 0.1f);
                    sfx.Play("block", 1.3f);
                    break;
                case Ev.BoonGrown:
                    dirty = true;
                    grove.Feed(false);
                    if (hud.TreeOpen) sfx.Play("soul"); // сок ещё в пути, сам дар прозвучит, когда дойдёт
                    else sfx.Play("boon", 0.94f + 0.03f * e.Value);
                    Save(); // души потрачены, записываем сразу
                    break;
                case Ev.TreeWoke:
                    grove.Wake();
                    hud.Toast("tree", Lang.T("Древо душ проснулось!"), Lang.T("Оно растёт в первом лагере. Ищи одержимых врагов: в них прячутся души"), Urge.Later);
                    break;
                case Ev.TreeGrown:
                    dirty = true;
                    grove.Feed(true);
                    hud.TreeGrew(e.Unit, (int)e.Value);
                    break;
                case Ev.DenRoused:
                    camps.Rouse(e.Unit);
                    fx.Ring(e.From, Ui.Red, 3f, 0.45f);
                    Tell(Lang.T("Тревога!"), Lang.T("Лагерь поднимается весь сразу"));
                    shake = Mathf.Max(shake, 0.25f);
                    sfx.Play("horn", world.Map.Dens[e.Unit].Banner);
                    break;
                case Ev.DenFell:
                    camps.Fall(e.Unit);
                    fx.Ring(e.From, Ui.Gold, 5f, 0.7f);
                    fx.Rise(Gfx.W(e.From, 0.4f), new Color(0.55f, 0.95f, 1f, 1f), 34, 0.9f);
                    bars.Say(Gfx.W(e.From, 1.9f), "+" + Ui.Num(e.Value), MeshKit.Hex(0x7DEBEE), "crystal", 1.7f, 1.7f);
                    hud.Toast("den", Lang.T("Лагерь разгромлен!"), world.Map.Dens[e.Unit].Def.Name + ": +" + Ui.Num(e.Value) + Lang.T(" кристаллов. Завтра соберутся снова"));
                    CheerAll();
                    shake = Mathf.Max(shake, 0.4f);
                    music.Hush(2);
                    sfx.Play("rout");
                    sfx.Play("snap", e.From, 0.8f, 0.8f);
                    Save(); // награда одна на день, записываем сразу
                    break;
                case Ev.CacheOpened:
                    fx.Ring(e.From, new Color(1f, 0.8f, 0.35f, 1f), 4f, 0.7f);
                    fx.Rise(Gfx.W(e.From, 0.5f), new Color(1f, 0.82f, 0.4f, 1f), 34, 0.7f);
                    CheerAll();
                    shake = Mathf.Max(shake, 0.25f);
                    sfx.Play("hoard", e.From);
                    Save(); // сундук открывается один раз за круг, записываем сразу
                    break;
                case Ev.Frozen:
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Iced = e.Crit;
                    if (e.Crit) { fx.Iced(e.From, e.Enemy.Def.Radius * e.Enemy.Def.Scale); sfx.Play("ice", e.From, 1.5f, 0.45f); }
                    else fx.Stunned(Above(e.Enemy), e.Value);
                    break;
                case Ev.GearRoared:
                    fx.Roar(e.From, DustColor(e.From));
                    bars.Say(Gfx.W(e.From, 2.1f), Lang.T("Рёв!"), new Color(1f, 0.55f, 0.25f, 1f), "gear_wyrmhelm", 1.25f, 1.1f);
                    shake = Mathf.Max(shake, 0.5f);
                    sfx.Play("dragon", e.From, 1.3f);
                    break;
                case Ev.SetFlared:
                    fx.BlowUp(e.From, e.Value);
                    shake = Mathf.Max(shake, 0.25f);
                    sfx.Play("vent", e.From, 1.25f, 0.8f);
                    break;
                case Ev.GearBlocked:
                    bars.Say(Gfx.W(e.From, 1.9f), Lang.T("Отбит"), MeshKit.Hex(0xCBD6E4), "gear_slab", 1.05f, 0.9f);
                    fx.Ring(e.From, new Color(0.8f, 0.88f, 1f, 1f), 1.9f, 0.3f);
                    fx.Burst(Gfx.W(e.From, 1f), MeshKit.Hex(0x9AA5B3), 6, 2.6f, 0.1f);
                    sfx.Play("block");
                    break;
                case Ev.GearMirrored:
                    bars.Say(Gfx.W(e.From, 1.9f), Lang.T("Отражён"), MeshKit.Hex(0xB6F4F4), "gear_mirror", 1.05f, 0.9f);
                    fx.Ring(e.From, new Color(0.6f, 1f, 1f, 1f), 2.1f, 0.35f);
                    sfx.Play("mirror");
                    break;
                case Ev.Avenged:
                    fx.Vengeance(e.From);
                    sfx.Play("soul", e.From, 0.8f, 0.6f);
                    break;
                case Ev.Hexed:
                    bars.Say(Above(e.Enemy), Lang.T("Проклят"), MeshKit.Hex(0x8CFFB4), "gear_hornskull", 1.15f, 1f);
                    fx.Ring(e.From, Fx.SoulGreen, 2.2f, 0.4f);
                    sfx.Play("wail", e.From, 1.5f, 0.45f);
                    break;
                case Ev.Grasped when e.Enemy != null:
                    fx.Grab(e.From, Mathf.Max(0.8f, e.Value * 1.5f));
                    break;
                case Ev.Grasped:
                    bars.Say(Gfx.W(e.From, 2.1f), Lang.T("Схвачены"), MeshKit.Hex(0x8CFFB4), "gear_tomb", 1.2f, 1f);
                    fx.Ring(e.From, Fx.SoulGreen, e.Value, 0.45f);
                    shake = Mathf.Max(shake, 0.35f);
                    sfx.Play("grave", e.From, 1.1f);
                    break;
                case Ev.ServantRose:
                    fx.Unearth(e.From);
                    if (world.Servants.Count == 1) bars.Say(Gfx.W(e.From, 2f), Lang.T("За отряд!"), MeshKit.Hex(0x8CFFD8), "skull", 1.05f, 1f);
                    sfx.Play("bones", e.From, 1.15f, 0.8f);
                    break;
                case Ev.ServantHit:
                    Risen striker = RisenOf(e.Unit);
                    if (striker != null) striker.Body.Attack(World.PetWindup, false);
                    sfx.Play("swing", e.From, 0.9f, 0.4f);
                    break;
                case Ev.ServantFell:
                    fx.Vengeance(e.From);
                    sfx.Play("bones", e.From, 0.9f, 0.6f);
                    break;
                case Ev.Healed:
                    if (e.Id == "gear")
                    {
                        // Ятаган лечит с каждой победы, поэтому тише и без звука
                        bars.Numbers.Cure(e.Value);
                        fx.Rise(Gfx.W(e.From, 0.2f), new Color(0.45f, 1f, 0.55f, 1f), 5, 0.6f);
                        break;
                    }
                    bars.Numbers.Cure(e.Value);
                    sfx.Play("heal");
                    fx.Rise(Gfx.W(e.From, 0.2f), new Color(0.45f, 1f, 0.55f, 1f), 18, 1.2f);
                    break;
                case Ev.PetGained:
                    fx.Ring(e.From, Ui.Gold, 3f, 0.6f);
                    fx.Rise(Gfx.W(e.From, 0.3f), new Color(1f, 0.85f, 0.5f, 1f), 24, 0.9f);
                    hud.PetJoined(e.Id);
                    dirty = true;
                    break;
                case Ev.PetAttack:
                    if (pet != null) pet.Attack(World.PetWindup, false);
                    if (e.Id == "drake") sfx.Play("fireball", 1.25f, 0.6f);
                    else if (e.Id == "fire" || e.Id == "fawn") sfx.Play("cast", 1.3f, 0.7f);
                    break;
                case Ev.PetLevelUp:
                    if (hud.PetsOpen) { hud.PetRaised(e.Id, (int)e.Value); sfx.Play("grow"); dirty = true; break; }
                    if (world.Buddy == null || world.Buddy.Def.Id != e.Id) { dirty = true; break; }
                    Grown(e.From);
                    PetDef raised = Content.Pet(e.Id);
                    int lv = (int)e.Value;
                    string was = Hud.PetValue(raised, lv - 1), now = Hud.PetValue(raised, lv);
                    bool skill = was != now; // умение выросло не на каждом уровне, удар растёт всегда
                    if (!skill) Ui.Pair(world.PetDamage(raised, lv - 1), world.PetDamage(raised, lv), out was, out now);
                    bars.Boost.Show("pet_" + e.Id, -1, Lang.T("ур. ") + lv, skill ? Hud.PetWord(raised) : Lang.T("Удар питомца"), was, now, raised.Name);
                    sfx.Play("grow");
                    dirty = true;
                    break;
                case Ev.PetBlocked:
                    bars.Say(Gfx.W(e.From, 1.7f), Lang.T("Заслонил"), MeshKit.Hex(0xB9D2E8), "armor", 0.95f, 0.8f);
                    fx.Ring(e.From, new Color(0.75f, 0.85f, 1f, 1f), 1.7f, 0.3f);
                    fx.Burst(Gfx.W(e.To, 0.7f), MeshKit.Hex(0x9A9087), 5, 2.4f, 0.1f);
                    if (pet != null) pet.Hit(Color.white, new V2(0, 0));
                    sfx.Play("block");
                    break;
                case Ev.PetSaved:
                    fx.Ring(e.From, new Color(1f, 0.6f, 0.15f, 1f), 7f, 0.9f);
                    fx.Ring(e.From, new Color(1f, 0.85f, 0.35f, 1f), 4f, 0.6f);
                    fx.Rise(Gfx.W(e.From, 0.2f), new Color(1f, 0.55f, 0.15f, 1f), 60, 1.8f);
                    hud.Toast("pet_fire", Lang.T("Жар-птица спасла отряд"), Lang.T("Ей нужен отдых: 3 минуты"));
                    shake = 0.8f;
                    sfx.Play("fire");
                    break;
                case Ev.GemFound:
                    int gem = e.Unit;
                    Color gemColor = Altar.Colors[gem];
                    altar.Found(gem);
                    foreach (var g in world.Enemies) if (g.Def.Gem == gem + 1 && enemies[g.Index] != null) enemies[g.Index].Gild(Color.white, Color.clear);
                    fx.Ring(e.From, gemColor, 4f, 0.6f);
                    fx.Rise(Gfx.W(e.From, 0.3f), gemColor, 30, 0.9f);
                    hud.Toast("gem_" + gem, Content.GemNames[gem] + Lang.T(" самоцвет"), world.GemsReady ? Lang.T("Все семь собраны! Неси их к алтарю Титана") : Lang.T("Самоцветы Титана: ") + (int)e.Value + Lang.T(" из ") + Content.GemCount);
                    sfx.Play("gem_place", 0.8f);
                    dirty = true;
                    Save(); // самоцвет даётся раз за круг, записываем сразу
                    break;
                case Ev.GemPlaced:
                    altar.Put(e.Unit);
                    sfx.Play("gem_place", 0.86f + 0.07f * e.Value);
                    dirty = true;
                    break;
                case Ev.TitanWoke:
                    altar.Wake();
                    shake = 1f;
                    fx.Ring(e.From, new Color(1f, 0.8f, 0.4f, 1f), 9f, 0.9f);
                    fx.Ring(e.From, new Color(1f, 0.5f, 0.15f, 1f), 5f, 0.6f);
                    fx.Rise(Gfx.W(e.From, 0.2f), new Color(1f, 0.6f, 0.2f, 1f), 60, 2.2f);
                    fx.Burst(Gfx.W(e.From + new V2(0, 3.4f), 1.6f), MeshKit.Hex(0x8A8590), 22, 4.4f, 0.24f);
                    CheerAll();
                    hud.TitanWoke(e.Unit, (int)e.Value);
                    sfx.Play("altar_wake");
                    music.Hush(3);
                    dirty = true;
                    Save();
                    break;
                case Ev.TitanCharged:
                    fx.Ring(e.From, new Color(1f, 0.62f, 0.2f, 1f), 2.6f, 0.5f);
                    bars.Say(Gfx.W(e.From, 2.3f), Lang.T("Титан готов"), Ui.Gold, "titan", 1.2f, 1.5f);
                    sfx.Play("luck", 0.8f);
                    break;
                case Ev.TitanOn:
                    BecomeGiant(e.From); // сцена превращения, см. Rising.cs
                    break;
                case Ev.TitanHit:
                    if (!giant.Body.Prepared) { giant.Body.Attack(0.06f, e.Crit); giant.Body.Target = world.Nearest(e.From, 5f); }
                    giant.Body.Prepared = false;
                    giant.Strike(world.Pos, world.Party[0].Dir, e.Value, e.Crit);
                    if (e.Crit || giant.Manner == Knock.Smash) tread.Press(world.Pos + world.Party[0].Dir * 1.85f, e.Crit ? 2.6f : 1.2f, 1);
                    fx.Dust(Gfx.W(e.From, 0.1f), DustColor(e.From), e.Crit ? 12 : 6, e.Crit ? 3.4f : 2.2f, e.Crit ? 1.3f : 0.9f);
                    shake = Mathf.Max(shake, e.Crit ? 0.75f : 0.42f);
                    if (e.Crit) hitStop = 0.06f;
                    sfx.Play("titan_blow", e.From, e.Crit ? 0.82f : 1f, e.Crit ? 1f : 0.75f);
                    break;
                case Ev.TitanOff:
                    giant.Leave(e.From);
                    // Из опавшей шкуры спрыгивает герой
                    if (heroes.TryGetValue(world.Party[0], out a))
                    {
                        a.Go.SetActive(true);
                        a.Reborn(true);
                        a.Drop(0.42f, 1.5f);
                        a.Glint(FistGlow);
                    }
                    shake = Mathf.Max(shake, 0.5f);
                    sfx.Play("titan_end");
                    dirty = true;
                    break;
                case Ev.BossMet:
                    // Выход показывают один раз, пока босс не побеждён. В следующий раз он только рычит
                    if (!e.Enemy.Bare && world.BeatenNow(e.Enemy.Def.Id) == 0 && met.Add(e.Enemy.Def.Id)) hud.Meet(e.Enemy);
                    else Bellow(e.Enemy, 0.5f);
                    break;
                case Ev.BossFury:
                    Bellow(e.Enemy, 0.6f);
                    sfx.Play("fury");
                    fx.StopWarn();
                    hud.Cue(Lang.T("Ярость!"), Lang.T("Теперь ") + world.NameOf(e.Enemy) + Lang.T(" бьёт чаще"));
                    break;
                case Ev.BossMove: Prelude(e.Enemy); break;
                case Ev.Wheel:
                    sfx.Play("swing", e.From, 0.8f, 0.5f);
                    fx.Dust(Gfx.W(e.From, 0.1f), DustColor(e.From), 7, 2.2f, 1f);
                    break;
                case Ev.Rush:
                    sfx.Play("rush", e.From);
                    fx.Dust(Gfx.W(e.From, 0.2f), DustColor(e.From), 10, 3f, 1.5f);
                    break;
                case Ev.BeamsLit:
                    fx.Kindle(e.From);
                    shake = Mathf.Max(shake, 0.5f);
                    sfx.Play("flash", e.From);
                    break;
                case Ev.BossStunned:
                    shake = 1f;
                    hitStop = 0.08f;
                    fx.Burst(Gfx.W(e.From, 1f), MeshKit.Hex(0x8A6A48), 18, 5f, 0.24f);
                    fx.Dust(Gfx.W(e.From, 0.4f), DustColor(e.From), 12, 3.6f, 1.5f);
                    fx.Impact(Gfx.W(e.From, 1.2f), e.Enemy.Dir * -1f, new Color(1f, 0.85f, 0.5f, 1f), true);
                    hud.Cue(Lang.T("Оглушён!"), Lang.T("Бей сейчас: урон ×") + Ui.Num(Content.StunHurt));
                    sfx.Play("stun", e.From);
                    break;
                case Ev.Faded:
                    fx.Vanish(e.From, Models.Enemy(e.Enemy.Def).Height * e.Enemy.Def.Scale, false);
                    sfx.Play("fade", e.From);
                    break;
                case Ev.Raised:
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Unearth();
                    fx.Unearth(e.From);
                    if (time == risen) break;
                    risen = time;
                    sfx.Play("bones", e.From, 0.8f);
                    sfx.Play("emerge", e.From, 1.2f, 0.6f);
                    break;
                case Ev.Startled:
                    a = enemies[e.Enemy.Index];
                    if (a == null || !a.Go.activeSelf) break;
                    if (e.Enemy.Def.Body == Body.Bird) { a.Hop(0.42f, 0.55f); sfx.Play("flutter", e.From, 1.1f + Random.value * 0.2f, 0.5f); } // тетерев перелетает
                    else if (e.Unit != (int)Fright.Chased) a.Hop(0.24f, Mathf.Clamp(0.3f / Mathf.Max(0.6f, a.Tall), 0.1f, 0.34f));
                    fx.Dust(Gfx.W(e.From, 0.12f), DustColor(e.From), 4, 1.1f, 0.42f * Mathf.Clamp(a.Tall, 0.7f, 1.6f));
                    if (bleatIn <= 0) { bleatIn = 1.1f; Bleat(e.Enemy, a); }
                    break;
                case Ev.Leapt:
                    fx.Leap(e.From, e.To, world.Pos);
                    sfx.Play("soul", e.From, 1.1f + 0.12f * (3 - e.Unit), 0.5f);
                    break;
                case Ev.Reaped:
                    fx.Reap(e.From, Models.Enemy(e.Enemy.Def).Height * e.Enemy.Def.Scale);
                    bars.Say(Above(e.Enemy), Lang.T("Жатва"), MeshKit.Hex(0xD6B4FF), "hero_mara", 1.1f, 0.8f);
                    sfx.Play("reap", e.From, 1.3f, 0.7f);
                    break;
                case Ev.Emerged when e.Enemy.Def.Body == Body.Necro:
                    if (enemies[e.Enemy.Index] != null) { enemies[e.Enemy.Index].Face(e.Enemy.Dir); enemies[e.Enemy.Index].Act("Raise", Content.GraveWarn); }
                    fx.Vanish(e.From, Models.Enemy(e.Enemy.Def).Height * e.Enemy.Def.Scale, true);
                    sfx.Play("wail", e.From, 1.15f, 0.8f);
                    break;
                case Ev.Emerged:
                    if (enemies[e.Enemy.Index] != null) enemies[e.Enemy.Index].Act("Emerge", 0.12f);
                    sfx.Play("screech", e.From, 0.8f);
                    break;
                case Ev.TowerEntered:
                    // Отряд поднимается: экран заливает свет, под ним собирается площадка
                    spire.Enter(Map.ZoneOf(e.From));
                    hud.Flood(1, spire.Dawn);
                    fx.StopWarn();
                    foreach (var kv in heroes) { kv.Value.Face(new V2(0, 1)); kv.Value.Reborn(true); }
                    hud.ShowFloor(world.Climbing);
                    sfx.Play("portal");
                    dirty = true;
                    Save(); // попытка потрачена, записываем сразу
                    break;
                case Ev.FloorCleared:
                    hud.SpoilTower((int)e.Value, e.Unit);
                    Save(); // награда за этаж одна, записываем сразу
                    break;
                case Ev.TowerLeft:
                    hud.Flood(1, spire.Dawn);
                    fx.StopWarn();
                    foreach (var kv in heroes) { kv.Value.Face(new V2(0, -1)); kv.Value.Reborn(true); }
                    sfx.Play("travel");
                    dirty = true;
                    break;
                case Ev.Tribute:
                    hud.Toast("daily", Lang.T("Дань башни получена"), "+" + (int)e.Value + Lang.T(" кристаллов, души: ") + e.Unit);
                    sfx.Play("gem");
                    dirty = true;
                    Save(); // дань одна в день, записываем сразу
                    break;
                case Ev.FoeHealed:
                    bars.Say(Above(e.Enemy), "+" + Ui.Num(e.Value), MeshKit.Hex(0xFF6FA0), "heart", 0.9f, 0.8f);
                    fx.Rise(Gfx.W(e.From, 0.4f), new Color(1f, 0.35f, 0.55f, 1f), 10, e.Enemy.Def.Radius);
                    break;
                case Ev.Blessed:
                    ShrineDef shrine = Content.Shrines[e.Unit];
                    sights.Bless(e.Unit);
                    CheerAll();
                    hud.Toast(shrine.Icon, shrine.Name, shrine.Text + ", " + (int)(Content.BlessTime / 60) + Lang.T(" минуты"));
                    sfx.Play("bless");
                    dirty = true;
                    Save(); // святыня помогает раз в день, записываем сразу
                    break;
                case Ev.BlessFaded:
                    bars.Say(Gfx.W(world.Pos, 2.1f), Lang.T("Сила ушла"), Ui.Cream, Content.Shrines[e.Unit].Icon, 1.6f, 0.8f);
                    dirty = true;
                    break;
                case Ev.OfferTaken:
                    hud.OfferNews((OfferKind)e.Unit, e.Value);
                    sfx.Play((OfferKind)e.Unit == OfferKind.Wrath ? "fury" : "buy");
                    if ((OfferKind)e.Unit == OfferKind.Wrath) fx.WrathOn(e.From);
                    dirty = true;
                    break;
                case Ev.Victory:
                    CheerAll();
                    hud.SpoilPortal(world.Circle + 2);
                    music.Hush(4);
                    break;
            }
        }
    }
}
