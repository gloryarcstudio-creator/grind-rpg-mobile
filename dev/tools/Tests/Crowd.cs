using System; using System.Collections.Generic; using System.Linq; using Ember.Core;

/// <summary>Боевой порядок: никто не стоит внутри другого, враги бьют ближнего, на ходу всё по-прежнему, уйти от удара можно.</summary>
static class Crowd {
  static int fails;
  static void Check(bool ok,string what){ if(!ok) fails++; Console.WriteLine((ok?"ok   ":"FAIL ")+what); }
  static readonly System.Reflection.BindingFlags Own=System.Reflection.BindingFlags.Instance|System.Reflection.BindingFlags.NonPublic;
  static readonly string[][] Teams={new[]{"lisa","veresk"},new[]{"lisa","veresk","grom"},new[]{"lisa","grom","klyk"},new[]{"yara","sever","vikhr"},new[]{"zola","vikhr","bulat"},new[]{"zola","bulat","mara"},new[]{"voron","bulat","yara"}};
  static readonly V2 still=new V2(0,0);
  static void Put(World w,V2 at){ foreach(var u in w.Party)u.Pos=at; var tr=(List<V2>)typeof(World).GetField("trail",Own).GetValue(w); tr.Clear(); tr.Add(at); }
  static World Squad(int seed,params string[] team){ var w=new World(seed); w.SetDay(20); w.OpenGates=9; w.Slots=4; foreach(var h in team){ w.Copies[h]=3; if(!w.Team.Contains(h))w.ToggleHero(h); } w.Bonus[(int)Stat.Hp]=1e9f; w.Hp=w.MaxHp; return w; }
  /// <summary>Насколько глубоко точка сидит в теле врага, меньше нуля — внутри.</summary>
  static float In(Enemy e,V2 p){ var d=e.Def; if(d.Fore<=0)return V2.Dist(e.Pos,p)-d.Half; V2 a=e.Pos-e.Dir*(d.Back-d.Half*.5f),b=e.Pos+e.Dir*(d.Fore-d.Half*.5f),l=b-a; float t=Math.Clamp(((p.x-a.x)*l.x+(p.y-a.y)*l.y)/l.SqrLen,0,1); return V2.Dist(a+l*t,p)-d.Half; }
  static List<Enemy> Packs(World w,int land,int n)=>w.Enemies.Where(e=>!e.Tower&&!e.Bare&&!e.Def.Boss&&e.Def.Damage>0&&Map.ZoneOf(e.Home)==land&&!e.Def.Shoots&&e.Def.Range<3&&e.Def.Vip==0&&!w.Map.Dens.Any(d=>d.Has(e.Home+new V2(0,-6),1))).OrderByDescending(e=>w.Enemies.Count(o=>o.Def.Damage>0&&!o.Tower&&!o.Bare&&V2.Dist(o.Home,e.Home)<5)).Take(n).ToList();

