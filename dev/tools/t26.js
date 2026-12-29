// Смена качества на ходу и особые бойцы. node t26.js a|b|c
const S = require('./shots.js');
(async () => {
  const part = process.argv[2] || 'a', g = await S.start();
  const calm = async () => { for (let k = 0; k < 9 && (await g.state()).feast; k++) { await g.p.evaluate(() => game.ex.Draw()); await g.p.evaluate(() => game.ex.Press('feast')); await g.step(20); } };
  const where = id => g.p.evaluate(id => game.ex.Where(id), id).then(JSON.parse);
  const press = async n => { await g.p.evaluate(() => game.ex.Draw()); const r = await g.p.evaluate(n => game.ex.Press(n), n); if (r === false) console.log('нет кнопки', n); await g.step(20); };
  await g.dbg('slots', 4); for (const [h, n] of [['lisa', 2], ['zola', 3], ['vikhr', 3]]) await g.dbg('hero:' + h, n);
  await g.dbg('gates', 4, 24); await g.dbg('heard', 99); await g.dbg('stat', 0, 1e7); await g.dbg('stat', 1, 1);
  if (part === 'a') {
    for (const w of ['icicle', 'icecrown', 'slab']) await g.dbg('gear:' + w, 3);
    await g.dbg('mark', 0, 4); await g.step(20); await calm(); await g.dbg('go', 6, 12); await g.step(30); await calm();
    for (const [i, q] of [[0, 2], [1, 0], [2, 1], [3, 2]]) { await g.dbg('quality', q); await g.step(3); await g.shot('ta' + i); }
    await g.dbg('quality', 0); await press('squad'); await g.step(30); await g.shot('ta4'); await g.dbg('quality', 2); await g.step(20); await g.shot('ta5');
  }
  if (part === 'b' || part === 'c') {
    await g.dbg('quality', part === 'b' ? 2 : 0);
    for (const id of ['bear', 'golem', 'frost', 'king', 'dragon', 'necro']) {
      const p = await where(id); await g.dbg('go', p.x + .3, p.y - 3.2); await g.step(10);
      for (let i = 0; i < 160 && (await g.state()).scene; i++) await g.step(1);
      await g.step(25); await calm(); await g.shot('t' + part + '_' + id);
    }
  }
  await g.end();
})().catch(e => { console.log('FAIL', String(e.stack || e).slice(0, 900)); process.exit(1); });
