// Из чего складывается кадр: вызовы, треугольники и вершины по видам предметов, отдельно картинка и тени.
// AT='[[x,y],…]' — свои точки. node cost.js [качество 0|1|2] [часть/частей], например четыре части разом: for i in 0 1 2 3; do PORT=879$i node cost.js 2 $i/4 & done
const S = require('./shots.js');
const STARS = process.env.STARS; // STARS=1: у всего отряда по пять звёзд
const PLACES = process.env.AT ? JSON.parse(process.env.AT) : [[-2, 6], [-9, -10], [17.2, 28], [6, 12], [2, 50], [0, 96], [8, 133], [-6, 180], [6, 190], [-5, 58], [-10.4, 113], [6, 149], [-10, 172], [0, 203], [18, 199], [-18, 194], [0, 216], [-10, 222], [21.2, 230], [-20, 243], [0, 247], 'этаж 1', 'этаж 4', 'этаж 7', 'этаж 10', 'этаж 13', 'этаж 16'];
(async () => {
  const [part, parts] = (process.argv[3] || '0/1').split('/').map(Number), g = await S.start();
  if (process.argv[2]) await g.dbg('quality', +process.argv[2]);
  await g.dbg('slots', 4);
  for (const [h, n] of [['lisa', 2], ['grom', 6], ['veresk', 5]]) await g.dbg('hero:' + h, STARS ? 40 : n);
  if (STARS) await g.dbg('hero:iskra', 40);
  await g.dbg('stat', 0, 9000); await g.dbg('gates', 5, 6);
  for (const at of PLACES.filter((_, i) => i % parts === part)) {
    if (/^этаж /.test(at)) { // площадка башни: без победы над боссом туда не пустят
      await g.dbg('down'); await g.step(40);
      for (const b of ['bear', 'golem', 'frost', 'king', 'dragon', 'necro']) await g.dbg('beat:' + b);
      await g.dbg('floor', +at.slice(5) - 1); await g.dbg('climb'); await g.step(90);
    }
    else {
      await g.dbg('go', at[0], at[1]); await g.step(30);
      for (let k = 0; k < 9 && (await g.state()).feast; k++) { await g.p.evaluate(() => game.ex.Draw()); await g.p.evaluate(() => game.ex.Press('feast')); await g.step(20); }
    }
    const r = await g.p.evaluate(() => {
      const kinds = ['предметы', 'листва', 'круги', 'земля', 'трава', 'частицы', 'сияние', 'деревья горы', 'силуэты своих', 'силуэты врагов', 'дома и камни', 'дома с тканью'], sum = {}, gl = game.gl, draw = gl.renderBufferDirect; let all = [0, 0, 0];
      gl.renderBufferDirect = function (cam, scene, geo, mat, obj) {
        const spots = geo.attributes.position.count, faces = Math.min(geo.index ? geo.index.count : spots, geo.drawRange.count) / 3;
        const key = (cam.isOrthographicCamera ? 'тень ' : 'вид ') + (obj.isSkinnedMesh ? 'бойцы' : kinds[obj.kind] ?? obj.kind), q = sum[key] ??= [0, 0, 0];
        for (const a of [q, all]) { a[0]++; a[1] += faces; a[2] += spots; }
        return draw.apply(gl, arguments);
      };
      game.ex.Draw(); gl.renderBufferDirect = draw; return Object.entries({ ВСЕГО: all, ...sum });
    });
    console.log(String(at), '| вызовы/тыс. треуг./тыс. вершин |', r.sort((a, b) => b[1][1] - a[1][1]).map(([k, v]) => `${k} ${v[0]}/${Math.round(v[1] / 1000)}/${Math.round(v[2] / 1000)}`).join(', '));
  }
  await g.end();
})().catch(e => { console.log('FAIL', e); process.exit(1); });
