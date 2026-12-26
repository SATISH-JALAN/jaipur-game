import sys
from PIL import Image
o,h,*n=sys.argv[1:];I=[Image.open(f'work/{x}.png').convert('RGB') for x in n];I=[i.resize((i.width*int(h)//i.height,int(h))) for i in I];m=Image.new('RGB',(sum(i.width for i in I),int(h)));x=0
for i in I:m.paste(i,(x,0));x+=i.width
m.save(f'work/{o}.jpg',quality=92)
