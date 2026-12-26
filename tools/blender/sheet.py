import sys
from PIL import Image
n,c,o=sys.argv[1],int(sys.argv[2]),sys.argv[3];I=[Image.open(f'work/{k}{n}.png').convert('RGB') for k in sys.argv[4:]];w,h=I[0].size
m=Image.new('RGB',(w*c,h*-(-len(I)//c)))
for i,x in enumerate(I):m.paste(x,(i%c*w,i//c*h))
m.save(o)
