using UnityEngine;

// Attach to a scene controller. Assign two cameras in the Inspector.
public class CameraModeSwitcher : MonoBehaviour
{
    public Camera thirdPersonCamera;
    public Camera isometricCamera;
    public bool IsIsometric { get; private set; }

    public void ToggleMode() => SetIsometric(!IsIsometric);

    public void SetIsometric(bool enabled)
    {
        IsIsometric = enabled;
        if (thirdPersonCamera != null) thirdPersonCamera.gameObject.SetActive(!enabled);
        if (isometricCamera != null) isometricCamera.gameObject.SetActive(enabled);
    }
}
