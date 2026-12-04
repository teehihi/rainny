import assert from 'node:assert/strict';
import {test} from 'node:test';
import {createRush} from '../dist/rules.js';
import {shifts,shiftPassed,completedCount} from '../dist/shifts.js';

for(const level of shifts){
  test('ca '+level.id+' can be cleared at a repeatable human input cadence and lost on timeout',()=>{
    const idle=createRush(level.seed,level);
    idle.step(level.duration+2000);
    assert.equal(idle.s.time,level.duration);
    assert.equal(idle.canDeliver(),false);
    assert.equal(shiftPassed(level,idle.s),false);
    const game=createRush(level.seed,level);
    const pace=level.metric==='tips'?1250:level.id===10?1550:1700;
    for(let tick=0;tick<level.duration;tick+=pace){
      game.step(pace);
      const [head,next,tail]=game.s.queue;
      for(const patron of game.s.queue)assert.ok(patron.color>=0 && patron.color<level.colors);
      if(game.canDeliver()){
        assert.equal(game.deliver(head.color).type,'serve');
        assert.equal(game.s.queue[0],next);
        assert.equal(game.s.queue[1],tail);
      }
      if(shiftPassed(level,game.s))break;
    }
    assert.equal(shiftPassed(level,game.s),true);
    assert.equal(game.canDeliver(),false);
    assert.ok(game.s.time<level.duration);
  });
}
test('two bus windows need a filled vehicle in each, without carrying partial seats',()=>{
  const level=shifts[8],game=createRush(level.seed,level);
  function serve(){game.step(500);game.deliver(game.s.queue[0].color);}
  for(let i=0;i<10;i++)serve();
  assert.equal(game.s.buses,3);assert.equal(game.s.busWaves,1);assert.equal(game.s.seats,1);
  game.step(13000-game.s.time);assert.equal(game.s.seats,0);
  game.step(32000-game.s.time);for(let i=0;i<3;i++)serve();
  assert.equal(shiftPassed(level,game.s),true);
});
test('finale requires all riders and buses; local progress tolerates older or invalid values',()=>{
  assert.equal(shiftPassed(shifts[9],{served:23,buses:4}),false);
  assert.equal(shiftPassed(shifts[9],{served:24,buses:3}),false);
  assert.equal(shiftPassed(shifts[9],{served:24,buses:4}),true);
  assert.deepEqual([null,'3','bad','-1','2.5','11','10'].map(completedCount),[0,3,0,0,0,0,10]);
});
