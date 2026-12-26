"""The twelve people of the story. m: MakeHuman sliders; sk: skin tone and how much of the young/middle-aged/old photograph; t: face shapes ('?' = both sides)."""
def P(sex,age,skin,sk,race,t,hair,brow,lash=None,**k):
    m=dict(gender=0 if sex=='f' else 1,age=age,muscle=k.pop('muscle',.5),weight=k.pop('weight',.5),proportions=k.pop('prop',.65),height=k.pop('height',.5))
    if sex=='f':m.update(cupsize=.48,firmness=.5)
    return dict(sex=sex,m=m,skin=skin,sk=sk,race=dict(zip(('caucasian','asian','african'),race)),t=t,hair=hair,brow=f'mindfront_eyebrows_{brow:02d}',lash=lash or('mindfront_eyelashes_04' if sex=='f' else 'mindfront_eyelashes_01'),**k)
CAST=dict(
 kishan=P('m',.77,'#83502f',(.0,.45,.55),(.6,.1,.3),{'nose/nose-scale-horiz-incr':.4,'nose/nose-hump-incr':.35,'head/head-round':.3,'cheek/?-cheek-volume-incr':.35,'mouth/mouth-laugh-lines-in':.4,'eyes/?-eye-bag-incr':.4},'#5f5852',6,weight=.6,muscle=.4,tache=('#7d766e',1.2),stubble=.35,style='none',brows='#4a423d'),
 rukhsana=P('f',.72,'#a06a43',(0,.6,.4),(.68,.12,.2),{'nose/nose-hump-incr':.25,'nose/nose-point-down':.2,'head/head-oval':.4,'cheek/?-cheek-bones-incr':.4,'eyes/?-eye-scale-incr':.25},'#241c1a',10,weight=.58,height=.45,style='nape'),
 meher=P('f',.2,'#9a6440',(1,0,0),(.58,.18,.24),{'head/head-round':.25,'eyes/?-eye-scale-incr':.3},'#17100d',10,weight=.5,height=.63,style='braids'),
 yusuf=P('m',.79,'#8f5a3a',(.0,.25,.75),(.72,.08,.2),{'nose/nose-hump-incr':.55,'nose/nose-scale-vert-incr':.3,'nose/nose-point-down':.25,'head/head-rectangular':.4,'cheek/?-cheek-volume-decr':.45,'eyes/?-eye-bag-incr':.4},'#77706a',6,weight=.4,height=.55,tache=('#8a837b',.9),beard=('#989189',1),style='crop',brows='#5d554f'),
 imran=P('m',.5,'#7d4a2d',(1,0,0),(.6,.15,.25),{'chin/chin-jaw-drop-decr':.2,'nose/nose-scale-horiz-incr':.15,'head/head-triangular':.3,'eyes/?-eye-scale-incr':.15},'#120d0b',6,weight=.42,height=.54,tache=('#17110e',.55),stubble=.6,style='crop'),
 devi=P('m',.68,'#74432a',(0,.55,.45),(.6,.05,.35),{'chin/chin-width-incr':.4,'chin/chin-prominent-incr':.35,'head/head-square':.4,'nose/nose-hump-incr':.4,'nose/nose-scale-horiz-incr':.3},'#8b847d',6,weight=.52,muscle=.6,height=.6,tache=('#97918a',1.8),stubble=.25,style='none',brows='#6d655f'),
 aarti=P('f',.52,'#b07a50',(.9,.1,0),(.68,.14,.18),{'head/head-oval':.5,'nose/nose-scale-vert-decr':.15,'mouth/mouth-upperlip-volume-incr':.25,'eyes/?-eye-scale-incr':.3},'#17100e',9,weight=.48,height=.52,style='bun'),
 nalini=P('f',.77,'#8a5534',(0,.4,.6),(.62,.1,.28),{'eyes/?-eye-bag-incr':.35,'nose/nose-scale-horiz-incr':.25,'mouth/mouth-laugh-lines-in':.4,'eyes/?-eye-scale-incr':.15},'#8d8780',9,weight=.52,height=.48,style='bun',brows='#4c4440'),
 gopal=P('m',.62,'#a8724a',(.2,.7,.1),(.65,.2,.15),{'head/head-round':.6,'neck/neck-double-incr':.7,'cheek/?-cheek-volume-incr':.6,'head/head-fat-incr':.4,'nose/nose-scale-horiz-incr':.3},'#17110e',6,weight=.86,muscle=.35,height=.48,tache=('#17110e',1),stubble=.3,style='none'),
 savitri=P('f',.81,'#6d3f27',(0,.15,.85),(.52,.08,.4),{'cheek/?-cheek-bones-incr':.5,'nose/nose-scale-horiz-incr':.45,'eyes/?-eye-bag-incr':.3},'#2a211e',10,weight=.44,height=.43,style='nape'),
 harish=P('m',.57,'#7a4a2e',(.5,.5,0),(.58,.14,.28),{'nose/nose-scale-horiz-incr':.3,'head/head-square':.3,'chin/chin-width-incr':.25},'#14100e',6,weight=.6,height=.52,tache=('#17110e',1),stubble=.75,style='crop'),
 bhola=P('m',.65,'#5f3823',(.1,.6,.3),(.48,.08,.44),{'nose/nose-scale-horiz-incr':.5,'cheek/?-cheek-bones-incr':.45,'mouth/mouth-lowerlip-volume-incr':.3},'#2a2320',6,weight=.4,muscle=.68,height=.5,tache=('#1b1512',1.15),stubble=.6,style='none'))

