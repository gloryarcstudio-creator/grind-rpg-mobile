// Одни и те же сцены при трёх ступенях качества. node c26.js ИМЯ [2|1|0] ; старую сборку показывает WEB=папка
const S = require('./shots.js');
(async () => {
  const g = await S.start(), name = process.argv[2] || 'c26', q = +(process.argv[3] || 2);
  await g.dbg('quality', q);
  for (const [h, n] of [['lisa', 2], ['grom', 6], ['bulat', 3]]) { await g.dbg('slots', 4); await g.dbg('hero:' + h, n); }
  for (const w of ['cleaver', 'wyrmhelm', 'mirror']) await g.dbg('gear:' + w, 3);
  await g.dbg('stat', 0, 9000); await g.dbg('stat', 1, 1); await g.dbg('gates', 4, 6);
  for (const [i, x, y] of [[0, -2, 5], [1, 2, 50], [2, 8, 133], [3, 6, 190], [4, 18, 197], [5, -9, 100]]) {
    await g.dbg('go', x, y); await g.step(30);
    for (let k = 0; k < 9 && (await g.state()).feast; k++) { await g.p.evaluate(() => game.ex.Draw()); await g.p.evaluate(() => game.ex.Press('feast')); await g.step(20); }
    await g.step(20); await g.shot(name + i);
  }
  await g.end();
})().catch(e => { console.log('FAIL', e); process.exit(1); });
