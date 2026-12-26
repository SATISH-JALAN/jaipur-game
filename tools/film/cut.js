// The film, as a list. A bar is 2.4 seconds (144 pictures). Read by the editor (edit.js) and by the sound mix (node tools/film/cut.js).
const T=(n,b,t,tr)=>['tour_'+n,b,.5,tr,[t,.02,.72]];
// scene, first bar, bars, how it comes in, words over it [text, from, seconds], where in the recording it starts (pictures)
export const LIST=[
 ['walk',0,3,'open'],['talk',3,3,'cut'],['shop',6,1,'whipL',null,60],['chai',7,2,'zoom',null,255],
 T('roofs',9,'Jaipur','zoom'),T('chaupar',9.5,'Badi Chaupar','whipR'),T('johari',10,'Johari Bazaar','whipR'),T('jantar',10.5,'Jantar Mantar','zoom'),T('palace',11,'City Palace','whipL'),T('jal',11.5,'Jal Mahal','whipL'),T('fort',12,'Nahargarh','zoom'),T('albert',12.5,'Albert Hall','whipR'),T('mela',13,'The fair','flash'),T('patrika',13.5,'Patrika Gate','whipL'),
 ['cast:kishan,rukhsana,meher',14,1,'zoom'],['cast:yusuf,imran,devi',15,1,'cut'],['cast:aarti,nalini,gopal',16,1,'cut'],['cast:savitri,harish,bhola',17,1,'cut'],
 ['letter',18,2,'fade'],['site',20,1,'flash',null,12],['stakes',21,2,'whipL',null,20],
 ['race',23,3,'zoom'],['derby',26,1,'whipL',['Three-wheel derby',.1,1.5],20],['two',27,1,'whipR',['Bullet run',.1,1.5]],
 ['well',28,2,'spin',null,30],['kite',30,2,'kite',null,100],['truck',32,2,'whipL',null,70],['chase',34,2,'glitch',null,150],['bust',36,2,'cut'],
 ['swap',38,2,'fade',null,58],['bike',40,2,'flash',null,96],['pots',42,1,'whipR',null,30],
 ['deed',43,1,'glitch',null,30],['aarti',44,2,'fade'],['final',46,2,'flash',null,30],['climb',48,2,'zoom',null,270],['won',50,1,'flash',null,12],
 ['holi',51,1,'paint',null,14],['teej',52,1,'whipR',['तीज',.1,1.6],40],['ravan',53,1,'whipL',['दशहरा',.1,1.6],60],['diwali',54,1,'flash',null,20],
 ['home',55,1,'fade'],['end',56,2,'flash']];
export const BARS=58,DROP=[[6,14],[21,28],[32,36],[40,43],[46,50],[51,55]];
/** Chapters: second it appears, how long it stays, part, name. */
export const CARDS=[[17.3,3.2,'Part 1','Chai at Forty'],[50.9,3.2,'Part 2','Stakes in the Ground'],[58,3.4,'Part 3','Monty Has a Car'],[67.6,3.4,'Part 4','The Wall'],[72.4,3.4,'Part 5','Cut Him Down'],[77.2,3.4,'Part 6','Horn OK Please'],[95,2.6,'And then','Diya'],[98.3,2.3,'Part 7','Three for the Camera'],[103.5,1.9,'Part 8','What Bunty Signed'],[111.2,3.6,'Part 9','The Pink Queen']];
/** The story, told by Kishan while you see it. [second it starts, second it must be over, words, who is seen saying it (nobody: he is telling it)] */
export const SCRIPT=[
 [.9,2.7,'This is Jaipur.'],
 [2.75,5.75,'He came with five hundred rupees, and no plan.'],
 [7.6,14.2,'You have legs and you are not using them. Five cups. Five people. Chai is only chai while it is hot.','Kishan'],
 [14.6,16.7,'First, he bought a turban.'],
 [17.0,21.4,'Then he took my cousin’s auto, and five hot cups of chai.'],
 [21.7,22.8,'The rooftops.'],[22.9,24.0,'Badi Chaupar.'],[24.1,25.2,'Johari Bazaar.'],[25.3,26.4,'Jantar Mantar.'],[26.5,27.6,'The City Palace.'],[27.7,28.8,'Jal Mahal.'],[28.9,30.0,'Nahargarh Fort.'],[30.1,31.2,'Albert Hall.'],[31.3,32.4,'The fair.'],[32.5,33.7,'Patrika Gate.'],
 [33.8,36.1,'Me. The bangle maker. The kite girl.'],
 [36.2,38.5,'A man with a secret. The palace guard.'],
 [38.6,41.0,'One reads paper. One reads stars.'],
 [41.05,43.35,'Flowers, autos, boats.'],
 [43.5,48.15,'Then a letter came. Bunty Builders. Your lane, our car park. You have ten days.','Kishan'],
 [48.2,50.5,'He had a crane, and a very big sign.'],
 [50.8,55.1,'He put wooden stakes in our ground. Arjun put a car over them.'],
 [55.4,57.7,'Bunty’s nephew wanted a race.'],
 [58.8,62.4,'Monty had the red car. Soon he had a very good view of ours.'],
 [62.6,64.7,'Arjun raced autos.'],
 [65.0,67.1,'He raced motorcycles.'],
 [67.6,71.9,'At the fair, he rode straight up a wall. Nobody breathed.'],
 [73.0,76.7,'And Diya? She cut Bunty’s kite right out of the sky.'],
 [77.2,81.5,'Then Arjun borrowed Bunty’s truck. He did not ask.'],
 [82.0,86.0,'The police had questions. A lot of questions.'],
 [88.1,89.4,'Caught.'],
 [90.25,91.9,'And locked up.'],
 [92.0,94.9,'But the lane had one more friend.'],
 [95.0,96.2,'Diya.'],
 [96.7,99.3,'She does not wait for bridges.'],
 [100.1,101.4,'Sometimes, she should.'],
 [101.45,103.6,'Bunty had nice pots. Had.'],
 [103.7,105.7,'And then, she found the real deed.'],
 [105.9,110.4,'The lane belongs to the people who live in it.','Aarti'],
 [110.5,112.5,'So Bunty wanted one last race.'],
 [113.2,115.7,'His pink car, against our white one.'],
 [115.8,119.8,'Up the mountain, to the fort. I could not watch. I spilled the milk.'],
 [120.1,122.4,'He won. He even got the car.'],
 [122.6,124.8,'So the lane stayed. We played Holi.'],
 [125.0,127.1,'Teej came, with elephants.'],
 [127.4,129.5,'We burned Ravan.'],
 [129.65,132.25,'And at Diwali, we lit every lamp.'],
 [132.3,134.6,'Sit, sit. This one is free.','Kishan'],
 [134.9,138.5,'You came as a stranger. Now your name is on our board.'],
 [5.95,7.3,'That is Arjun.']];
import {LEN} from './vo.js';
/** Lines with the length they were recorded in (vo.js is written by tools/voice/google.py). */
export const VOICE=SCRIPT.map(([at,by,text,name],i)=>({id:String(i+1).padStart(2,'0'),at,by,text,name:name||'',len:LEN[i]??by-at}));
if(typeof process!=='undefined'&&process.argv?.[1]?.endsWith('cut.js'))console.log(JSON.stringify({LIST,BARS,VOICE}));
