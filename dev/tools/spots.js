// Где стоят вещи карты: node spots.js Rock LavaRock SnowRock … (имена из PropKind в Core/Map.cs)
const S=require('./shots.js');(async()=>{const g=await S.start(300,500,'?test');await g.step(5);for(const n of process.argv.slice(2))console.log(n,await g.p.evaluate(n=>game.ex.Where('props:'+n),n));await g.end();process.exit(0);})().catch(e=>{console.log('FAIL',e);process.exit(1)});
