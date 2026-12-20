using UnityEngine;

public class StairBuilder : MonoBehaviour
{
    [Range(4,16)] public int stepCount = 8;
    public float width = 1.8f, totalRise = 2.6f, totalRun = 3.2f;
    public Color stepColor = new Color(.65f,.47f,.31f);

    [ContextMenu("Rebuild Steps")]
    public void Build()
    {
        for (int i=transform.childCount-1; i>=0; i--)
        {
            var child=transform.GetChild(i);
            if (Application.isPlaying) Destroy(child.gameObject); else DestroyImmediate(child.gameObject);
        }
        float rise=totalRise/stepCount, run=totalRun/stepCount;
        for (int i=0; i<stepCount; i++)
        {
            var step=GameObject.CreatePrimitive(PrimitiveType.Cube);
            step.name=$"Step_{i+1:00}";
            step.transform.SetParent(transform,false);
            step.transform.localScale=new Vector3(width,rise,run);
            step.transform.localPosition=new Vector3(0,rise*(i+.5f),run*(i+.5f));
            var renderer=step.GetComponent<Renderer>();
            var mat=new Material(Shader.Find("Standard")); mat.color=stepColor; renderer.material=mat;
        }
    }
}
