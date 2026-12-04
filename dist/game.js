import { DAY, COMBO_STEP, QUICK_TIP, LAST_BUS, SEATS, BUS_BONUS, nextGoal, createRush, multiplierFor, rainAt } from './rules.js';
import { tone, symbols, umbrella, portrait } from './art.js';

const strings = {
 vi: {
  intro:'Một phút che mưa cho cả xóm.', area:'TIỆM Ô  •  SÀI GÒN', street:'HIÊN NHÀ CUỐI HẺM', edition:'BẢN MƯA BÓNG MÂY',
  rain:['Mưa lất phất','Mưa rào','Mưa nặng hạt'], counter:'Quầy ô Hẻm 17', help:'Chạm ô khớp phiếu đầu hàng.', now:'Giao', goal:'Mốc', met:'Đạt mốc', bus:'Chuyến cuối', soon:'Xe cuối sắp tới', mid:'Ô mơ vào hàng', seatHelp:n=>n===1?'Thêm 1 khách là đủ chuyến · +300':'Còn '+n+' khách để đủ chuyến · +300', paid:'Đủ chuyến!', stamp:'ĐÃ GIAO', receipt:'Phiếu cuối ca', record:'Kỷ lục mới', trips:'Chuyến đủ khách',
  fast:'Giao nhanh', tier:(n,m)=>`Còn ${n} lượt đúng để đạt ×${m}`, quick:`Giao nhanh được ${QUICK_TIP} điểm`, short:n=>`Còn ${n} điểm để chạm mốc ca này.`, cleared:n=>`Đã vượt mốc ${n} điểm.`, matched:'Vừa đủ điểm chạm mốc!', chase:n=>`Chơi lại · Mốc ${n}`,
  start:'Mở hàng', footer:'Một góc phố Sài Gòn · game một phút', best:'Kỷ lục', score:'ĐIỂM', series:'liên tiếp', paused:'Tạm dừng',
  pauseDetail:'Mưa vẫn rơi, nhưng khách sẽ đợi bạn.', resume:'Chơi tiếp', close:'Hết ca!', closeDetail:'Cảm ơn bạn đã che mưa cho cả xóm.',
  shifts:'TỔNG KẾT · 60 GIÂY', scoreResult:'Điểm', served:'Khách đã giúp', combo:'Chuỗi dài nhất', again:'Mở ca mới', wrong:'Nhầm ô rồi! −15', missed:'Khách đã rời hàng',
  flash:'Khách đặc biệt', customer:'Khách cần ô', gold:'×2,5 ĐIỂM', colors:['Ô dâu','Ô mật','Ô ngọc','Ô mơ'], shapes:['tròn','kim cương','sọc','sao'],
  soundOn:'Tắt âm thanh', soundOff:'Bật âm thanh', newBest:'KỶ LỤC MỚI', pause:'Tạm dừng',
 },
 en: {
  intro:'One minute to keep the neighborhood dry.', area:'UMBRELLA SHOP  •  SAIGON', street:'THE LAST AWNING IN THE ALLEY', edition:'SUN SHOWER EDITION',
  rain:['Light drizzle','Rain shower','Downpour'], counter:'Alley 17 Umbrellas', help:'Tap the umbrella on the first ticket.', now:'Serve', goal:'Target', met:'Target met', bus:'Last bus', soon:'Last bus arriving', mid:'Lilac joins the line', seatHelp:n=>n===1?'One more rider for the +300 bus bonus':n+' more riders for the +300 bus bonus', paid:'Bus full!', stamp:'SERVED', receipt:'Shift receipt', record:'New record', trips:'Full buses',
  fast:'Quick tip', tier:(n,m)=>`${n} more to reach ×${m}`, quick:`Quick service earns ${QUICK_TIP} extra points`, short:n=>`${n} points short of this shift’s target.`, cleared:n=>`Beat the target by ${n} points.`, matched:'Right on target!', chase:n=>`Play again · Target ${n}`,
  start:'Open shop', footer:'A little corner of Saigon · a one-minute game', best:'Best', score:'SCORE', series:'in a row', paused:'Paused',
  pauseDetail:'It’s still raining, but your customers can wait.', resume:'Keep playing', close:'Shop’s closed!', closeDetail:'Thanks for keeping the neighborhood dry.',
  shifts:'SHIFT SUMMARY · 60 SECONDS', scoreResult:'Score', served:'People helped', combo:'Best streak', again:'Play again', wrong:'Wrong umbrella! −15', missed:'A customer left',
  flash:'Special customer', customer:'Umbrella request', gold:'×2.5 SCORE', colors:['Berry','Honey','Jade','Lilac'], shapes:['circle','diamond','stripes','star'],
  soundOn:'Mute sound', soundOff:'Unmute sound', newBest:'NEW HIGH SCORE', pause:'Pause',
 },
};
const media = matchMedia('(prefers-reduced-motion: reduce)');
const state = {
  lang: read('mua-lang', 'vi') === 'en' ? 'en' : 'vi',
  sound: read('mua-sound', '0') === '1',
  best: Math.max(0, Number(read('mua-best', '0')) || 0),
  mode: 'home', game: null, newBest: false, goal: 1700, seed: Math.floor(Math.random() * 0xffffffff),
};
const $ = (key) => document.getElementById(key);
const t = () => strings[state.lang];
const fmt = value => value.toLocaleString(state.lang);
let audio, queueKey = '', nextFlashFrame = 0, lastFrame = 0, lastHud = {};
function read(key, fallback) { try { return localStorage.getItem(key) ?? fallback; } catch { return fallback; } }
function save(key, value) { try { localStorage.setItem(key, value); } catch { /* Storage can be disabled. */ } }
function set(id, value) { const node = $(id); if(node.textContent !== String(value)) node.textContent = String(value); }
function drawWords() {
  const l=t(); document.documentElement.lang=state.lang;
  set('area',l.area); set('scene-sub',l.intro); set('counter-title',l.counter);
  set('instructions',l.help); set('start',l.start); set('score-label',l.score);
  set('lang',state.lang==='vi'?'EN':'VI');
  document.querySelector('.switches').setAttribute('aria-label',state.lang==='vi'?'Điều khiển trò chơi':'Game controls');document.querySelector('.shop').setAttribute('aria-label',state.lang==='vi'?'Quầy ô':'Umbrella counter');
  $('stage').setAttribute('aria-label',state.lang==='vi'?'Phố Sài Gòn dưới mưa':'The Saigon alley in the rain');
  $('lang').setAttribute('aria-label',state.lang==='vi'?'English':'Tiếng Việt');
  $('pause').setAttribute('aria-label',l.pause);
  $('sound').setAttribute('aria-label',state.sound?l.soundOn:l.soundOff);
  $('sound').title=state.sound?l.soundOn:l.soundOff;
  $('sound').setAttribute('aria-pressed',String(state.sound));
  $('sound').innerHTML=`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9h4l4-4v14l-4-4H4z"/>${state.sound?'<path d="M16 8q5 4 0 8m2-11q7 7 0 14"/>':'<path d="m16 9 5 6m0-6-5 6"/>'}</svg>`;
  set('best',`${l.best}: ${state.best.toLocaleString(state.lang)}`);
  $('tray').innerHTML=l.colors.map((name,i)=>`<button type="button" class="pick" data-color="${i}" style="--tone:${tone[i]}" ${state.mode!=='play'?'disabled':''} aria-label="${name}, ${l.shapes[i]}, ${i+1}">${umbrella(i)}<b>${name}</b><span class="match-mark" aria-hidden="true">${symbols[i]}</span><kbd>${i+1}</kbd></button>`).join('');
  lastHud={}; queueKey='';
  updateHUD();
}
function drawQueue() {
  const queue=state.game.s.queue;
  const key=queue.map(p=>p.id).join(',');
  if(key===queueKey) return;
  queueKey=key;
  const people=$('people'), existing=new Map([...people.children].map(n=>[Number(n.dataset.id),n]));
  for(const [i,p] of queue.entries()){
    let node=existing.get(p.id);
    const stepped = node && Number(node.dataset.slot) !== i;
    if (!node) {
      node = document.createElement('div');
      node.setAttribute('role','img');
      node.className='customer';
      node.dataset.id=String(p.id);
      people.appendChild(node);
    }
    existing.delete(p.id);
    node.dataset.slot=String(i);
    node.dataset.active=String(i===0);
    node.dataset.color=String(p.color);
    node.style.setProperty('--tone',tone[p.color]);
    const serial=String(p.id+1).padStart(2,'0');
    node.setAttribute('aria-label',`${i===0 ? t().now : t().customer} ${serial} · ${t().colors[p.color]}, ${t().shapes[p.color]}${p.golden?' · '+t().gold:''}`);
    if(node.dataset.draw!==state.lang){
      node.innerHTML=`<span class="bubble">${umbrella(p.color)}<span class="request-glyph" aria-hidden="true">${symbols[p.color]}</span>${p.golden?`<span class="bonus">${t().gold}</span>`:''}</span>${portrait(p)}<span class="patience" aria-hidden="true"><i></i></span>`;
      node.dataset.draw=state.lang;
    }
    node.querySelector('.bubble').dataset.stamp=i===0 ? t().now+' '+serial : serial;
    if(stepped && !media.matches) node.querySelector('.figure').animate(
      [{translate:'24% -2px'},{translate:'0 0'}],{duration:165,easing:'cubic-bezier(.2,.75,.35,1)'});
  }
  for(const node of existing.values()) node.remove();
}
function updateHUD() {
  if(!state.game) { set('weather',t().rain[0]); return; }
  const s=state.game.s, sec=Math.ceil((DAY-s.time)/1000), rain=rainAt(s.time);
  if(lastHud.sec!==sec) {set('clock',String(sec).padStart(2,'0'));$('clock').closest('.timer').classList.toggle('urgency',sec<=10);}
  const ready = state.mode==='play' && state.game.canDeliver();
  if(lastHud.ready!==ready) for(const button of $('tray').children) button.setAttribute('aria-disabled',String(!ready));
  if(lastHud.score!==s.points){
    set('score',String(s.points).padStart(3,'0'));
    set('goal',`${s.points>=state.goal ? '✓ '+t().met : t().goal} ${fmt(state.goal)}`);
  }
  if(lastHud.combo!==s.combo || lastHud.rain!==rain){
    const m=multiplierFor(s.combo);
    set('combo',s.combo>=2?`Combo ${s.combo} · ×${m}`:'');
    const help=m<3?t().tier(COMBO_STEP*m-s.combo,m+1):t().quick;
    if(rain<2)set('instructions',s.combo?help:t().help);
  }
  const arriving=s.time>=LAST_BUS-3000 && rain<2;
  if(lastHud.rain!==rain || lastHud.arriving!==arriving){
    set('weather',arriving?t().soon:t().rain[rain]);
    $('weather').hidden=rain===2;
    $('bus-ticket').hidden=rain!==2;
    $('stage').dataset.rain=String(rain);
  }
  const paid=s.seats===0 && s.time-s.lastBusAt<850;
  if(rain===2 && (lastHud.seats!==s.seats || lastHud.rain!==rain || lastHud.paid!==paid)){
    const ticket=$('bus-ticket'), punches=paid?SEATS:s.seats;
    set('bus-name',t().bus);
    set('instructions',paid?t().help:t().seatHelp(SEATS-s.seats));
    ticket.classList.toggle('paid',paid);
    [...ticket.querySelectorAll('i')].forEach((dot,i)=>dot.classList.toggle('full',i<punches));
    ticket.setAttribute('aria-label',`${t().bus} · ${punches}/${SEATS} · +${BUS_BONUS}`);
  }
  $('timer-fill').style.transform=`scaleX(${1-s.time/DAY})`;
  drawQueue();
  const front=$('people').firstElementChild, remaining=1-s.queue[0].age/s.queue[0].limit;
  front.querySelector('.patience i').style.transform=`scaleX(${remaining})`;
  front.dataset.low=String(remaining<.3);
  lastHud={sec,score:s.points,combo:s.combo,rain,ready,arriving,paid,seats:s.seats};
}
function unlock(){
  if(!state.sound) return;
  try {audio ??= new AudioContext(); if(audio.state==='suspended') void audio.resume().catch(()=>{});} catch { /* Optional. */ }
}
function chirp(notes, spacing=.075) {
  if(!state.sound || !audio || audio.state!=='running') return;
  for(let i=0;i<notes.length;i++){
    const oscillator=audio.createOscillator(), filter=audio.createGain(), time=audio.currentTime+.009+i*spacing;
    oscillator.type='sine';oscillator.frequency.value=notes[i];filter.gain.setValueAtTime(.001,time);
    filter.gain.exponentialRampToValueAtTime(.14,time+.012);filter.gain.exponentialRampToValueAtTime(.001,time+.18);
    oscillator.connect(filter).connect(audio.destination);oscillator.start(time);oscillator.stop(time+.19);
  }
}
function toast(text) {const el=$('notice');set('notice',text);el.classList.remove('pop'); cancelAnimationFrame(nextFlashFrame);nextFlashFrame=requestAnimationFrame(()=>el.classList.add('pop'));clearTimeout(el.hideTimer);el.hideTimer=setTimeout(()=>el.classList.remove('pop'),1100);}
function start() {
  unlock(); state.game=createRush(state.seed); state.goal=nextGoal(state.best);
  cancelAnimationFrame(nextFlashFrame);clearTimeout($('notice').hideTimer);
  $('notice').classList.remove('pop');set('notice','');state.newBest=false;queueKey='';lastHud={};lastFrame=0;
  $('people').replaceChildren();mode('play');if(document.activeElement!==$('start')) $('pause').focus({preventScroll:true}); chirp([392,523,659]);
}
function mode(name) {
  pressed.clear();
  cancelAnimationFrame(frameHandle);lastFrame=0;
  if(name==='play')frameHandle=requestAnimationFrame(frame);
  $('goal').hidden=name==='home';
  state.mode=name;$('stage').dataset.mode=name;$('pause').hidden=name==='home';
  $('stage').classList.toggle('playing',name!=='home');
  $('meters').hidden=name==='home';$('people').hidden=name==='home';$('start').hidden=name!=='home';
  $('tray').querySelectorAll('button').forEach(x=>x.disabled=name!=='play');
  $('overlay').hidden=!['pause','results'].includes(name);
  $('meters').inert=!['home','play'].includes(name);
  if(name==='pause'||name==='results') overlay(true);
  else $('overlay').replaceChildren();
  updateHUD();
}
function overlay(focus) {
  const l=t(), s=state.game.s, done=state.mode==='results';
  if(done){
    const diff=s.points-state.goal;
    const detail=diff<0?l.short(fmt(-diff)):diff?l.cleared(fmt(diff)):l.matched;
    const stats=[[l.served,s.served],[l.combo,s.bestCombo],[l.trips+(s.buses?' (+'+fmt(s.buses*BUS_BONUS)+')':''),s.buses]];
    $('overlay').innerHTML=`<div class="modal receipt" role="dialog" aria-modal="true" aria-labelledby="modal-title">
      <header><strong>HẺM 17</strong><small>${l.shifts}</small></header><h2 id="modal-title">${l.receipt}</h2>
      <div class="receipt-total"><b data-stat="points">${fmt(s.points)}</b><span>${l.scoreResult}</span></div>
      <dl>${stats.map(([k,v])=>`<div><dt>${k}</dt><dd>${v}</dd></div>`).join('')}</dl>
      <p><strong class="receipt-stamp">${state.newBest?l.record:l.goal+' '+fmt(state.goal)}</strong><br>${detail}</p>
      <button type="button" id="modal-main" class="start">${l.chase(fmt(nextGoal(state.best)))}</button></div>`;
  }else{
    $('overlay').innerHTML=`<div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><small>${l.area}</small><h2 id="modal-title">${l.paused}</h2><p>${l.pauseDetail}</p><button type="button" id="modal-main" class="start">${l.resume}</button></div>`;
  }
  $('modal-main').addEventListener('click',done?start:pause);
  if(focus) $('modal-main').focus({preventScroll:true});
}
function pause() {
  if(state.mode==='play') mode('pause');
  else if(state.mode==='pause') {lastFrame=0;mode('play');$('pause').focus({preventScroll:true});}
}
function finish() {
  if(state.game.s.points>state.best) {state.best=state.game.s.points;state.newBest=true;save('mua-best',state.best);}
  set('best',`${t().best}: ${state.best.toLocaleString(state.lang)}`);
  mode('results');chirp([392,523,659,784],.11);
}
function pick(i) {
  if(state.mode!=='play') return;
  unlock();
  const result=state.game.deliver(i);
  if(!result) return;
  const element=$('tray').querySelector(`[data-color="${i}"]`);
  element.classList.remove('wrong','hit'); requestAnimationFrame(()=>{
    element.classList.add(result.type==='serve'?'hit':'wrong');
    clearTimeout(element.anim);element.anim=setTimeout(()=>element.classList.remove('wrong','hit'),240);
  });
  if(result.type==='wrong'){toast(t().wrong);chirp([170,127],.045);}
  else {
    const milestone=state.game.s.combo===COMBO_STEP || state.game.s.combo===2*COMBO_STEP;
    const note=milestone?`×${result.multiplier}!`:result.tip?t().fast:'';
    toast(result.busBonus ? `${t().paid} +${result.busBonus}` : `+${result.points}${note?' · '+note:''}${result.golden?' ✦':''}`);
    chirp(result.busBonus?[523,659,784,1047]:milestone||result.golden?[523,659,880]:[125,470+i*45],.046);
  }
  if(result.type==='serve' && !media.matches){
    const stage=$('stage'), active=$('people').querySelector('.customer[data-active=true]');
    if(active){
      const rect=active.getBoundingClientRect(), frame=stage.getBoundingClientRect(), guest=document.createElement('div');
      guest.className='departing';guest.style.left=(rect.x-frame.x)+'px';guest.style.top=(rect.y-frame.y)+'px';guest.style.width=rect.width+'px';guest.style.height=rect.height+'px';
      const fig=active.querySelector('.figure').cloneNode(false), canopy=new Image();canopy.className='depart-canopy';canopy.src='./assets/v5-umbrella-'+i+'.webp';
      const stamp=document.createElement('span');stamp.className='ink-stamp';stamp.textContent=t().stamp;
      guest.append(fig,canopy,stamp);guest.setAttribute('aria-hidden','true');stage.append(guest);
      const remove=()=>guest.remove(); guest.addEventListener('animationend',remove,{once:true});setTimeout(remove,520);
    }
  }
  updateHUD();
}
const pressed=new Map();
$('tray').addEventListener('pointerdown',e=>{
  if(state.mode==='play')pressed.set(e.pointerId,state.game.canDeliver()?state.game.s.queue[0].id:null);
});
$('tray').addEventListener('pointercancel',e=>pressed.delete(e.pointerId));
$('tray').addEventListener('click',e=>{
  const button=e.target.closest('button[data-color]');
  if(!button || state.mode!=='play')return;
  const ticket=pressed.get(e.pointerId);
  pressed.delete(e.pointerId);
  if(e.detail && ticket!==undefined && ticket!==state.game.s.queue[0].id)return;
  pick(Number(button.dataset.color));
});
$('start').addEventListener('click',start);$('pause').addEventListener('click',pause);
$('sound').addEventListener('click',()=>{state.sound=!state.sound;save('mua-sound',state.sound?'1':'0');unlock();chirp([520,700]);drawWords();});
$('lang').addEventListener('click',()=>{state.lang=state.lang==='vi'?'en':'vi';save('mua-lang',state.lang);drawWords();if(state.mode==='pause'||state.mode==='results')overlay(false);});
addEventListener('keydown',e=>{
  if(e.repeat && e.key==='Enter' && state.mode==='play')e.preventDefault();
  if(e.repeat||e.altKey||e.ctrlKey||e.metaKey) return;
  if(e.key==='Tab' && ['pause','results'].includes(state.mode)){e.preventDefault();$('modal-main').focus();return;}
  if(e.key==='Escape'||e.key.toLowerCase()==='p'){if(state.mode==='play'||state.mode==='pause'){e.preventDefault();pause();}return;}
  if(/^[1-4]$/.test(e.key)&&state.mode==='play'){e.preventDefault();pick(Number(e.key)-1);}
});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&state.mode==='play')pause();});

let frameHandle=0;
function frame(now){
  const dt=lastFrame?Math.max(0,now-lastFrame):0;
  lastFrame=now;
  const before=rainAt(state.game.s.time), result=state.game.step(dt);
  if(state.game.s.time>=DAY){finish();return;}
  const phase=rainAt(state.game.s.time);
  if(before!==phase){toast(phase===1?t().mid:t().bus);chirp(phase===1?[392,523]:[659,523,784],.12);}
  else if(result){toast(t().missed);chirp([246,174]);}
  updateHUD();frameHandle=requestAnimationFrame(frame);
}
drawWords();
// The high-priority home art loads first. If data saver is off, warm small upcoming figures
// after first paint so advancing the line need not wait for an undecoded character.
if(!navigator.connection?.saveData){
  const warm=()=>{for(let n=0;n<7;n++){const img=new Image();img.decoding='async';img.fetchPriority='low';img.src='./assets/v5-patron-'+n+'.webp';if(img.decode)void img.decode().catch(()=>{});}};
  if('requestIdleCallback' in window)window.requestIdleCallback(warm,{timeout:1800});else setTimeout(warm,320);
}