  public static int All(){
    for(int land=0;land<6;land++) Fight(land);
    // отряд из одного: враги бьют только ведущего
    { var w=Squad(1); var foe=Packs(w,0,1)[0]; Put(w,foe.Home+new V2(0,-3)); int other=0,hits=0; for(int i=0;i<300;i++){ w.Events.Clear(); w.Hp=w.MaxHp; w.Tick(1/30f,still); other+=w.Enemies.Count(e=>e.Prey>0); hits+=w.Events.Count(e=>e.Type==Ev.PlayerHit); } Check(w.Party.Count==1&&other==0,"герой один: чужих жертв нет"); }
    // на ходу враги гонятся за ведущим
    { var w=Squad(2,Teams[1]); var foe=Packs(w,1,1)[0]; Put(w,foe.Home+new V2(0,-3)); for(int i=0;i<90;i++){ foe.Hp=foe.MaxHp; w.Hp=w.MaxHp; w.Tick(1/30f,still); } int before=w.Enemies.Count(e=>e.Alive&&e.Angry); int wrong=0; for(int i=0;i<60;i++){ w.Tick(1/30f,new V2(0,-1)); if(i>25)wrong+=w.Enemies.Count(e=>e.Alive&&e.Angry&&e.Prey>0&&e.Windup<=0); } Check(before>0&&wrong==0,"пошли: "+before+" врагов гонятся за ведущим, а не за хвостом"); }
    // от замаха можно уйти
    { int swings=0,got=0; for(int s=0;s<12;s++){ var w=Squad(20+s,"lisa","grom"); var foe=Packs(w,s%6,1)[0]; foreach(var e in w.Enemies)if(e!=foe){ e.Alive=false; e.RespawnLeft=1e6f; } Put(w,foe.Home+new V2(0,-2.5f)); bool swing=false; for(int i=0;i<240&&!swing;i++){ foe.Hp=foe.MaxHp; w.Hp=w.MaxHp; w.Tick(1/30f,still); swing=foe.Windup>0.2f; } if(!swing)continue; swings++; w.Events.Clear(); V2 off=(w.Pos-foe.Pos).Norm; for(int i=0;i<24;i++){ w.Tick(1/30f,off); if(foe.Windup<=0)break; } w.Tick(1/30f,off); got+=w.Events.Any(e=>e.Type==Ev.PlayerHit)?1:0; } Check(swings>=8&&got<=swings/3,"ушли из-под замаха: задело "+got+" раз из "+swings); }
    // удар указывает, кого задели
    { int wrong=0,side=0,all=0; for(int land=1;land<6;land++){ var w=Squad(40+land,Teams[land]); var foe=Packs(w,land,1)[0]; Put(w,foe.Home+new V2(0,-3)); for(int i=0;i<400;i++){ foreach(var e in w.Enemies)if(e.Angry&&e.Alive)e.Hp=e.MaxHp; w.Hp=w.MaxHp; w.Events.Clear(); w.Tick(1/30f,still); foreach(var ev in w.Events)if(ev.Type==Ev.PlayerHit){ all++; if(ev.Unit<0||ev.Unit>=w.Party.Count)wrong++; if(ev.Unit>0)side++; } } } Check(wrong==0&&all>20&&side>0&&side<all,"удары: всего "+all+", по спутникам "+side); }
    // бросили отряд: враг отстаёт, как раньше
    { var w=Squad(5,Teams[2]); var foe=Packs(w,2,1)[0]; Put(w,foe.Home+new V2(0,-3)); for(int i=0;i<30;i++){ foreach(var e in w.Enemies)if(e.Angry&&e.Alive)e.Hp=e.MaxHp; w.Hp=w.MaxHp; w.Tick(1/30f,still); } int angry=w.Enemies.Count(e=>e.Alive&&e.Angry); var fire=w.Map.Hearths.OrderBy(h=>V2.Dist(h.Pos,foe.Home)).First().Pos; foreach(var e in w.Enemies)if(!e.Angry){ e.Alive=false; e.RespawnLeft=1e6f; } for(int i=2;i<5;i++)w.Bonus[i]=1e6f; for(int i=0;i<900;i++){ V2 to=fire+new V2(0,-1.2f)-w.Pos; w.Tick(1/30f,i<450&&to.Len>.3f?to.Norm:still); } Check(angry>0&&w.Enemies.All(e=>!e.Alive||!e.Angry),"ушли к костру: гнались "+angry+", осталось сердитых "+w.Enemies.Count(e=>e.Alive&&e.Angry)); }
    // боссы: ведущего видят, спутники в туше не стоят
    foreach(var boss in new World(1).Enemies.Where(e=>e.Def.Boss&&!e.Tower).Select(e=>e.Index)){ var w=Squad(60,"grom","bulat","mara"); var b=w.Enemies[boss]; b.MaxHp=1e12f; foreach(var e in w.Enemies)if(e!=b){ e.Alive=false; e.RespawnLeft=1e6f; } Put(w,b.Home+new V2(0,-b.Def.Radius-1.2f)); int inside=0,frames=0,hits=0; for(int i=0;i<450;i++){ b.Hp=b.MaxHp; w.Hp=w.MaxHp; w.Events.Clear(); w.Tick(1/30f,still); hits+=w.Events.Count(e=>e.Type==Ev.EnemyHit||e.Type==Ev.EnemyAttack); if(i<60)continue; frames++; foreach(var u in w.Party)if(In(b,u.Pos)<-.1f)inside++; } Check(b.Angry&&hits>5&&inside<frames*.12f,"босс "+b.Def.Id+": внутри туши "+(inside/(float)frames).ToString("0.00")+", событий боя "+hits); }
    return fails; }

