// меченые звери: node m23.js a [от до] — все по очереди вблизи; b — бой и копия; c — окно «Где искать»; d — карта; e — совет новичку
const S=require('./shots.js');const what=process.argv[2]||'a',from=+(process.argv[3]||0),to=+(process.argv[4]||15);
const T={
 async z(g){for(const h of['lisa','veresk','grom','klyk','sever','yara','vikhr','zola','bulat'])await g.dbg('hero:'+h,2);await g.dbg('stat',0,900000);await g.dbg('gates',4,6);
  for(let i=from;i<=to;i++){await g.dbg('mark',i,5.4);await g.step(i===from?150:12);await g.shot('m_z'+i);}},
 async a(g){for(const h of['lisa','veresk','grom','klyk','sever','yara','vikhr','zola','bulat']){await g.dbg('slots',4);await g.dbg('hero:'+h,2);}await g.dbg('stat',0,900000);await g.dbg('gates',4,6);
  for(let i=from;i<=to;i++){await g.dbg('mark',i,2.6);await g.step(26);await g.shot('m_'+i);}},
 async b(g){await g.dbg('hero:lisa',3);await g.dbg('slots',2);await g.dbg('stat',0,3000);await g.dbg('stat',2,60);await g.dbg('mark',2,2.2);for(let i=0;i<9;i++){await g.step(i===0?20:16);await g.shot('m_b'+i);}},
 async c(g){const P=press(g);await g.dbg('gates',1,6);await g.dbg('hero:lisa',3);await g.dbg('slots',3);await g.dbg('stat',0,4000);await g.dbg('go',-3,46);await g.step(120);
  await P('squad');await P('hero lisa');await g.step(20);await g.shot('m_c0');await P('sources');await g.step(6);await g.shot('m_c1');await P('back');await g.step(20);await g.shot('m_c2');
  await P('sources');await P('seek 0');await g.step(50);await g.shot('m_c3');console.log(JSON.stringify(await g.state()).slice(0,600));
  await P('squad');await P('hero grom');await P('sources');await g.step(6);await g.shot('m_c4');await P('close');await P('squad');await P('hero bulat');await P('sources');await g.step(6);await g.shot('m_c5');
  await P('close');await P('squad');await P('hero iskra');await P('sources');await g.step(6);await g.shot('m_c6');await P('seek shop');await g.step(10);await g.shot('m_c7');},
 async d(g){const P=press(g);await g.dbg('gates',1,6);await g.dbg('heard',99);await g.dbg('hero:lisa',3);await g.dbg('stat',0,1e5);for(let y=-8;y<=66;y+=11)for(const x of[-19,-6,6,19]){await g.dbg('go',x,y);await g.step(1);}
  await g.dbg('mark',2,8);await g.step(120);await g.shot('m_d0');const st=await g.state(),at=[st.x,st.y];await P('map');await g.step(20);await g.shot('m_d1');
  await g.p.evaluate(()=>game.ex.Draw());console.log('где',JSON.stringify(at));for(const[i,m]of(process.argv[3]||'').split(';').filter(Boolean).entries()){const[x,y]=m.split(',').map(Number);await g.p.evaluate(([x,y])=>game.ex.TapMap(x,y),[x,y]);await g.step(20);await g.shot('m_d'+(2+i));}},
 async e(g){await g.dbg('hero:lisa',3);await g.dbg('gates',1,6);await g.dbg('stat',0,3000);for(let i=0;i<8;i++){await g.axis(i%2?1:-1,0);await g.step(20);}await g.axis(0,0);await g.dbg('mark',1,5);let s;for(let i=0;i<120;i++){s=await g.state();if(s.tip==='Mark')break;await g.step(20);}await g.step(16);console.log('совет',s.tip);await g.shot('m_e0');},
};
const press=g=>async n=>{await g.p.evaluate(()=>game.ex.Draw());const r=await g.p.evaluate(n=>game.ex.Press(n),n);if(r===false)console.log('нет кнопки',n);await g.step(1);};
(async()=>{const g=await S.start(390,844);await T[what](g);await g.end();})().catch(e=>{console.log('FAIL',e);process.exit(1)});
