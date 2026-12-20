using System.Collections;
using UnityEngine;

public class InteractiveDoor : MonoBehaviour
{
    public float openAngle = 90f;
    public float animationSeconds = .28f;
    public bool IsOpen { get; private set; }
    Quaternion closedRotation;
    Coroutine animationRoutine;

    void Awake() { closedRotation = transform.localRotation; }

    public void Interact()
    {
        IsOpen = !IsOpen;
        if (animationRoutine != null) StopCoroutine(animationRoutine);
        animationRoutine = StartCoroutine(Animate(IsOpen ? closedRotation * Quaternion.Euler(0, openAngle, 0) : closedRotation));
    }

    IEnumerator Animate(Quaternion target)
    {
        Quaternion start = transform.localRotation;
        float t = 0;
        while (t < animationSeconds)
        {
            t += Time.deltaTime;
            transform.localRotation = Quaternion.Slerp(start, target, Mathf.Clamp01(t / animationSeconds));
            yield return null;
        }
        transform.localRotation = target;
        animationRoutine = null;
    }

    public bool CanPass() => IsOpen;
}