# clothes. c ground, m print, b border, p pattern. top: long shirt (hem = height above the floor as a share of body height, sleeve = share of the arm)
def G(c,m=None,p='plain',b=None,**k):return dict(c=c,m=m,p=p,b=b,**k)
WEAR=dict(
 kishan=dict(top=G('#efe7d5',hem=.33,sleeve=.93),low=G('#e4d9c2',ease=.03),vest=G('#6b2f22','#c98a4a','brocade')),
 rukhsana=dict(skirt=G('#6d2478','#e8a0c4','buti','#c21f4a',r=.34),top=G('#1f7a53','#f0c14a','buti','#c79a3c',hem=.36,sleeve=.62),veil=G('#df7f12','#fff0c8','bandhani','#a8323a')),
 meher=dict(skirt=G('#e7b93c','#c21f4a','buti','#1d6a8c',r=.3,h=.13),top=G('#e0588a','#fff0d8','buti','#a8325e',hem=.5,sleeve=.4)),
 yusuf=dict(top=G('#e9e2d2',hem=.3,sleeve=.93),low=G('#ddd4c2',ease=.024),shawl=G('#7d7f82','#a9abad','stripe','#4c4d50')),
 imran=dict(top=G('#2c6a8f','#bfe0ea','buti',hem=.36,sleeve=.6),low=G('#efe6d4',ease=.02)),
 devi=dict(top=G('#f0e8da',hem=.27,sleeve=.95),low=G('#f0e8da',ease=.012),sash=G('#b3202e','#f0c14a','bandhani','#7a1420'),vest=G('#a8263a','#e0b04a','brocade')),
 aarti=dict(top=G('#23346e','#c8d4f0','buti','#c8d4f0',hem=.3,sleeve=.7),low=G('#e9dfc8',ease=.02),scarf=G('#e9dfc8','#23346e','buti','#23346e')),
 nalini=dict(skirt=G('#f0e6d0','#a8432a','buti','#a8432a',r=.29),top=G('#a8432a','#f3d27a','buti','#7c2c18',hem=.5,sleeve=.5),scarf=G('#f0e6d0','#a8432a','buti','#a8432a')),
 gopal=dict(top=G('#e8d6a8','#c79a3c','buti',hem=.33,sleeve=.95),low=G('#f3ecdc',ease=.02),vest=G('#6d1f2c','#d9a441','brocade')),
 savitri=dict(skirt=G('#1d6a5c','#f5b52a','buti','#d8342a',r=.36),top=G('#d8342a','#f5b52a','buti','#e08a18',hem=.5,sleeve=.5),veil=G('#c92b22','#ffe9b8','bandhani','#e08a18')),
 harish=dict(suit=G('#b9a274')),
 bhola=dict(top=G('#4f7f86',hem=.4,sleeve=.5),low=G('#e6dcc6',ease=.03)))
