import numpy as np
from PIL import Image
a=np.fromfile('/home/claude/vec/dustn/dust.raw',np.float32).reshape(3,2048,2048).transpose(1,2,0);im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
O='/home/claude/vec/dustn/'
im.save(O+'dust.webp',quality=84,method=6);im.resize((1024,1024),Image.BOX).save(O+'dust-1k.webp',quality=84,method=6)
h=im.crop((0,0,2048,1024)).split();w=Image.new('L',(1800,600))
for k in range(3):w.paste(h[k].crop((0,0,1024,1024)).resize((600,600)),(k*600,0))
w.save(O+'pv.jpg')
