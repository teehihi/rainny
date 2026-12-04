/* Every sprite comes from this game's editable Blender generators in tools/. */
export const tone=['#fc5643','#ffc631','#28cc9f','#a87cea'];
export const symbols=['●','◆','╱╱','★'];
export function umbrella(color) {
  return `<img class="umbrella" width="350" height="280" src="./assets/v5-umbrella-${color}.webp" alt="" draggable="false">`;
}
export function portrait(person) {
  return `<img class="figure" width="360" height="${person.design<3?420:440}" src="./assets/v5-patron-${person.design}.webp" alt="" draggable="false">`;
}
