// Постановка картин для экрана загрузки и магазина: расставить бойцов и босса в нужных позах и поставить камеру. Только для tools/poster.js
using System;using System.Collections.Generic;using System.Globalization;using System.Reflection;using System.Text;using Ember.Core;using Ember.Game;
namespace UnityEngine{
public static class Poster{
  const BindingFlags All=BindingFlags.Instance|BindingFlags.NonPublic|BindingFlags.Public;
  static object F(object o,string n)=>o.GetType().GetField(n,All).GetValue(o);
  static float noon=-1;
  static float N(string s)=>float.Parse(s,CultureInfo.InvariantCulture);
  static Actor Find(object g,World w,string who){
    if(who=="pet")return(Actor)F(g,"pet");
    foreach(var u in w.Party)if(u.Hero.Id==who)return((Dictionary<Unit,Actor>)F(g,"heroes"))[u];
    var all=(Actor[])F(g,"enemies");foreach(var e in w.Enemies)if(e.Def.Id==who&&!e.Tower&&!e.Bare)return all[e.Index];return null;}
  // actor:кто:клип:секунда:x:y:куда смотрит:рост, x и y в метрах мира
  public static string Do(object g,World w,string cmd){
    var a=cmd.Split(':');
    if(a[0]=="actor"){var who=Find(g,w,a[1]);if(who==null)return "нет "+a[1];float to=N(a[3]);var at=new V2(N(a[4]),N(a[5]));double r=N(a[6])*Math.PI/180;var dir=new V2((float)Math.Sin(r),(float)Math.Cos(r));
      who.Cancel();who.Face(dir);foreach(var n in new[]{"blinkIn","blinkAge","yawnAge"})who.GetType().GetField(n,All).SetValue(who,99f);who.Go.SetActive(true);if(a[2]!="-")who.Act(a[2],to);for(float t=0;t<to;t+=1/60f)who.Tick(1/60f,at,dir,false,0,t,false);
      who.Go.transform.localScale=who.Go.transform.localScale*(a.Length>7?N(a[7]):1);var ids=new StringBuilder();Ids(who.Go.transform,ids);return ids.ToString();}
    // Лента за клинком живёт отдельно от бойца и на картине лежит чужим осколком
    if(a[0]=="hide"&&a[1]=="ribbon"){((GameObject)F(F(g,"fx"),"ribbonLook")).SetActive(false);return "";}
    if(a[0]=="hide"&&a[1]=="rest"){var all=(Actor[])F(g,"enemies");foreach(var e in w.Enemies)if(e.Def.Id!=a[2]&&all[e.Index]!=null)all[e.Index].Go.SetActive(false);return "";}
    // rings:0 убирает золотые круги у костров и досок: на открытках они лишние
    if(a[0]=="rings"){foreach(var c in (MeshRenderer[])F(F(g,"scenery"),"circles"))c.gameObject.SetActive(a[1]!="0");foreach(var p in (Array)F(F(g,"notices"),"all"))((MeshRenderer)F(p,"Ring")).gameObject.SetActive(a[1]!="0");return "";}
    if(a[0]=="hide"){var who=Find(g,w,a[1]);if(who!=null)who.Go.SetActive(false);return "";}
    // cam:поворот:наклон:дальность:x:высота:y:угол зрения:земля
    if(a[0]=="cam"){var cam=(Camera)F(g,"cam");cam.fieldOfView=N(a[7]);cam.transform.rotation=Quaternion.Euler(N(a[2]),N(a[1]),0);cam.transform.position=new Vector3(N(a[4]),N(a[5]),N(a[6]))-cam.transform.forward*N(a[3]);cam.nearClipPlane=a.Length>9?N(a[9]):1;cam.farClipPlane=N(a[3])+36;QualitySettings.shadowDistance=N(a[3])+16;
      ((Scenery)F(g,"scenery")).Reveal(N(a[6])-40,N(a[6])+N(a[3])+70);((Vista)F(g,"vista")).Show(1,new V2(N(a[4]),N(a[6])),N(a[1]),int.Parse(a[8]),Mood.Of(w.Circle),cam);return "";}
    // sun:наклон:поворот:сила: свет, под которым снимают бойцов. Сила считается от дневной, 0 оставляет один рассеянный свет
    if(a[0]=="sun"){var sun=(Light)F(g,"sun");if(noon<0)noon=sun.intensity;sun.transform.rotation=Quaternion.Euler(N(a[1]),N(a[2]),0);sun.intensity=noon*N(a[3]);return "";}
    return "?";}
  static void Ids(Transform t,StringBuilder b){foreach(var c in t.gameObject.comps)if(c is Renderer r&&r.shadowCastingMode!=Rendering.ShadowCastingMode.ShadowsOnly)b.Append(r.id).Append(' ');foreach(var k in t.kids)Ids(k,b);}
}}
