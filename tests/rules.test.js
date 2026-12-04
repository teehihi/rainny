import { test } from 'node:test';
import assert from 'node:assert/strict';
import {createRush, DAY, rainAt, nextGoal, QUICK_MS, QUICK_TIP, HANDOFF_MS, LAST_BUS, BUS_BONUS} from '../dist/rules.js';

const serve = (game) => {
  const result = game.deliver(game.s.queue[0].color);
  game.step(200);
  return result;
};
test('reproducible opening, 3 visible customers and no wisteria in drizzle', () => {
  const a = createRush(123), b = createRush(123);
  assert.deepEqual(a.s.queue, b.s.queue);
  assert.equal(a.s.queue.length, 3);
  for(let i=0;i<12;i++) {
    assert.ok(a.s.queue.every(c=>c.color<3));
    assert.equal(new Set(a.s.queue.map(c=>c.design)).size,3);
    serve(a);
  }
});
test('serving never duplicates a customer and rewarded combos cap at x3', () => {
  const g=createRush(92);
  const first=g.s.queue[0].id;
  const results=Array.from({length:12},()=>serve(g));
  assert.equal(g.s.served,12);
  assert.equal(g.s.bestCombo,12);
  assert.equal(results[0].multiplier,1);
  assert.equal(results[3].multiplier,2);
  assert.equal(results[7].multiplier,3);
  assert.equal(results[11].multiplier,3);
  assert.equal(results[5].golden,true);
  assert.equal(results[5].points,775);
  assert.ok(g.s.queue.every(c=>c.id>first));
});
test('wrong umbrellas reset combo, cost points and block key spam', () => {
  const g=createRush(456);
  serve(g);serve(g);
  const color=g.s.queue[0].color;
  assert.deepEqual(g.deliver((color+1)%4),{type:'wrong'});
  assert.equal(g.s.points,210);
  assert.equal(g.s.combo,0);
  assert.equal(g.s.queue[0].age,1400);
  assert.equal(g.deliver(color),null);
  g.step(460);
  assert.equal(g.deliver(color).type,'serve');
  assert.equal(g.deliver(g.s.queue[0].color),null);
});
test('only first customer loses patience; running out resets a combo', () => {
  const g=createRush(55);
  serve(g);
  const limit=g.s.queue[0].limit;
  const next=g.s.queue[1].id;
  assert.equal(g.step(limit-201),null);
  assert.equal(g.s.queue[1].age,0);
  assert.equal(g.step(1)?.missed,1);
  assert.equal(g.s.queue[0].id,next);
  assert.equal(g.s.combo,0);
  assert.equal(g.s.missed,1);
});
test('weather stages unlock new color and tighten patience', () => {
  const g=createRush(33);
  assert.deepEqual([0,17999,18000,38999,39000].map(rainAt),[0,0,1,1,2]);
  g.step(39000);
  for(let i=0;i<3;i++) serve(g);
  assert.ok(g.s.queue.every(c=>c.limit===3200));
  let seen=false;
  for(let i=0;i<40;i++) {seen||=g.s.queue[0].color===3;serve(g);}
  assert.ok(seen);
});
test('shift ends at exactly 60 seconds and does not accept more input', () => {
  const g=createRush(5);
  assert.equal(g.step(NaN),null);
  g.step(95000);
  assert.equal(g.s.time,DAY);
  const end=structuredClone(g.s);
  assert.equal(g.deliver(g.s.queue[0].color),null);
  assert.equal(g.step(16),null);
  assert.deepEqual(g.s,end);
});

test('three consecutive handoffs keep both queued tickets in order', () => {
  const rush=createRush(17);
  for(let id=0;id<4;id++){
    const [first,second,third]=rush.s.queue;
    assert.equal(first.id,id);
    serve(rush);
    assert.equal(rush.s.queue[0],second);
    assert.equal(rush.s.queue[1],third);
    assert.equal(rush.s.queue[2].id,id+3);
  }
});

test('handoff rejects every umbrella until the next ticket settles', () => {
  const rush=createRush(8);
  rush.deliver(rush.s.queue[0].color);
  rush.step(HANDOFF_MS-1);
  assert.equal(rush.deliver(rush.s.queue[0].color),null);
  rush.step(1);
  assert.equal(rush.deliver(rush.s.queue[0].color).type,'serve');
});

test('a later request cannot jump the line', () => {
  const rush=createRush(17);
  const ids=rush.s.queue.map(p=>p.id);
  const later= rush.s.queue.find(p=>p.color!==rush.s.queue[0].color);
  assert.ok(later);
  assert.equal(rush.deliver(later.color).type,'wrong');
  assert.deepEqual(rush.s.queue.map(p=>p.id),ids);
});

test('tips reward a fast follow-up and include the exact threshold', () => {
  for(const [wait,expected] of [[QUICK_MS,QUICK_TIP],[QUICK_MS+1,0]]){
    const rush=createRush(17);
    assert.equal(rush.deliver(rush.s.queue[0].color).tip,0);
    rush.step(wait);
    assert.equal(rush.deliver(rush.s.queue[0].color).tip,expected);
  }
});

test('every three last-bus deliveries pay once, preserving seats across mistakes and misses', () => {
  const rush=createRush(41);
  rush.step(LAST_BUS);
  rush.step(HANDOFF_MS);
  assert.equal(serve(rush).busBonus,0);
  rush.deliver((rush.s.queue[0].color+1)%4);
  rush.step(rush.s.queue[0].limit-rush.s.queue[0].age+HANDOFF_MS);
  assert.equal(rush.s.seats,1);
  assert.equal(serve(rush).busBonus,0);
  assert.equal(serve(rush).busBonus,BUS_BONUS);
  assert.equal(rush.s.buses,1);
  assert.equal(rush.s.seats,0);
  assert.equal(serve(rush).busBonus,0);
});

test('first shift and replay target the next reachable hundred above the record', () => {
  assert.deepEqual([0,300,1699,1700,12195,12200].map(nextGoal),[1700,1700,1700,1800,12200,12300]);
});
