import sys
from PIL import Image
K=sys.argv[2:];m=Image.new('RGB',(400*3*min(2,len(K)),640*-(-len(K)//2)))
for i,k in enumerate(K):
    for j,x in enumerate(('full','rear','half')):m.paste(Image.open(f'work/{k}_{x}.png').convert('RGB'),((i%2*3+j)*400,i//2*640))
m.save(sys.argv[1])
