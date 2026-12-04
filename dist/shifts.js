// Seconds in the schedule are elapsed shop time. A new phase affects requests
// at the tail and patience when a patron reaches the front, never an issued ticket.
function phase(at, colors, patience, rain = 0, bus = false) {
  return { at: at * 1000, colors, patience, rain, bus };
}
function shift(id, vi, en, seconds, metric, target, phases, hintVi, hintEn, extra = {}) {
  return {id, name:{vi,en}, duration:seconds*1000, metric, target, phases,
    hint:{vi:hintVi,en:hintEn}, seed:17000+id, colors:Math.max(...phases.map(p=>p.colors)), ...extra};
}
export const shifts = [
  shift(1,'Mưa lất phất','First drizzle',40,'served',12,[phase(0,2,8000)],
    'Nhìn phiếu GIAO bên trái. Chạm ô dâu hoặc ô mật cùng hình.','Read SERVE on the left. Tap the matching berry or honey umbrella.'),
  shift(2,'Tan tầm','Rush hour',50,'served',22,[phase(0,3,6200),phase(20,3,3900,1)],
    'Thêm ô ngọc. Sau 20 giây, khách đợi ít hơn.','Jade joins the rack. After 20 seconds, customers wait less.'),
  shift(3,'Hẹn dưới mái hiên','Under the awning',40,'bestCombo',9,[phase(0,3,3700,1),phase(12,3,6600)],
    'Giao liền tay. Sau cơn rào 12 giây, khách sẽ kiên nhẫn hơn.','Keep a clean streak. After the 12-second shower, customers wait longer.'),
  shift(4,'Phiếu chợ sớm','Market specials',48,'specials',4,[phase(0,3,5200),phase(18,4,4600,1)],
    'Tìm dấu ×2,5 trên phiếu. Cứ năm khách lại có một phiếu đặc biệt.','Look for ×2.5 on the ticket. Every fifth customer brings a special.',{specialEvery:5}),
  shift(5,'Tay quen quầy ô','Quick hands',42,'tips',8,[phase(0,3,6500),phase(15,4,4900,1)],
    'Từ lượt đúng thứ hai, giao trong 1,4 giây để nhận một tiền boa.','From the second correct delivery, serve within 1.4 seconds to earn a tip.'),
  shift(6,'Trạm đầu hẻm','First bus stop',46,'buses',3,[phase(0,3,6000),phase(15,3,4250,1,true)],
    'Xe đón khách từ giây 15. Ba khách lên xe là đủ một chuyến.','Boarding starts at second 15. Three riders fill one bus.'),
  shift(7,'Hẻm hoa mơ','Lilac lane',50,'lilacs',5,[phase(0,2,6000),phase(10,4,4900,1)],
    'Sau giây 10, cứ ba phiếu mới có ít nhất một ô mơ hình sao.','After second 10, at least one in three new tickets asks for the lilac star.',{lilacEvery:3}),
  shift(8,'Phiên chợ mưa','Rain market',48,'points',4300,[phase(0,4,3200,1),phase(12,3,6500),phase(30,4,3800,1)],
    'Giữ combo qua cơn mưa đầu. Từ giây 12 đến 30, quầy dịu lại.','Carry a combo through the first shower. A quieter spell runs from seconds 12 to 30.'),
  shift(9,'Hai hồi còi','Two bus bells',54,'busWaves',2,[phase(0,3,4800,1,true),phase(13,3,6500),phase(32,4,3650,1,true)],
    'Đủ một xe mỗi đợt. Xe đón trong giây 0–13 và 32–54.','Fill one bus in each boarding window, at seconds 0–13 and 32–54.'),
  shift(10,'Chuyến cuối','Last bus',60,'buses',4,[phase(0,3,6600),phase(18,4,4600,1),phase(39,4,3200,2,true)],
    'Giúp 24 khách cả ca. Trong 21 giây cuối, đưa đủ 4 chuyến xe.','Help 24 people across the shift and fill four buses in the final 21 seconds.',{minServed:24}),
];
export function shiftPhase(level,time) {
  return level.phases.findLast(p=>p.at<=time);
}
export function shiftPassed(level,s) {
  return s[level.metric]>=level.target && s.served>=(level.minServed || 0);
}
export function completedCount(raw) {
  const n=Number(raw);
  return Number.isInteger(n) && n>=0 && n<=shifts.length ? n : 0;
}
