// Поражение: погасший мир и разбор боя. node c53.js КАДР ЧАСТЬ: a — по кадрам, b — босс, r — разные победители, t — башня, p — кнопки и ожидание
// Переменные PORT, WEB, LG=en, W, H — как у остальных скриптов.
const S = require('./shots.js');
const name = process.argv[2] || 'c53', part = process.argv[3] || 'a';
(async () => {
  const g = await S.start(+process.env.W || 390, +process.env.H || 844);
  const press = async (n, wait = 4) => {
    await g.p.evaluate(() => game.ex.Draw());
    const ok = await g.p.evaluate(n => game.ex.Press(n), n);
    if (!ok) console.log('нет кнопки', n);
    await g.step(wait); return ok;
  };
  const state = async () => JSON.parse(await g.p.evaluate(() => game.ex.State()));
  const rich = async () => {
    await g.dbg('gates', 9, 99); await g.dbg('slots', 5);
    for (const b of ['bear', 'golem', 'frost', 'king', 'dragon']) await g.dbg('beat:' + b);
    for (const h of ['lisa', 'grom', 'klyk', 'sever', 'zola']) await g.dbg('hero:' + h, 4);
    await g.dbg('team:lisa,grom,klyk', 3); await g.dbg('stat', 0, 3e5);
    for (let i = 0; i < 9; i++) await g.p.evaluate(() => { game.ex.Draw(); if (game.ex.Has('feast')) game.ex.Press('feast'); for (let k = 0; k < 14; k++) game.ex.Step(1 / 30); });
  };
  await g.step(130); await g.dbg('heard', 99);
  if (part === 'a') {
    await g.dbg('fall:wolf', 0.63);
    for (const [i, n] of [[0, 6], [1, 12], [2, 14], [3, 6], [4, 8], [5, 40]]) { await g.step(n); await g.shot(name + '_a' + i); }
    await press('rise', 6); await g.shot(name + '_a6'); await g.step(8); await g.shot(name + '_a7'); await g.step(30); await g.shot(name + '_a8');
  } else if (part === 'b') {
    await rich(); await g.dbg('fall:bear', 0.12); await g.step(100); await g.shot(name + '_b0');
    await press('rise', 60); await g.dbg('fall:necro', 0.71); await g.step(100); await g.shot(name + '_b1');
    await press('rise', 60); await g.dbg('titan', 2, 1); await g.dbg('fall:dragon', 0.4); await g.step(100); await g.shot(name + '_b2');
  } else if (part === 'r') {
    await rich(); await g.dbg('gems', 500);
    for (const id of (process.argv[4] || 'rider,smith,guard_wolf,gold_yeti,').split(',')) { await g.dbg('fall:' + id, 0.5); await g.step(90); await g.p.waitForTimeout(500); await g.step(2); await g.shot(name + '_r_' + (id || 'fire')); await press('rise', 50); }
  } else if (part === 't') {
    await rich(); await g.dbg('floor', 3); await g.dbg('climb'); await g.step(150);
    const boss = await g.p.evaluate(() => game.ex.State()); console.log(boss.slice(0, 80));
    await g.dbg('fall:' + (process.argv[4] || 'golem'), 0.3); await g.step(100); await g.shot(name + '_t0'); await press('rise', 40); await g.shot(name + '_t1');
  } else {
    await rich();
    for (let i = 0; i < 3; i++) {
      await g.dbg('fall:boar', 0.5); await g.step(90); await press('advice ' + i, 50); const s = await state();
      console.log('совет', i, 'окно', s.window || '-', 'здоровье', s.hp, '/', s.max, 'сцена', s.scene); await g.shot(name + '_p' + i);
      if (s.window) await press('close', 10); else await g.step(120);
    }
    await g.dbg('fall:boar', 0.5); let n = 0; while (JSON.parse(await g.p.evaluate(() => game.ex.State())).dead && n < 900) { await g.step(15); n += 15; }
    console.log('сам поднялся через', (n / 30).toFixed(1), 'с');
  }
  await g.end();
})().catch(e => { console.log('FAIL', String(e.stack || e).slice(0, 600)); process.exit(1); });
