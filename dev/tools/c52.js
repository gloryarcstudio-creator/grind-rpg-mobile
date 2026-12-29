// Окно VIP и праздник нового уровня. node c52.js NAME [w|u|a]: w — страницы окна, u — покупки и новый уровень, a — всё получено.
// Переменные PORT, WEB, LG=en, W, H — как у остальных скриптов.
const S = require('./shots.js');
const name = process.argv[2] || 'c52', part = process.argv[3] || 'w';
(async () => {
  const g = await S.start(+process.env.W || 390, +process.env.H || 844);
  const press = async (n, wait = 4) => {
    await g.p.evaluate(() => game.ex.Draw());
    if (!await g.p.evaluate(n => game.ex.Press(n), n)) console.log('нет кнопки', n);
    await g.step(wait);
  };
  await g.step(130);
  await g.dbg('heard', 99);
  if (part === 'w') {
    await press('vip', 26); await g.shot(name + '_w1');
    await press('next'); await press('next'); await press('next', 2); await g.step(4); await g.shot(name + '_w2');
    await g.step(20); await g.shot(name + '_w3');
    await press('mile 4', 26); await g.shot(name + '_w4');
    await press('next'); await press('next'); await press('next', 26); await g.shot(name + '_w5');
  } else if (part === 'u') {
    await press('shop'); await press('tab 3'); await press('pay 1', 32);
    for (let i = 0; i < 4; i++) { await g.step(9); await g.shot(name + '_u' + i); }
    await g.step(50); await g.shot(name + '_u4');
    await press('vip done', 10); await press('pay 5', 130); await g.shot(name + '_u5');
    await press('vip done', 20); await g.shot(name + '_u6');
    await press('progress', 26); await g.shot(name + '_u7');
  } else {
    await g.dbg('vip', 99999); await g.step(130); await g.shot(name + '_a1');
    await press('vip done', 10); await press('vip', 26); await g.shot(name + '_a2');
    await press('vip daily', 40); await g.shot(name + '_a3');
  }
  await g.end();
})().catch(e => { console.log('FAIL', String(e.stack || e).slice(0, 600)); process.exit(1); });
