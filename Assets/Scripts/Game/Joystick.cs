using Ember.Core;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Ember.Game
{
    /// <summary>Плавающий джойстик: появляется там, где палец коснулся экрана.</summary>
    public class Joystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
    {
        public Canvas Canvas;
        RectTransform ring, knob;
        Vector2 origin, value;
        int finger = int.MinValue;
        const float Reach = 78f;

        public bool Held { get { return finger != int.MinValue; } }
        public V2 Value { get { return new V2(value.x, value.y); } }

        public void Build()
        {
            var hit = gameObject.AddComponent<Image>();
            hit.color = new Color(0, 0, 0, 0);
            ring = Ui.Pic("joy", transform, Vector2.zero, Vector2.zero, new Vector2(190, 190), new Color(1, 1, 1, 0.75f)).rectTransform;
            knob = Ui.Pic("circle", ring, new Vector2(0.5f, 0.5f), Vector2.zero, new Vector2(84, 84), new Color(1, 1, 1, 0.75f)).rectTransform;
            ring.gameObject.SetActive(false);
        }

        public void OnPointerDown(PointerEventData e)
        {
            if (finger != int.MinValue) return;
            finger = e.pointerId;
            origin = e.position / Canvas.scaleFactor;
            ring.gameObject.SetActive(true);
            Place();
        }

        public void OnDrag(PointerEventData e)
        {
            if (e.pointerId != finger) return;
            Vector2 p = e.position / Canvas.scaleFactor, d = p - origin;
            // Если увести палец далеко, джойстик подтягивается следом
            if (d.magnitude > Reach * 1.5f) { origin = p - d.normalized * (Reach * 1.5f); d = p - origin; }
            value = Vector2.ClampMagnitude(d / Reach, 1f);
            Place();
        }

        public void OnPointerUp(PointerEventData e)
        {
            if (e.pointerId == finger) Release();
        }

        void Place()
        {
            ring.anchoredPosition = origin;
            knob.anchoredPosition = value * Reach;
        }

        public void Release()
        {
            finger = int.MinValue;
            value = Vector2.zero;
            if (ring != null) ring.gameObject.SetActive(false);
        }

        void OnDisable() { Release(); }
    }
}
