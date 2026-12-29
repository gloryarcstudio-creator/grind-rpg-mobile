using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>
    /// Движение окон. Раньше окно возникало и пропадало за один кадр. Теперь табличка выскакивает с лёгким отскоком,
    /// карточка под помостом выезжает снизу, всё, что на них лежит, проступает волной сверху вниз, соседняя вкладка
    /// въезжает сбоку, а закрытое окно гаснет. Нажимать кнопки можно сразу: места и размеры в конце ровно те, что
    /// задало само окно, а если окно двигает свои части во время волны, волна уступает ему.
    /// </summary>
    public class Flow
    {
        /// <summary>Проверкам: окна сразу стоят на местах.</summary>
        public static bool Still;
        /// <summary>Куда листают: 1 — следующая вкладка или герой, −1 — предыдущие. Живёт до ближайшего окна.</summary>
        public int Way;

        const float Pop = 0.3f, Slide = 0.32f, Wave = 0.16f, Each = 0.22f, Slip = 0.2f, Fade = 0.16f, Lift = 0.3f, Out = 0.15f;
        const float Step = 1 / 30f; // тяжёлое окно собирается дольше кадра: движение начинается с начала, а не с середины
        const float Eps = 0.01f;

        /// <summary>Одна часть окна: откуда едет, какой была меньше, когда вступает.</summary>
        class Piece
        {
            public RectTransform Rect;
            public CanvasGroup Look;
            public Vector2 Home, Put, Off;
            public Vector3 Full, Grown;
            public float From = 1, Wait, Long, Age;
            public bool Springy;
        }

        readonly Transform canvas;
        readonly List<Piece> pieces = new List<Piece>();
        GameObject shown, gone;
        CanvasGroup goneLook;
        RectTransform goneBody;
        Vector2 goneHome;
        Transform body;
        Image shade, curtain;
        float shadeFull, shadeIn, curtainLeft, curtainFull, goneAge;
        string name = "", goneName = "";
        bool fresh, sheet, goneSheet, again;
        int skip, way;

        public Flow(Transform canvas) { this.canvas = canvas; }

        /// <summary>Табличка посреди экрана: back — тень на весь экран, rim — сама табличка, box — где лежит содержимое.</summary>
        public void Rise(string title, GameObject window, Image back, RectTransform rim, Transform box)
        {
            Begin(title, window, box, false);
            skip = box.childCount; // название и крестик приезжают вместе с табличкой
            shade = back;
            shadeFull = back.color.a;
            shadeIn = again || Still ? 1 : 0;
            if (Still || again) return;
            Tone(shade, 0);
            Hide(Add(rim, 0, Pop, 0.86f, new Vector2(0, -36), true));
        }

        /// <summary>Окно с помостом: части приколоты к краям экрана и съезжаются с этих краёв.</summary>
        public void Rise(string title, GameObject window, Transform area)
        {
            Begin(title, window, area, true);
            skip = 0;
            shade = null;
            if (Still) return;
            if (!again) { Curtain(0.75f); curtain.transform.SetAsLastSibling(); window.transform.SetAsLastSibling(); }
            if (!again || way != 0) area.gameObject.AddComponent<CanvasGroup>().alpha = 0; // части ещё не разложены: до первого шага их не видно
        }

        void Begin(string title, GameObject window, Transform to, bool wide)
        {
            again = gone != null && goneAge == 0 && goneName == title && goneSheet == wide; // то же окно собрано заново
            way = again ? Way : 0;
            Way = 0;
            Drop();
            pieces.Clear();
            shown = window;
            name = title;
            body = to;
            sheet = wide;
            fresh = true;
        }

        /// <summary>Окно закрыли: оно ещё миг гаснет, но нажатий уже не принимает.</summary>
        public void Leave(GameObject window)
        {
            Drop();
            pieces.Clear();
            fresh = false;
            shade = null;
            if (Still || window != shown || !window.activeSelf) { Object.Destroy(window); shown = null; return; }
            shown = null;
            gone = window;
            goneName = name;
            goneSheet = sheet;
            goneAge = 0;
            goneLook = Ui.Veil(window);
            goneLook.blocksRaycasts = false;
            goneBody = (RectTransform)(sheet ? body : body.parent);
            goneHome = goneBody.anchoredPosition;
        }

        void Drop()
        {
            if (gone != null) Object.Destroy(gone);
            gone = null;
        }

        /// <summary>Поле сменилось помостом или наоборот: тень прячет скачок камеры и тут же сходит.</summary>
        void Curtain(float dark)
        {
            if (curtain == null)
            {
                curtain = Ui.Pic("panel", canvas, new Vector2(0.5f, 0.5f), Vector2.zero, Vector2.zero, Color.clear);
                curtain.sprite = null;
                curtain.type = Image.Type.Simple;
                curtain.raycastTarget = false;
                var r = curtain.rectTransform;
                r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one;
                r.offsetMin = Vector2.zero; r.offsetMax = Vector2.zero;
            }
            curtainFull = dark;
            curtainLeft = 1;
            curtain.gameObject.SetActive(true);
            curtain.color = new Color(0.05f, 0.07f, 0.11f, dark);
        }

        public void Tick(float real)
        {
            float dt = Mathf.Min(real, Step);
            if (gone != null && goneAge == 0 && goneSheet && shown == null) Curtain(0.6f); // помост убрали, под листом снова поле
            if (fresh) Lay();
            if (shade != null && shadeIn < 1)
            {
                shadeIn = Mathf.MoveTowards(shadeIn, 1, dt / Fade);
                Tone(shade, shadeFull * shadeIn);
            }
            for (int i = pieces.Count - 1; i >= 0; i--) if (Move(pieces[i], dt)) pieces.RemoveAt(i);
            if (curtainLeft > 0)
            {
                curtainLeft = Mathf.MoveTowards(curtainLeft, 0, dt / Lift);
                Tone(curtain, curtainFull * curtainLeft * curtainLeft);
                if (curtainLeft <= 0) curtain.gameObject.SetActive(false);
            }
            if (gone == null) return;
            goneAge += dt;
            float k = goneAge / Out;
            if (k >= 1) { Drop(); return; }
            goneLook.alpha = 1 - k * k;
            if (goneSheet) goneBody.anchoredPosition = goneHome + new Vector2(0, -110 * k * k);
            else goneBody.localScale = Vector3.one * (1 - 0.1f * k * k);
        }

        /// <summary>Окно собрано: раздать частям движение.</summary>
        void Lay()
        {
            fresh = false;
            if (Still || again && way == 0) return;
            if (!sheet) { Spread(body, skip, 0.06f); return; }
            CanvasGroup whole = body.GetComponent<CanvasGroup>();
            whole.alpha = 1;
            for (int i = 0; i < body.childCount; i++)
            {
                var r = (RectTransform)body.GetChild(i);
                if (r.anchorMin.x != r.anchorMax.x || !r.gameObject.activeSelf) continue; // растянутые листы невидимы, они только ловят палец
                bool low = r.anchorMin.y == 0 && r.anchorMax.y == 0, card = low && r.sizeDelta.x > 600;
                if (card)
                {
                    if (!again) Add(r, 0, Slide, 1, new Vector2(0, -r.sizeDelta.y * 0.5f - r.anchoredPosition.y), false);
                    if (r.childCount > 0) Spread(r.GetChild(0), 0, again ? 0 : 0.07f);
                }
                else if (again) { if (r.GetComponent<Button>() == null) Hide(Add(r, 0, Slip, 1, new Vector2(way * 90, 0), false)); }
                else if (r.anchorMin.y == 1) Hide(Add(r, 0.05f + 0.0002f * -r.anchoredPosition.y, Each, 1, new Vector2(0, 70), false));
                else Hide(Add(r, 0.16f, Each, 0.6f, Vector2.zero, true));
            }
        }

        /// <summary>Волна по содержимому: верхние части вступают раньше нижних, левые чуть раньше правых.</summary>
        void Spread(Transform box, int from, float wait)
        {
            float tall = Mathf.Max(1, ((RectTransform)box).sizeDelta.y), wide = Mathf.Max(1, ((RectTransform)box).sizeDelta.x);
            for (int i = from; i < box.childCount; i++)
            {
                var r = (RectTransform)box.GetChild(i);
                if (!r.gameObject.activeSelf || r.anchorMin.x != r.anchorMax.x) continue;
                if (way != 0 && (r.gameObject.name.StartsWith("tab ") || r.anchorMin.y == 1 && r.anchoredPosition.y > -60)) continue; // закладки, название и кошелёк стоят, меняется страница
                float down = Mathf.Clamp01(1 - r.anchorMin.y - r.anchoredPosition.y / tall), over = Mathf.Clamp01(r.anchorMin.x + r.anchoredPosition.x / wide);
                if (way != 0) Hide(Add(r, 0.04f * down, Slip, 1, new Vector2(way * 90, 0), false));
                else Hide(Add(r, wait + Wave * (down * 0.8f + over * 0.2f), Each, 0.8f, Vector2.zero, true));
            }
        }

        Piece Add(RectTransform r, float wait, float time, float from, Vector2 off, bool springy)
        {
            var p = new Piece { Rect = r, Home = r.anchoredPosition, Full = r.localScale, Wait = wait, Long = time, From = from, Off = off, Springy = springy };
            p.Put = p.Home;
            p.Grown = p.Full;
            pieces.Add(p);
            Set(p, 0);
            return p;
        }

        /// <summary>Часть ещё и проступает. Если прозрачностью уже ведает само окно, её не трогаем.</summary>
        static void Hide(Piece p)
        {
            if (p.Rect.GetComponent<CanvasGroup>() != null) return;
            p.Look = p.Rect.gameObject.AddComponent<CanvasGroup>();
            p.Look.alpha = 0;
        }

        static bool Move(Piece p, float dt)
        {
            if (p.Rect == null) return true;
            Vector2 at = p.Rect.anchoredPosition;
            Vector3 size = p.Rect.localScale;
            // Окно само переставило часть: новое место и есть её дом
            if (Mathf.Abs(at.x - p.Put.x) + Mathf.Abs(at.y - p.Put.y) > Eps) p.Home = at;
            if (Mathf.Abs(size.x - p.Grown.x) + Mathf.Abs(size.y - p.Grown.y) > Eps) p.Full = size;
            p.Age += dt;
            float t = Mathf.Clamp01((p.Age - p.Wait) / p.Long);
            Set(p, t);
            if (p.Look != null) p.Look.alpha = Mathf.Clamp01(t * 2.2f);
            return t >= 1;
        }

        static void Set(Piece p, float t)
        {
            float u = 1 - t, smooth = 1 - u * u * u, spring = 1 - 3.2f * u * u * u + 2.2f * u * u;
            float k = p.Springy ? spring : smooth;
            p.Put = p.Home + p.Off * (1 - k);
            p.Grown = p.Full * (p.From + (1 - p.From) * k);
            if (p.Off.x != 0 || p.Off.y != 0) p.Rect.anchoredPosition = p.Put;
            else p.Put = p.Home;
            if (p.From != 1) p.Rect.localScale = p.Grown;
            else p.Grown = p.Full;
        }

        static void Tone(Image image, float alpha)
        {
            Color c = image.color;
            c.a = alpha;
            image.color = c;
        }
    }
}
