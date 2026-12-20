using UnityEngine;

[RequireComponent(typeof(CharacterController))]
public class MobileAvatarController : MonoBehaviour
{
    public float moveSpeed = 4f, turnSpeed = 10f, gravity = 18f;
    public Transform cameraBasis;
    public Vector2 moveInput; // x=strafe, y=forward; positive y advances.
    CharacterController controller; float verticalSpeed;
    void Awake() => controller = GetComponent<CharacterController>();
    void Update() {
        Transform basis = cameraBasis ? cameraBasis : transform;
        Vector3 forward = Vector3.ProjectOnPlane(basis.forward, Vector3.up).normalized;
        Vector3 right = Vector3.ProjectOnPlane(basis.right, Vector3.up).normalized;
        Vector3 direction = Vector3.ClampMagnitude(right * moveInput.x + forward * moveInput.y, 1f);
        if (controller.isGrounded && verticalSpeed < 0) verticalSpeed = -1f;
        verticalSpeed -= gravity * Time.deltaTime;
        controller.Move((direction * moveSpeed + Vector3.up * verticalSpeed) * Time.deltaTime);
        if (direction.sqrMagnitude > .001f) {
            Quaternion target = Quaternion.LookRotation(direction, Vector3.up);
            transform.rotation = Quaternion.Slerp(transform.rotation, target, turnSpeed * Time.deltaTime);
        }
    }
}
