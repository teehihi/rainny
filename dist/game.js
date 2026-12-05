import { createShopAudio } from './audio.js';
import { COMBO_STEP, QUICK_TIP, LAST_BUS, SEATS, BUS_BONUS, nextGoal, createRush, multiplierFor } from './rules.js';
import { shifts, completedCount, shiftPassed } from './shifts.js';
import { tone, symbols, umbrella, portrait } from './art.js';

const strings = {
 vi: {
  intro:'Một phút che mưa cho cả xóm.', area:'TIỆM Ô  •  SÀI GÒN', street:'HIÊN NHÀ CUỐI HẺM', edition:'BẢN MƯA BÓNG MÂY',
  rain:['Mưa lất phất','Mưa rào','Mưa nặng hạt'], counter:'Quầy ô Hẻm 17', help:'Chạm ô khớp phiếu đầu hàng.', now:'Giao', goal:'Mốc', met:'Đạt mốc', bus:'Chuyến cuối', soon:'Xe cuối sắp tới', mid:'Ô mơ vào hàng', seatHelp:n=>n===1?'Thêm 1 khách là đủ chuyến · +300':'Còn '+n+' khách để đủ chuyến · +300', paid:'Đủ chuyến!', stamp:'ĐÃ GIAO', receipt:'Phiếu cuối ca', record:'Kỷ lục mới', trips:'Chuyến đủ khách',
  fast:'Giao nhanh', tier:(n,m)=>`Còn ${n} lượt đúng để đạt ×${m}`, quick:`Giao nhanh được ${QUICK_TIP} điểm`, short:n=>`Còn ${n} điểm để chạm mốc ca này.`, cleared:n=>`Đã vượt mốc ${n} điểm.`, matched:'Vừa đủ điểm chạm mốc!', chase:n=>`Chơi lại · Mốc ${n}`,
  start:'Mở hàng', footer:'Một góc phố Sài Gòn · game một phút', best:'Kỷ lục', score:'ĐIỂM', series:'liên tiếp', paused:'Tạm dừng',
  pauseDetail:'Mưa vẫn rơi, nhưng khách sẽ đợi bạn.', resume:'Chơi tiếp', close:'Hết ca!', closeDetail:'Cảm ơn bạn đã che mưa cho cả xóm.',
  shifts:'TỔNG KẾT · 60 GIÂY', scoreResult:'Điểm', served:'Khách đã giúp', combo:'Chuỗi dài nhất', again:'Mở ca mới', wrong:name=>`Cần ${name.toLocaleLowerCase('vi')} · −15`, missed:'Khách đã rời hàng',
  flash:'Khách đặc biệt', customer:'Khách cần ô', gold:'×2,5 ĐIỂM', colors:['Ô dâu','Ô mật','Ô ngọc','Ô mơ'], shapes:['tròn','kim cương','sọc','sao'],
  soundOn:'Tắt âm thanh', soundOff:'Bật âm thanh', newBest:'KỶ LỤC MỚI', pause:'Tạm dừng',
 },
 en: {
  intro:'One minute to keep the neighborhood dry.', area:'UMBRELLA SHOP  •  SAIGON', street:'THE LAST AWNING IN THE ALLEY', edition:'SUN SHOWER EDITION',
  rain:['Light drizzle','Rain shower','Downpour'], counter:'Alley 17 Umbrellas', help:'Tap the umbrella on the first ticket.', now:'Serve', goal:'Target', met:'Target met', bus:'Last bus', soon:'Last bus arriving', mid:'Lilac joins the line', seatHelp:n=>n===1?'One more rider for the +300 bus bonus':n+' more riders for the +300 bus bonus', paid:'Bus full!', stamp:'SERVED', receipt:'Shift receipt', record:'New record', trips:'Full buses',
  fast:'Quick tip', tier:(n,m)=>`${n} more to reach ×${m}`, quick:`Quick service earns ${QUICK_TIP} extra points`, short:n=>`${n} points short of this shift’s target.`, cleared:n=>`Beat the target by ${n} points.`, matched:'Right on target!', chase:n=>`Play again · Target ${n}`,
  start:'Open shop', footer:'A little corner of Saigon · a one-minute game', best:'Best', score:'SCORE', series:'in a row', paused:'Paused',
  pauseDetail:'It’s still raining, but your customers can wait.', resume:'Keep playing', close:'Shop’s closed!', closeDetail:'Thanks for keeping the neighborhood dry.',
  shifts:'SHIFT SUMMARY · 60 SECONDS', scoreResult:'Score', served:'People helped', combo:'Best streak', again:'Play again', wrong:name=>`Needs ${name} · −15`, missed:'A customer left',
  flash:'Special customer', customer:'Umbrella request', gold:'×2.5 SCORE', colors:['Berry','Honey','Jade','Lilac'], shapes:['circle','diamond','stripes','star'],
  soundOn:'Mute sound', soundOff:'Unmute sound', newBest:'NEW HIGH SCORE', pause:'Pause',
 },
};
const media = matchMedia('(prefers-reduced-motion: reduce)');
const state = {
  lang: read('mua-lang', 'vi') === 'en' ? 'en' : 'vi',
  sound: read('mua-sound', '1') === '1',
  best: Math.max(0, Number(read('mua-best', '0')) || 0),
  level:null, selected:0, completed:completedCount(read('mua-shifts-v1','0')),
  mode: 'home', game: null, newBest: false, goal: 1700, seed: Math.floor(Math.random() * 0xffffffff),
};
const $ = (key) => document.getElementById(key);
const t = () => strings[state.lang];
const fmt = value => value.toLocaleString(state.lang);
const audio = createShopAudio();
const timerFill = $('timer-fill');
let activeBar, nextMeterTime = 0;
let queueKey = null, nextFlashFrame = 0, lastFrame = 0, lastHud = {};
function read(key, fallback) { try { return localStorage.getItem(key) ?? fallback; } catch { return fallback; } }
function save(key, value) { try { localStorage.setItem(key, value); } catch { /* Storage can be disabled. */ } }
function set(id, value) { const node = $(id); if(node.textContent !== String(value)) node.textContent = String(value); }
const shiftWords = {
  vi:{board:'Tuyến Hẻm 17', shift:'Ca', done:'Hoàn thành', locked:'Khóa', open:'Vào ca', home:'Về quầy',
    arcade:'Săn kỷ lục · 60 giây', intro:'Mười ca trực dưới mái hiên Hẻm 17.', next:'Vào ca tiếp', retry:'Thử lại', back:'Bản đồ',
    won:'Xong ca!', lost:'Hết giờ rồi!', final:'Trọn 10 ca!', close:'Về tiệm ô', bus:'Xe đón khách', timeLeft:'Thời gian còn lại',
    metrics:{served:'Giao ô', bestCombo:'Chuỗi đúng',specials:'Phiếu đặc biệt',tips:'Tiền boa',buses:'Chuyến đủ khách',lilacs:'Ô mơ',points:'Điểm',busWaves:'Đợt đủ xe'},
    goal:{served:n=>`Giao ô cho ${n} khách`,bestCombo:n=>`Giao đúng ${n} lượt liên tiếp`,specials:n=>`Giao ${n} phiếu đặc biệt`,tips:n=>`Nhận ${n} lần tiền boa`,buses:n=>`Đưa đủ ${n} chuyến xe`,lilacs:n=>`Giao ${n} ô mơ`,points:n=>`Đạt ${fmt(n)} điểm`,busWaves:()=>'Đủ một xe ở cả hai đợt'}},
  en:{board:'Alley 17 route', shift:'Shift',done:'Completed',locked:'Locked',open:'Start shift',home:'Back to shop',
    arcade:'High score · 60 seconds',intro:'Ten shifts under the awning of Alley 17.',next:'Next shift',retry:'Retry',back:'Route map',
    won:'Shift complete!',lost:'Time’s up!',final:'All ten complete!',close:'Back to shop',bus:'Boarding',timeLeft:'Time left',
    metrics:{served:'Served',bestCombo:'Best streak',specials:'Specials',tips:'Tips',buses:'Full buses',lilacs:'Lilacs',points:'Points',busWaves:'Windows filled'},
    goal:{served:n=>`Help ${n} customers`,bestCombo:n=>`Serve ${n} in a row`,specials:n=>`Serve ${n} special tickets`,tips:n=>`Earn ${n} quick tips`,buses:n=>`Fill ${n} buses`,lilacs:n=>`Serve ${n} lilac umbrellas`,points:n=>`Score ${fmt(n)} points`,busWaves:()=>'Fill a bus in both windows'}},
};
const sw=()=>shiftWords[state.lang];
function shiftGoal(level){
  const main=sw().goal[level.metric](level.target);
  return level.minServed ? main+' · '+sw().goal.served(level.minServed) : main;
}
function progress(level,s){
  let label=sw().metrics[level.metric]+' '+fmt(Math.min(level.target,s[level.metric]))+'/'+fmt(level.target);
  if(level.minServed) label+=' · '+sw().metrics.served+' '+Math.min(s.served,level.minServed)+'/'+level.minServed;
  return label;
}
// Centers are in the 400 × 456 street illustration's coordinate system.
const stops=[[75,402],[180,378],[282,394],[308,311],[219,280],[119,286],[83,207],[150,151],[250,163],[302,77]];
function layoutStops(){
  for(const button of $('shift-grid').children){
    const [x,y]=stops[Number(button.dataset.index)];
    button.style.left=x/4+'%';button.style.top='clamp(30px, '+y/4.56+'%, calc(100% - 30px))';
  }
}
function selectShift(index) {
  state.selected=index;
  const level=shifts[index], w=sw();
  set('shift-meta',w.shift+' '+level.id+' · '+level.duration/1000+' s');
  set('shift-name',level.name[state.lang]);set('shift-goal',shiftGoal(level));
  set('shift-start',w.open+' '+level.id);
}
function openSchedule(){
  state.level=null;state.game=null;mode('home');drawWords();
  state.completed=Math.max(state.completed,completedCount(read('mua-shifts-v1','0')));
  const w=sw();
  set('schedule-title',w.board);
  $('stage').dataset.screen='campaign';$('schedule').hidden=false;$('schedule').setAttribute('aria-hidden','false');
  $('schedule-close').setAttribute('aria-label',w.home);
  $('shift-grid').innerHTML=shifts.map((level,i)=>{
    const status=i<state.completed?'done':i===state.completed?'ready':'locked';
    const desc=status==='done'?w.done:status==='locked'?w.locked:w.open;
    return `<button type="button" class="route-stop" data-status="${status}" data-index="${i}"
      ${status==='locked'?'disabled':status==='ready'?'aria-current="step"':''} aria-label="${w.shift} ${level.id}, ${level.name[state.lang]}, ${desc}">
      ${level.id}<i aria-hidden="true">${status==='done'?'✓':''}</i></button>`;
  }).join('');
  layoutStops();
  selectShift(Math.min(state.completed,shifts.length-1));
  $('shift-start').focus({preventScroll:true});
  if (history.state?.screen !== 'campaign') history.pushState({screen:'campaign'},'','#route');
}
function beginShift(level){
  if(level && level.id>state.completed+1)return;
  if(!$('schedule').hidden)closeSchedule(true,false);
  state.level=level; start();
}
function drawWords() {
  const l=t(); document.documentElement.lang=state.lang;
  set('area',l.area); set('scene-sub',sw().intro); set('counter-title',l.counter);
  set('instructions',l.help); set('start',sw().board);set('home-arcade',sw().arcade); set('score-label',l.score);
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
  if(state.level){
    for(const button of $('tray').children)button.hidden=Number(button.dataset.color)>=state.level.colors;
    set('counter-title',sw().shift+' '+state.level.id);
  }else if(!state.game){$('tray').dataset.colors='4';}
  lastHud={}; queueKey=null;
  updateHUD();
}
function drawQueue() {
  const queue=state.game.s.queue;
  const key=queue[0].id;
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
  activeBar=people.firstElementChild.querySelector('.patience i');
  nextMeterTime=0;
}
function updateHUD() {
  if(!state.game) { set('weather',t().rain[0]); return; }
  const {s,duration,phaseAt}=state.game, phase=phaseAt(s.time), rain=phase.rain;
  const sec=Math.ceil((duration-s.time)/1000), level=state.level, boarding=phase.bus;
  if(lastHud.sec!==sec) {set('clock',String(sec).padStart(2,'0'));$('clock').closest('.timer').classList.toggle('urgency',sec<=10);}
  const ready = state.mode==='play' && state.game.canDeliver();
  if(lastHud.ready!==ready) for(const button of $('tray').children) button.setAttribute('aria-disabled',String(!ready));
  if(lastHud.score!==s.points){
    set('score',String(s.points).padStart(3,'0'));
    if(!level)set('goal',`${s.points>=state.goal ? '✓ '+t().met : t().goal} ${fmt(state.goal)}`);
  }
  if(level && (lastHud.objective!==s[level.metric] || lastHud.served!==s.served)){
    set('goal',progress(level,s));
  }
  const teachColor=level?.id===1 && s.served<2 ? s.queue[0].color : null;
  if(lastHud.teachColor!==teachColor){
    for(const button of $('tray').children)button.classList.toggle('teach',Number(button.dataset.color)===teachColor);
  }
  if(lastHud.combo!==s.combo || lastHud.rain!==rain){
    const m=multiplierFor(s.combo);
    set('combo',s.combo>=2?`Combo ${s.combo} · ×${m}`:'');
    const help=m<3?t().tier(COMBO_STEP*m-s.combo,m+1):t().quick;
    if(!boarding)set('instructions',level?level.hint[state.lang]:s.combo?help:t().help);
  }
  const arriving=!level && s.time>=LAST_BUS-3000 && !boarding;
  if(lastHud.rain!==rain || lastHud.arriving!==arriving || lastHud.boarding!==boarding){
    set('weather',level?level.name[state.lang]:arriving?t().soon:t().rain[rain]);
    $('weather').hidden=boarding;
    $('bus-ticket').hidden=!boarding;
    $('stage').dataset.rain=String(rain);
    audio.weather(rain);
  }
  const paid=s.seats===0 && s.time-s.lastBusAt<850;
  if(boarding && (lastHud.boarding!==boarding || lastHud.seats!==s.seats || lastHud.rain!==rain || lastHud.paid!==paid)){
    const ticket=$('bus-ticket'), punches=paid?SEATS:s.seats;
    set('bus-name',level && level.id!==10 ? sw().bus:t().bus);
    set('instructions',paid?t().help:t().seatHelp(SEATS-s.seats));
    ticket.classList.toggle('paid',paid);
    [...ticket.querySelectorAll('i')].forEach((dot,i)=>dot.classList.toggle('full',i<punches));
    ticket.setAttribute('aria-label',`${t().bus} · ${punches}/${SEATS} · +${BUS_BONUS}`);
  }
  drawQueue();
  if(s.time >= nextMeterTime){
    nextMeterTime=s.time + 32;
    const remaining=1-s.queue[0].age/s.queue[0].limit;
    timerFill.style.transform=`scaleX(${1-s.time/duration})`;
    activeBar.style.transform=`scaleX(${remaining})`;
    const front=$('people').firstElementChild, low=String(remaining<.3);
    if(front.dataset.low!==low)front.dataset.low=low;
  }
  lastHud={objective:level?s[level.metric]:null,served:s.served,teachColor,boarding,sec,score:s.points,combo:s.combo,rain,ready,arriving,paid,seats:s.seats};
}
function handoff(button) {
  if(media.matches) return;
  const from=button.querySelector('.umbrella').getBoundingClientRect();
  const ticket=$('people').firstElementChild.querySelector('.bubble').getBoundingClientRect();
  const sprite=$('handoff'), size=Math.min(42, ticket.width*.47);
  const x=from.left+from.width/2-size/2, y=from.top+from.height/2-size/2;
  const dx=ticket.left+ticket.width/2-size/2-x, dy=ticket.bottom+6-y;
  sprite.src=button.querySelector('.umbrella').src;
  sprite.style.width=size+'px';
  sprite.style.left=x+'px';
  sprite.style.top=y+'px';
  for(const animation of sprite.getAnimations())animation.cancel();
  sprite.animate([
    {transform:'translate(0,0) scale(.65) rotate(-12deg)',opacity:.85},
    {transform:`translate(${dx*.62}px,${dy*.58}px) scale(1) rotate(-5deg)`,opacity:1,offset:.55},
    {transform:`translate(${dx}px,${dy}px) scale(.64)`,opacity:0}
  ],{duration:195,easing:'ease-out'});
}
function bump(id) {
  if(media.matches)return;
  const el=$(id);
  for(const animation of el.getAnimations())animation.cancel();
  el.animate([{scale:'1'},{scale:'1.15',offset:.35},{scale:'1'}],{duration:180});
}
function toast(text) {const el=$('notice');set('notice',text);el.classList.remove('pop'); cancelAnimationFrame(nextFlashFrame);nextFlashFrame=requestAnimationFrame(()=>el.classList.add('pop'));clearTimeout(el.hideTimer);el.hideTimer=setTimeout(()=>el.classList.remove('pop'),1100);}
function start() {
  state.game=createRush(state.level?.seed ?? state.seed,state.level); state.goal=nextGoal(state.best);
  cancelAnimationFrame(nextFlashFrame);clearTimeout($('notice').hideTimer);
  $('notice').classList.remove('pop');set('notice','');state.newBest=false;queueKey=null;lastHud={};lastFrame=0;
  const count=state.level?.colors ?? 4;
  $('tray').dataset.colors=String(count);
  for(const button of $('tray').children)button.hidden=Number(button.dataset.color)>=count;
  set('counter-title',state.level?sw().shift+' '+state.level.id:t().counter);
  $('people').replaceChildren();mode('play');if(document.activeElement!==$('start')) $('pause').focus({preventScroll:true}); audio.open();
}
function mode(name) {
  pressed.clear();
  cancelAnimationFrame(frameHandle);lastFrame=0;
  if(name==='play')frameHandle=requestAnimationFrame(frame);
  $('goal').hidden=name==='home';
  state.mode=name;audio.sync(state.sound,name, name==='play');$('stage').dataset.mode=name;$('pause').hidden=name==='home';
  $('stage').classList.toggle('playing',name!=='home');
  $('meters').hidden=name==='home';$('people').hidden=name==='home';$('start').hidden=name!=='home';
  $('tray').querySelectorAll('button').forEach(x=>x.disabled=name!=='play');
  $('overlay').hidden=!['pause','results'].includes(name);
  $('meters').inert=!['home','play'].includes(name);
  if(name==='pause'||name==='results') overlay(true);
  else $('overlay').replaceChildren();
  updateHUD();
}
function showShiftResult() {
  const l=t(), w=sw(), level=state.level, s=state.game.s;
  const passed=level ? shiftPassed(level,s) : s.points>=state.goal;
  const finale=passed && level?.id===shifts.length;
  const title=level ? (passed ? (finale?w.final:w.won) : w.lost) : (state.newBest?l.record:l.close);
  const context=level ? `${w.shift} ${level.id} · ${level.name[state.lang]}` : w.arcade;
  const stats=[];
  let detail='';
  if(level){
    if(level.metric==='points'){
      stats.push([l.scoreResult,fmt(s.points)],[w.metrics.served,fmt(s.served)]);
      detail=l.goal+' · '+fmt(level.target);
    }else{
      stats.push([w.metrics[level.metric],`${fmt(Math.min(s[level.metric],level.target))}/${fmt(level.target)}`],
        [l.scoreResult,fmt(s.points)]);
    }
    if(level.minServed)detail=`${w.metrics.served} · ${fmt(s.served)}/${fmt(level.minServed)}`;
    if(!passed)detail+=(detail?' · ':'')+level.hint[state.lang];
  }else{
    const diff=s.points-state.goal;
    stats.push([l.scoreResult,fmt(s.points)],[w.metrics.served,fmt(s.served)]);
    detail=`${l.combo} · ${s.bestCombo}  /  ${l.trips} · ${s.buses}`;
    detail+=' · '+(diff<0?l.short(fmt(-diff)):diff?l.cleared(fmt(diff)):l.matched);
  }
  const primary=level ? (passed ? (finale?w.back:w.next) : w.retry) : l.chase(fmt(nextGoal(state.best)));
  $('overlay').innerHTML=`<section class="shift-sign" data-passed="${passed}" role="dialog" aria-modal="true" aria-labelledby="modal-title">
    <div class="sign-crown" aria-hidden="true"><i></i>${umbrella(passed?1:2)}</div>
    <header class="sign-heading"><p>${context}</p><h2 id="modal-title">${title}</h2></header>
    <dl class="sign-tally">${stats.map(([label,value])=>`<div><dt>${label}</dt><dd>${value}</dd></div>`).join('')}</dl>
    ${detail?`<p class="sign-detail">${detail}</p>`:''}
    <div class="sign-actions">
      <button class="sign-primary" id="modal-main" type="button">${primary}<i aria-hidden="true"></i></button>
      <div class="sign-secondary">
        ${level && passed?`<button type="button" data-retry>${w.retry}</button>`:''}
        ${!finale?`<button type="button" data-board>${w.back}</button>`:''}
      </div>
    </div></section>`;
  $('modal-main').onclick=()=>level && passed ? (finale?openSchedule():beginShift(shifts[level.id])) : start();
}
function overlay(focus) {
  if(state.mode==='results')showShiftResult();
  else {
    const l=t(), w=sw();
    $('overlay').innerHTML=`<div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><small>${l.area}</small><h2 id="modal-title">${l.paused}</h2><p>${l.pauseDetail}</p><button type="button" id="modal-main" class="start">${l.resume}</button>
      <div class="receipt-links">${state.level?`<button type="button" data-retry>${w.retry}</button>`:''}<button type="button" data-board>${w.back}</button></div></div>`;
    $('modal-main').onclick=pause;
  }
  $('overlay').querySelector('[data-retry]')?.addEventListener('click',start);
  $('overlay').querySelector('[data-board]')?.addEventListener('click',openSchedule);
  if(focus) $('modal-main').focus({preventScroll:true});
}
function pause() {
  if(state.mode==='play') mode('pause');
  else if(state.mode==='pause') {lastFrame=0;mode('play');$('pause').focus({preventScroll:true});}
}
function finish() {
  if(state.level && shiftPassed(state.level,state.game.s)){
    state.completed=Math.max(state.completed,state.level.id,completedCount(read('mua-shifts-v1','0')));
    save('mua-shifts-v1',state.completed);
  }
  if(!state.level && state.game.s.points>state.best) {state.best=state.game.s.points;state.newBest=true;save('mua-best',state.best);}
  set('best',`${t().best}: ${state.best.toLocaleString(state.lang)}`);
  mode('results');
  const won=state.level ? shiftPassed(state.level,state.game.s) : state.game.s.points>=state.goal;
  audio.close(won);
}
function pick(i) {
  if(state.mode!=='play' || i>=(state.level?.colors ?? 4)) return;
  const result=state.game.deliver(i);
  if(!result) return;
  const element=$('tray').querySelector(`[data-color="${i}"]`);
  element.classList.remove('wrong','hit'); requestAnimationFrame(()=>{
    element.classList.add(result.type==='serve'?'hit':'wrong');
    clearTimeout(element.anim);element.anim=setTimeout(()=>element.classList.remove('wrong','hit'),240);
  });
  if(result.type==='wrong'){
    const needed=state.game.s.queue[0].color;
    toast(t().wrong(t().colors[needed])+' '+symbols[needed]);
    audio.wrong();
  }
  else {
    const milestone=state.game.s.combo===COMBO_STEP || state.game.s.combo===2*COMBO_STEP;
    const note=milestone?`×${result.multiplier}!`:result.tip?t().fast:'';
    toast(result.busBonus ? `${t().paid} +${result.busBonus}` : `+${result.points}${note?' · '+note:''}${result.golden?' ✦':''}`);
    handoff(element);
    audio.serve(state.game.s.combo,result.busBonus);
    bump('score');
    if(state.game.s.combo>=2)bump('combo');
  }
  updateHUD();
  if(state.level && shiftPassed(state.level,state.game.s))finish();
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
$('start').addEventListener('click',openSchedule);
function closeSchedule(goBack=true,restoreFocus=true){
  if($('schedule').hidden)return;
  $('schedule').hidden=true;$('schedule').setAttribute('aria-hidden','true');
  delete $('stage').dataset.screen;
  if(goBack && history.state?.screen==='campaign')history.back();
  if(restoreFocus && state.mode==='home')$('start').focus({preventScroll:true});
}
$('schedule-close').onclick=()=>closeSchedule();
addEventListener('resize',()=>{if(!$('schedule').hidden)layoutStops();});
addEventListener('popstate',()=>{
  if(history.state?.screen==='campaign' && $('schedule').hidden && state.mode!=='play')openSchedule();
  else if(history.state?.screen!=='campaign' && !$('schedule').hidden)closeSchedule(false);
});
$('shift-grid').onclick=e=>{const button=e.target.closest('[data-index]');if(button && !button.disabled)beginShift(shifts[Number(button.dataset.index)]);};
$('shift-start').onclick=()=>beginShift(shifts[state.selected]);
$('shift-grid').onfocusin=e=>{const b=e.target.closest('[data-index]');if(b && !b.disabled)selectShift(Number(b.dataset.index));};
$('home-arcade').onclick=()=>beginShift(null);
$('pause').addEventListener('click',pause);
$('sound').addEventListener('click',()=>{state.sound=!state.sound;save('mua-sound',state.sound?'1':'0');audio.sync(state.sound,state.mode,true);drawWords();});
$('lang').addEventListener('click',()=>{state.lang=state.lang==='vi'?'en':'vi';save('mua-lang',state.lang);drawWords();if(state.mode==='pause'||state.mode==='results')overlay(false);});
addEventListener('keydown',e=>{
  if(e.repeat && e.key==='Enter' && state.mode==='play')e.preventDefault();
  if(e.repeat||e.altKey||e.ctrlKey||e.metaKey) return;
  if(!$('schedule').hidden){if(e.key==='Escape'||e.key==='Backspace'){e.preventDefault();closeSchedule();}return;}
  if(e.key==='Tab' && ['pause','results'].includes(state.mode)){
    const buttons=$('overlay').querySelectorAll('button'), first=buttons[0],last=buttons[buttons.length-1];
    if(e.shiftKey && document.activeElement===first){e.preventDefault();last.focus();}
    if(!e.shiftKey && document.activeElement===last){e.preventDefault();first.focus();}
    return;
  }
  if(e.key==='Escape'||e.key.toLowerCase()==='p'){if(state.mode==='play'||state.mode==='pause'){e.preventDefault();pause();}return;}
  if(/^[1-4]$/.test(e.key)&&state.mode==='play'){e.preventDefault();pick(Number(e.key)-1);}
});
function firstGesture(e) {
  if(e.type==='keydown' && (e.ctrlKey || e.altKey || e.metaKey))return;
  audio.sync(state.sound,state.mode,true);
  document.removeEventListener('pointerup',firstGesture,true);
  document.removeEventListener('keydown',firstGesture,true);
}
document.addEventListener('pointerup',firstGesture,true);
document.addEventListener('keydown',firstGesture,true);
document.addEventListener('visibilitychange',()=>{
  if(document.hidden && state.mode==='play')pause();
  else if(document.hidden)audio.sync(state.sound,state.mode);
});
window.addEventListener('pagehide',()=>{
  if(state.mode==='play')pause();
  else audio.sync(false,state.mode);
});

let frameHandle=0;
function frame(now){
  const dt=lastFrame?Math.max(0,now-lastFrame):0;
  lastFrame=now;
  const before=state.game.phaseAt(state.game.s.time), result=state.game.step(dt);
  if(state.game.s.time>=state.game.duration){finish();return;}
  const phase=state.game.phaseAt(state.game.s.time);
  if(before!==phase){toast(state.level?(phase.bus?sw().bus:t().rain[phase.rain]):phase.rain===1?t().mid:t().bus);if(phase.bus)audio.bell();}
  else if(result){toast(t().missed);audio.miss();}
  updateHUD();frameHandle=requestAnimationFrame(frame);
}
drawWords();
if(state.completed>0)openSchedule();
// The high-priority home art loads first. If data saver is off, warm small upcoming figures
// after first paint so advancing the line need not wait for an undecoded character.
if(!navigator.connection?.saveData){
  const warm=()=>{for(let n=0;n<7;n++){const img=new Image();img.decoding='async';img.fetchPriority='low';img.src='./assets/v5-patron-'+n+'.webp';if(img.decode)void img.decode().catch(()=>{});}};
  if('requestIdleCallback' in window)window.requestIdleCallback(warm,{timeout:1800});else setTimeout(warm,320);
}
