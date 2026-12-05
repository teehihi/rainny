// Original procedural sound for the umbrella stand. All envelopes use the audio clock.
export function createShopAudio() {
  let context, master, rainBuffer, rain, rainGain;
  let enabled = false, scene = 'home', intensity = 0;
  const voices = new Set();
  const pitches = [392, 440, 523.25, 587.33, 659.25, 783.99, 880, 1046.5];

  function stopVoice(voice) {
    voices.delete(voice);
    voice.source.onended = null;
    voice.source.stop();
    voice.source.disconnect();
    voice.gain.disconnect();
  }

  function stopAll() {
    for (const voice of voices) stopVoice(voice);
    if (rain) {
      rain.stop();
      rain.disconnect();
      rainGain.disconnect();
      rain = null;
    }
  }

  function makeRain() {
    // Circular, filtered noise with small drops hitting the awning. Reuse one mono buffer.
    const rate = 24000, length = 2 * rate;
    const buffer = context.createBuffer(1, length, rate);
    const data = buffer.getChannelData(0);
    let smooth = 0;
    for (let i = 0; i < length; i++) {
      smooth = smooth * .84 + (Math.random() * 2 - 1) * .16;
      data[i] = smooth;
    }
    for (let n = 0; n < 36; n++) {
      const onset = Math.floor(Math.random() * length), frequency = 750 + Math.random() * 1100;
      for (let i = 0; i < 560; i++) {
        data[(onset + i) % length] += .065 * Math.sin(i * frequency * 2 * Math.PI / rate) * Math.exp(-i / 115);
      }
    }
    const seam = data[length - 1] - data[0];
    for (let i = 0; i < 64; i++) data[i] += seam * (1 - i / 64);
    return buffer;
  }

  function weather(level) {
    intensity = level;
    if (rain) rainGain.gain.setTargetAtTime(.14 + .035 * level, context.currentTime, .12);
  }

  function sync(sound, mode, gesture = false) {
    enabled = sound && !document.hidden;
    scene = mode;
    if (!context && enabled && gesture) {
      try {
        context = new (window.AudioContext || window.webkitAudioContext)();
        master = context.createGain();
        master.gain.value = .72;
        master.connect(context.destination);
      } catch { return; }
    }
    if (!context) return;
    if (!enabled || scene === 'pause' || scene === 'home') {
      stopAll();
      // The first menu gesture also unlocks audio on touch browsers.
      if (enabled && scene === 'home' && gesture) void context.resume().catch(() => {});
      else void context.suspend().catch(() => {});
      return;
    }
    void context.resume().catch(() => {});
    if (scene === 'play' && !rain) {
      rainBuffer ??= makeRain();
      rain = context.createBufferSource();
      rainGain = context.createGain();
      rainGain.gain.value = 0;
      rain.buffer = rainBuffer;
      rain.loop = true;
      rain.connect(rainGain).connect(master);
      weather(intensity);
      rain.start();
    }
    if (scene === 'results') stopAll();
  }

  function note(hz, delay, duration, gain, type = 'sine', endHz = hz) {
    if (!context || !enabled || document.hidden || (scene !== 'play' && scene !== 'results')) return;
    // At most seven notes (including scheduled notes) and one rain source.
    if (voices.size >= 7) stopVoice(voices.values().next().value);
    const source = context.createOscillator(), envelope = context.createGain();
    const start = context.currentTime + .006 + delay, end = start + duration;
    source.type = type;
    source.frequency.setValueAtTime(hz, start);
    source.frequency.exponentialRampToValueAtTime(endHz, end);
    envelope.gain.setValueAtTime(.0001, start);
    envelope.gain.exponentialRampToValueAtTime(gain, start + .009);
    envelope.gain.exponentialRampToValueAtTime(.0001, end);
    source.connect(envelope).connect(master);
    const voice = {source, gain: envelope};
    voices.add(voice);
    source.onended = () => {
      voices.delete(voice);
      source.disconnect();
      envelope.disconnect();
    };
    source.start(start);
    source.stop(end + .004);
  }

  function serve(combo, bus) {
    const hz = pitches[Math.min(combo - 1, pitches.length - 1)];
    note(hz, 0, .19, .23, 'triangle');
    note(hz * 2, .018, .105, .055);
    if (bus) bell();
  }
  function bell() {
    note(659.25, 0, .22, .16);
    note(987.77, .115, .25, .13, 'triangle');
  }
  function wrong() {
    note(196, 0, .10, .23, 'triangle', 135);
    note(147, .09, .14, .15, 'triangle', 110);
  }
  function close(won) {
    const tune = won ? [392, 523.25, 659.25, 587.33, 783.99] : [440, 392, 329.63, 293.66, 261.63];
    const beats = [0, .135, .275, .51, .70];
    tune.forEach((hz, i) => note(hz, beats[i], i === 4 ? .55 : .22, .19, 'triangle'));
    note(won ? 261.63 : 196, .70, .6, .12);
  }
  return {sync, weather, serve, bell, wrong, close,
    open: () => note(523.25, 0, .21, .18, 'triangle'),
    miss: () => note(294, 0, .20, .13, 'sine', 196)};
}
