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
const N={kishan:'Kishan',meher:'Meher',devi:'Devi Singh',bunty:'Bunty Bhati, builder',monty:'Monty, his nephew',savitri:'Savitri',imran:'Imran',gopal:'Gopal Das',aarti:'Aarti'};
// second, who, recording, from, to, words
export const VOICE=[
 [1.7,'kishan','wdxw3y',0,3.5,'You came here as a stranger with five hundred rupees.'],
 [17.1,'kishan','1baeinf',1.85,4.39,'Drive like the cups are your own children.'],
 [21.8,'meher','ryuce1',0,3.99,'If you are first on the roof, the whole sky is yours until the boys wake up.'],
 [26.7,'devi','1try1am',0,6.13,'Thirty-one years at this gate. I have saluted presidents and one very confident goat.'],
 [34.1,'kishan','cklk1p',0,7.2,'The first pot is for the sweepers. I do not charge them. Everyone else pays twelve rupees and one piece of news.'],
 [43.45,'kishan','47ha3w',0,4.9,'Bunty Builders. Your lane, our car park. They want us gone in ten days.'],
 [48.7,'bunty','1spycex',0,2.2,'Hello, hello. This is Bunty Bhati.'],
 [52.5,'bunty','1spycex',2.3,4.65,'You broke my little sticks. I like that.'],
 [55.3,'monty','606pk2',1.6,3.97,'You lose, you tell the chai man to pack.'],
 [61.9,'monty','8tjc6j',0,3.31,'There was sand on the road. And the sun. And my shoes are new.'],
 [67.5,'savitri','56ls1k',4.5,6.79,'The wall only loves you while you are moving.'],
 [72.3,'imran','1vte7fu',1.3,5.09,'Cut two of them. Let the name fall in the drain where it can be happy.'],
 [76.5,'gopal','pst3vo',2.95,7.83,'Every brick for this car park comes in one painted truck, and he leaves the keys in it.'],
 [81.7,'bunty','1wae5u6',0,4.6,'My truck. My own father painted that truck. Now you have made it personal.'],
 [89.1,'kishan','1eudu5m',0,1.95,'I am leaving the lamp on tonight.'],
 [93.6,'imran','182qgi1',0,5.25,'People must hear about our lane, and people only watch one thing. They watch idiots flying.'],
 [99.2,'devi','1l19502',3.3,5.55,'The second jump was the best one.'],
 [101.8,'devi','yt0y82',0,3.45,'The real deed is in his site office by Patrika Gate.'],
 [105.75,'aarti','1uv4o6n',0,4.6,'This is it. The lane belongs to the people who sweep it, sell in it and sleep above it.'],
 [110.7,'bunty','3kaa1w',3.2,9.13,'Race me to the fort. If you win, I tear up the plan. If I win, you tear up the deed.'],
 [120.5,'bunty','1bfj3wd',0,2.1,'Take the keys. No, take them.'],
 [123,'kishan','1ks16u0',0,5.6,'He came to the stall. He drank one chai, he paid for two, and he said the lane is a good lane.'],
 [132.3,'kishan','1ks16u0',5.78,7.48,'Sit. This one is free.'],
 [134.9,'kishan','wdxw3y',3.55,6.64,'Look at the board. I have painted your name on it.']].map(([at,who,key,from,to,text])=>({at,who,key,from,to,text,name:N[who]}));
if(typeof process!=='undefined'&&process.argv?.[1]?.endsWith('cut.js'))console.log(JSON.stringify({LIST,BARS,VOICE}));
