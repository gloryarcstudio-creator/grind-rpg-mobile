// PressCheck МОДЕЛИ КУДА: каждая сетка в порядке точки, нормали, цвета, кости, веса, треугольники; клипы сплошными числами
using System; using System.IO; using System.Diagnostics; using System.Linq; using UnityEngine; using Ember.Game;
namespace UnityEngine {
  public struct Vector3 { public float x,y,z; public Vector3(float x,float y,float z){ this.x=x; this.y=y; this.z=z; } }
  public struct Color32 { public byte r,g,b,a; public Color32(byte r,byte g,byte b,byte a){ this.r=r; this.g=g; this.b=b; this.a=a; } }
  public struct BoneWeight { public int boneIndex0,boneIndex1,boneIndex2,boneIndex3; public float weight0,weight1,weight2,weight3; } }
namespace Ember.Game {
  public class Hide { public Vector3[] Points,Normals; public Color32[] Colors; public BoneWeight[] Skin; public int[] Triangles; }
  public class Clip { public int Frames; public short[] Roots,Turns; } }
static class Program {
  static void Main(string[] a){ var root=a[0].TrimEnd('/')+"/"; var w=new Stopwatch(); int n=0;
    foreach(var f in Directory.GetFiles(root,"*.bytes",SearchOption.AllDirectories).OrderBy(x=>x,StringComparer.Ordinal)){ var d=File.ReadAllBytes(f); var to=a[1].TrimEnd('/')+"/"+f.Substring(root.Length).Replace('/','~'); n++;
      using var o=new BinaryWriter(File.Create(to)); w.Start(); var p=new Pressed(d,f); w.Stop();
      if(d[4]==2){ var h=p.Head; int q=0,b=h[q++]; for(int i=0;i<b;i++) q+=1+h[q]; int k=BitConverter.ToUInt16(h,q); q+=2; for(;k>0;k--){ q+=1+h[q]+15; var c=new Clip{Frames=BitConverter.ToUInt16(h,q-11)}; w.Start(); p.Frames(c,b); w.Stop(); foreach(var x in c.Roots) o.Write(x); foreach(var x in c.Turns) o.Write(x); } continue; }
      for(int i=0;i<p.Parts;i++){ w.Start(); var h=p.Read(i); w.Stop(); if(i==1){ var again=new Pressed(d,f).Read(1); if(!again.Points.SequenceEqual(h.Points)) throw new Exception("лёгкая сетка сама по себе другая "+f); }
        o.Write(h.Points.Length); o.Write(h.Triangles.Length); foreach(var v in h.Points){ o.Write(v.x); o.Write(v.y); o.Write(v.z); }
        if(h.Normals!=null){ foreach(var v in h.Normals){ o.Write((sbyte)MathF.Round(v.x*127)); o.Write((sbyte)MathF.Round(v.y*127)); o.Write((sbyte)MathF.Round(v.z*127)); } foreach(var c in h.Colors){ o.Write(c.r); o.Write(c.g); o.Write(c.b); o.Write(c.a); } }
        if(h.Skin!=null){ foreach(var s in h.Skin){ o.Write((byte)s.boneIndex0); o.Write((byte)s.boneIndex1); o.Write((byte)s.boneIndex2); o.Write((byte)s.boneIndex3); } foreach(var s in h.Skin){ o.Write((byte)MathF.Round(s.weight0*255)); o.Write((byte)MathF.Round(s.weight1*255)); o.Write((byte)MathF.Round(s.weight2*255)); o.Write((byte)MathF.Round(s.weight3*255)); } }
        foreach(var t in h.Triangles) o.Write((ushort)t); } }
    Console.WriteLine($"файлов {n}, развёрнуто за {w.ElapsedMilliseconds} мс"); } }