  /// <summary>Отряд входит в стаю и стоит, враги не кончаются. Считаем, сколько раз фигуры оказались друг в друге.</summary>
  static void Fight(int land){ double foe2=0,hero=0,own=0,frames=0,run=0,idle=0; int wins=0,outside=0;
    for(int f=0;f<6;f++){ var w=Squad(100+f,Teams[land]); var foe=w.Enemies[Packs(w,land,6)[f].Index]; Put(w,foe.Home+new V2(0,-6)); foreach(var e in w.Enemies)if(e.Alive&&!e.Tower&&V2.Dist(e.Home,foe.Home)<9&&!e.Def.Rooted&&e.Def.Damage>0)e.Hp=e.MaxHp=w.HeroDamage(w.Party[0].Hero)*30;
      var was=new Dictionary<Enemy,V2>(); for(int i=0;i<360;i++){ w.Events.Clear(); w.Hp=w.MaxHp; w.Tick(1/30f,i<22?new V2(0,1):still); wins+=w.Events.Count(e=>e.Type==Ev.EnemyDied); if(i<60)continue; var foes=w.Enemies.Where(e=>e.Alive&&e.Angry&&!e.Def.Rooted&&!e.Under&&V2.Dist(e.Pos,w.Pos)<6).ToList(); if(foes.Count==0)continue; frames++;
        for(int a=0;a<foes.Count;a++){ var A=foes[a]; for(int b=0;b<a;b++){ var B=foes[b]; if(Math.Min(In(B,A.Pos),Math.Min(In(B,A.Pos+A.Dir*A.Def.Fore*.7f),In(B,A.Pos-A.Dir*A.Def.Back*.7f)))<A.Def.Half*.55f)foe2++; } foreach(var u in w.Party)if(In(A,u.Pos)<.05f)hero++;
          // бежит на месте: шагает, а сам не сдвинулся
          if(A.Moving&&was.TryGetValue(A,out var p)&&V2.Dist(p,A.Pos)<.004f)run++; was[A]=A.Pos; }
        for(int a=0;a<w.Party.Count;a++){ for(int b=0;b<a;b++)if(V2.Dist(w.Party[a].Pos,w.Party[b].Pos)<.7f)own++; if(V2.Dist(w.Map.Resolve(w.Party[a].Pos,.2f,9,0),w.Party[a].Pos)>.12f)outside++; } if(foes.Count>1&&w.Party.All(u=>u.Cooldown<=0))idle++; } }
    Check(foe2/frames<.08&&hero/frames<.15&&own/frames<.12,"земля "+land+": друг в друге враги "+(foe2/frames).ToString("0.00")+", враг и герой "+(hero/frames).ToString("0.00")+", свои "+(own/frames).ToString("0.00")+", побед "+wins);
    Check(run/frames<.12&&outside<frames*.03&&idle<frames*.15,"земля "+land+": бегут на месте "+(run/frames).ToString("0.00")+", в камнях "+outside+", никто не бьёт "+(idle/frames).ToString("0.00")); }
}
