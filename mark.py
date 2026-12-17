from PIL import Image,ImageDraw
import fitz
doc=fitz.open('source/pat.pdf')
for j,x,y,h,w in [(6,88.5,585,575/35,756/170),(7,92.5,621,611/40,794/170)]:
 im=Image.open(__import__('io').BytesIO(doc.extract_image(138 if j==6 else 140)['image'])).convert('RGB')
 im=im.crop((70,16,890,int(y+18))).resize((1230,int((y+2)*1.1)))
 d=ImageDraw.Draw(im,'RGBA')
 for i in range(1,169):
  a=1.5*(x+w*i-70);d.line((a,0,a,im.height),(255,0,0,190 if (i-1)%6==0 else 72),1)
  if (i-1)%6==0:d.text((a-4,im.height-18),str(i),fill='blue')
 for i in range(50,im.height-10,50):
  d.line((0,i,1230,i),(0,0,255,80),1)
  for loc in range(1,1230,320):d.text((loc,i-12),str(i),fill='blue')
 im.save('grid%d.png'%j)
