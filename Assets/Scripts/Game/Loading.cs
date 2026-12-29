using Ember.Core;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Экран загрузки. Картина той земли, где отряд остановился: даль, перед ней босс, впереди герои. Слои медленно расходятся,
    /// босс дышит и подаётся вперёд,
    /// вверх летят искры, внизу идёт полоса и висит один совет. Название стоит там же, где на заставке,
    /// поэтому переход к ней почти незаметен. Пока экран виден, мир строится частями, см. GameRoot.Open.
    /// </summary>
    public class Curtain
    {
        const float FadeLasts = 0.45f, BarWide = 540, BarHigh = 22;
        const int Sparks = 16;
        /// <summary>Ширина картины в долях высоты: три к четырём, телефон видит середину, планшет всю.</summary>
        const float Shape = 0.75f;

        /// <summary>Где у босса ноги, в долях высоты картины снизу.</summary>
        const float Feet = 0.2f;
        /// <summary>На коротком экране и на планшете название занимает больше высоты, поэтому босс там меньше: голова остаётся под ним.</summary>
        const float Short = 0.85f;

        /// <summary>По одному совету за запуск, по порядку: первые нужны новичку, последние тем, кто играет давно.</summary>
        static readonly string[] tips =
        {
            "Каждая победа навсегда усиливает отряд",
            "Костёр лечит, только когда бой закончился",
            "Знак над врагом подсказывает, каким ударом его бить",
            "Новых героев и новые земли открывают победы над боссами",
            "Нажми на задание вверху: камера покажет, куда идти",
            "Земля светится перед ударом босса. Успей отойти",
            "Сундуки с вещами спрятаны в стороне от тропы",
            "Копии героя делают его сильнее. Ищи клетки и меченых зверей",
            "На доске у посёлка каждый день новые заказы",
            "Враги возвращаются от одного до шести раз в день, завтра счёт начнётся заново",
            "Древо душ в лагере меняет души на постоянные дары",
            "Семь самоцветов пробуждают мощь Титана",
            "В Башне боссов каждый следующий этаж труднее",
        };

        readonly GameObject root;
        readonly CanvasGroup look;
        readonly RectTransform back, mid, front, fill, ember;
        readonly RawImage[] pictures = new RawImage[3];
        readonly Image[] sparks = new Image[Sparks];
        readonly float high, wide;
        float left = FadeLasts, age, shown;

        /// <summary>Какой совет показать в следующий раз.</summary>
        public int NextTip { get; private set; }

        public Curtain(Transform parent, int land, int tip)
        {
            root = new GameObject("Curtain", typeof(RectTransform));
            root.transform.SetParent(parent, false);
            var canvas = root.AddComponent<Canvas>();
            canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            canvas.sortingOrder = 100;
            var scaler = root.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(720, 1280);
            bool broad = Screen.width * 1280f > Screen.height * 720f;
            scaler.matchWidthOrHeight = broad ? 1f : 0f;
            wide = broad ? 1280f * Screen.width / Mathf.Max(1, Screen.height) : 720;
            high = broad ? 1280 : 720f * Screen.height / Mathf.Max(1, Screen.width);

            RectTransform all = Ui.Fill("all", root.transform);
            look = all.gameObject.AddComponent<CanvasGroup>();
            var dark = all.gameObject.AddComponent<Image>();
            dark.color = Ui.Ink;
            dark.raycastTarget = false;

            land = Mathf.Clamp(land, 0, 5);
            back = Layer(all, 0, "back" + land);
            mid = Layer(all, 1, "mid" + land);
            for (int i = 0; i < Sparks; i++) sparks[i] = Ui.Pic("glow", all, Vector2.zero, Vector2.zero, new Vector2(10, 10), Color.white);
            front = Layer(all, 2, "front" + land);

            Rect safe = Screen.safeArea; // название стоит там же, где на заставке
            float top = Screen.height > 0 ? (Screen.height - safe.yMax) / Screen.height : 0, bottom = Screen.height > 0 ? safe.yMin / Screen.height : 0;
            RectTransform area = Ui.Fill("area", all);
            area.anchorMin = new Vector2(0, bottom);
            area.anchorMax = new Vector2(1, 1 - top);
            Ui.Icn(Hud.Logo, area, new Vector2(0.5f, 1), new Vector2(0, Hud.LogoAt), Hud.LogoWide).rectTransform.sizeDelta = new Vector2(Hud.LogoWide, Hud.LogoTall);

            var foot = new Vector2(0.5f, 0);
            Ui.Pic("glow", area, foot, new Vector2(0, 60), new Vector2(1500, 420), new Color(0.03f, 0.04f, 0.07f, 0.85f));
            tip = tip < 0 ? 0 : tip % tips.Length;
            NextTip = (tip + 1) % tips.Length;
            Ui.Label(Lang.T(tips[tip]), area, foot, new Vector2(0, 142), new Vector2(620, 80), 28, Ui.Cream);
            Ui.Pic("panel", area, foot, new Vector2(0, 74), new Vector2(BarWide + 12, BarHigh + 12), Ui.Ink, 2.4f);
            fill = Ui.Pic("panel", area, foot, Vector2.zero, new Vector2(BarHigh, BarHigh), MeshKit.Hex(0xFF8A2B), 3.4f).rectTransform;
            ember = Ui.Pic("glow", area, foot, Vector2.zero, new Vector2(96, 96), new Color(1f, 0.72f, 0.3f, 0.9f)).rectTransform;
            Show(0, 0);
        }

        /// <summary>Картина во весь экран: лишнее по краям обрезается.</summary>
        RectTransform Layer(Transform parent, int i, string name)
        {
            var picture = Resources.Load<Texture2D>("Loading/" + name);
            if (picture == null) return null;
            float w = Mathf.Max(wide, high * Shape);
            pictures[i] = Minimap.Layer(parent, picture, new Vector2(w, w / Shape));
            return pictures[i].rectTransform;
        }

        /// <summary>Готова такая доля мира. Полоса догоняет её плавно и назад не ходит.</summary>
        public void Show(float part, float dt)
        {
            age += dt;
            shown = Mathf.Max(shown, Mathf.Lerp(shown, Mathf.Clamp01(part), 1 - Mathf.Exp(-dt * 9)));
            // Дальний план чуть отъезжает, ближний подаётся вперёд: картина становится глубокой
            float drift = 1 - Mathf.Exp(-age * 0.45f);
            if (back != null) back.localScale = Vector3.one * (1.09f - 0.05f * drift);
            // Босс растёт на глазах и дышит, стоя на том же месте: точка опоры у его ног
            if (mid != null)
            {
                float grown = (0.97f + 0.075f * drift) * Mathf.Lerp(Short, 1, (high / wide - 1.78f) / 0.3f), breath = Mathf.Sin(age * 1.7f) * 0.006f;
                mid.localScale = new Vector3(grown * (1 - breath * 0.5f), grown * (1 + breath), 1);
                mid.anchoredPosition = new Vector2(Mathf.Sin(age * 0.6f) * 3, (mid.localScale.y - 1) * high * (0.5f - Feet));
            }
            if (front != null) { front.localScale = Vector3.one * (1.02f + 0.05f * drift); front.anchoredPosition = new Vector2(0, Mathf.Sin(age * 1.1f) * 2.5f); }
            float w = Mathf.Lerp(BarHigh, BarWide, shown);
            fill.sizeDelta = new Vector2(w, BarHigh);
            fill.anchoredPosition = new Vector2((w - BarWide) * 0.5f, 74);
            ember.anchoredPosition = new Vector2(w - BarWide * 0.5f - BarHigh * 0.5f, 74);
            ember.localScale = Vector3.one * (1 + 0.14f * Mathf.Sin(age * 9));
            for (int i = 0; i < Sparks; i++)
            {
                float lasts = 3.2f + 2.6f * MeshKit.Hash(i * 3 + 1), t = (age / lasts + MeshKit.Hash(i * 3 + 2)) % 1, size = 7 + 13 * MeshKit.Hash(i * 3 + 3);
                sparks[i].rectTransform.anchoredPosition = new Vector2((MeshKit.Hash(i * 7 + 4) * 1.1f - 0.05f) * wide + Mathf.Sin(age * (0.8f + MeshKit.Hash(i)) + i) * 26, (t * 0.95f - 0.05f) * high);
                sparks[i].rectTransform.sizeDelta = new Vector2(size, size);
                sparks[i].color = new Color(1f, Mathf.Lerp(0.85f, 0.45f, t), Mathf.Lerp(0.5f, 0.15f, t), Mathf.Clamp01(t * 6) * Mathf.Clamp01((1 - t) * 2.2f));
            }
        }

        /// <summary>Мир построен, экран тает. Говорит, когда его больше нет.</summary>
        public bool Lift(float dt)
        {
            Show(1, dt * 3);
            left -= dt;
            look.alpha = Mathf.Clamp01(left / FadeLasts);
            if (left > 0) return false;
            foreach (RawImage p in pictures)
            {
                if (p == null) continue;
                Texture done = p.texture;
                p.texture = null;
                Resources.UnloadAsset(done); // до следующего запуска картины не понадобятся
            }
            Object.Destroy(root);
            return true;
        }
    }
}
