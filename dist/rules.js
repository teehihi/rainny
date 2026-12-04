/** Deterministic, UI-independent 60-second game. Durations in milliseconds. */
export const DAY = 60000;
export const HANDOFF_MS = 200;
export const QUICK_MS = 1400;
export const QUICK_TIP = 25;
export const COMBO_STEP = 3;
export const LAST_BUS = 39000;
export const SEATS = 3;
export const BUS_BONUS = 300;
const patience = [6600, 4600, 3200];

export function nextGoal(best) {
  return Math.max(1700, (Math.floor(best / 100) + 1) * 100);
}

export function multiplierFor(combo) {
  return Math.min(3, 1 + Math.floor(combo / COMBO_STEP));
}

export function rainAt(time) {
  return time >= LAST_BUS ? 2 : time >= 18000 ? 1 : 0;
}

export function createRush(seed = Math.floor(Math.random() * 0xffffffff)) {
  let randomState = seed >>> 0, id = 0, nextInput = 0, introducedLilac = false;
  const s = {
    time: 0, points: 0, served: 0, missed: 0, errors: 0, combo: 0, bestCombo: 0, seats: 0, buses: 0, lastBusAt: -Infinity, queue: [],
  };
  function next() {
    randomState = (Math.imul(randomState, 1664525) + 1013904223) >>> 0;
    return randomState / 4294967296;
  }
  function customer() {
    const stage = rainAt(s.time), previous = s.queue.at(-1)?.color;
    let color = Math.floor(next() * (stage === 0 ? 3 : 4));
    if (color === previous && next() < .65) color = (color + 1) % (stage === 0 ? 3 : 4);
    if (stage > 0 && !introducedLilac) {
      color = 3;
      introducedLilac = true;
    }
    let design = Math.floor(next() * 7);
    // Keep the queued patrons visually distinct without consuming extra RNG or changing requests.
    while (s.queue.some(p => p.design === design)) design = (design + 1) % 7;
    const golden = id > 2 && id % 7 === 5;
    return { id: id++, color, design, golden, limit: patience[stage], age: 0 };
  }
  for (let i = 0; i < 3; i++) s.queue.push(customer());

  /** Only the front customer loses patience. A replacement completes at the tail. */
  function consume() {
    s.queue.shift();
    s.queue[0].limit = patience[rainAt(s.time)];
    nextInput = Math.max(nextInput, s.time + HANDOFF_MS);
    s.queue.push(customer());
  }
  function step(dt) {
    if (!Number.isFinite(dt) || dt <= 0 || s.time >= DAY) return null;
    let advance = Math.min(dt, DAY - s.time), missed = 0;
    while (advance > 0) {
      const front = s.queue[0], part = Math.min(advance, front.limit - front.age);
      s.time += part;
      front.age += part;
      advance -= part;
      if (front.age >= front.limit) {
        s.combo = 0;
        s.missed++;
        missed++;
        consume();
      }
    }
    return missed ? { type: 'miss', missed } : null;
  }
  function canDeliver() {
    return s.time < DAY && s.time >= nextInput;
  }
  function deliver(color) {
    if (!canDeliver()) return null;
    const front = s.queue[0];
    if (front.color !== color) {
      nextInput = s.time + 460;
      s.combo = 0;
      s.errors++;
      s.points = Math.max(0, s.points - 15);
      front.age = Math.min(front.limit - 1, front.age + 1200);
      return { type: 'wrong' };
    }
    s.served++;
    s.combo++;
    s.bestCombo = Math.max(s.bestCombo, s.combo);
    const multiplier = multiplierFor(s.combo);
    const tip = s.combo > 1 && front.age <= QUICK_MS ? QUICK_TIP : 0;
    let busBonus = 0;
    if (s.time >= LAST_BUS) {
      s.seats++;
      if (s.seats === SEATS) {
        busBonus = BUS_BONUS;
        s.seats = 0;
        s.buses++;
        s.lastBusAt = s.time;
      }
    }
    const points = (front.golden ? 250 : 100) * multiplier + tip + busBonus;
    s.points += points;
    consume();
    return { type: 'serve', points, multiplier, tip, busBonus, golden: front.golden };
  }
  return { s, step, canDeliver, deliver };
}
