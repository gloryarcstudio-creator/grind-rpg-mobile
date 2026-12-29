// Силуэты за деревьями, скалами и домами. node c51.js КАДР МЕСТА [качество 0..2]: места через запятую из списка ниже, на каждое один снимок
const S = require('./shots.js');
const PLACES = { house0: [4.6, 17.3], pine0: [6.3, 23.4], house1: [1.4, 47], rock1: [-5.6, 77.6], shed2: [7.2, 92.8], pine2: [5.8, 112.6], pillar3: [3.2, 133.6], rock3: [8.6, 160.8], house4: [-4.2, 184.8], basalt4: [6, 210], house5: [-3.6, 225.2], yew5: [4.2, 233.6],
  statue: [-1.8, 12.6], gate: [0, 81.2] };
(async () => {
  const name = process.argv[2] || 'c51', g = await S.start();
  if (process.argv[4]) await g.dbg('quality', +process.argv[4]);
  await g.step(20); await g.dbg('heard', 99); await g.dbg('gates', 9, 99);
  for (const b of ['bear', 'golem', 'frost', 'king', 'dragon', 'necro']) await g.dbg('beat:' + b);
  for (let i = 0; i < 7; i++) await g.dbg('hearth', i);
  await g.dbg('stat', 0, 3e5); await g.dbg('slots', 5);
  const team = ['grom', 'lisa', 'veresk', 'klyk'];
  for (const h of team) await g.dbg('hero:' + h, 6);
  await g.dbg('team:' + team.join(','), 6); await g.dbg('pet:fawn');
  const close = () => g.p.evaluate(() => { for (let i = 0; i < 9; i++) { game.ex.Draw(); if (game.ex.Has('feast')) game.ex.Press('feast'); for (let k = 0; k < 10; k++) game.ex.Step(1 / 30); } });
  await close();
  for (const key of (process.argv[3] || Object.keys(PLACES).join(',')).split(',')) {
    const at = PLACES[key]; await g.dbg('go', at[0], at[1]); if (process.env.STOUT) await g.dbg('stout', 9e6, 20); await g.step(+process.env.WAIT || 45); await g.shot(name + '_' + key);
  }
  await g.end();
})().catch(e => { console.log('FAIL', String(e.stack || e).slice(0, 600)); process.exit(1); });
