using UnityEngine;

// Procedural placeholder animation until authored animation clips are integrated.
public class AvatarPlaceholderAnimator : MonoBehaviour
{
    public MobileAvatarController controller;
    public Transform visualRoot;
    public float bobAmplitude = .045f;
    public float bobFrequency = 9f;
    Vector3 initialLocalPosition;
    float phase;
    void Awake() { if (visualRoot) initialLocalPosition = visualRoot.localPosition; }
    void Update()
    {
        if (!visualRoot || !controller) return;
        bool moving = controller.moveInput.sqrMagnitude > .02f;
        phase += Time.deltaTime * bobFrequency;
        Vector3 p = initialLocalPosition;
        if (moving) p.y += Mathf.Sin(phase) * bobAmplitude;
        visualRoot.localPosition = p;
    }
}
