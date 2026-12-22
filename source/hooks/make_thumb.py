import sys, cv2, numpy as np, cairocffi as cairo
src,out,ep,l1,l2=sys.argv[1:6]; shift=int(sys.argv[6]) if len(sys.argv)>6 else 0
W,H=1080,1920
img=cv2.imread(src); img=cv2.resize(img,(W,H))
if shift: img=cv2.warpAffine(img,np.float32([[1,0,0],[0,1,-shift]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
# punch up: contrast + saturation
hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV).astype(np.float32); hsv[...,1]=np.clip(hsv[...,1]*1.18,0,255)
img=cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR); img=cv2.convertScaleAbs(img,alpha=1.12,beta=-6)
# hide burned-in captions: heavy blur over their band, then a dark gradient
y0,y1=1180,1680; band=img[y0:y1]; img[y0:y1]=cv2.GaussianBlur(cv2.resize(cv2.resize(band,(W//8,(y1-y0)//8)),(W,y1-y0)),(0,0),14)
a=np.zeros(H,np.float32)
for y in range(H):
    if y<980: a[y]=0
    elif y<1220: a[y]=0.97*(y-980)/240
    elif y<1700: a[y]=0.97
    else: a[y]=0.97-0.25*(y-1700)/220
# top darken for the series name
for y in range(0,420): a[y]=max(a[y],0.55*(1-y/420))
img=(img*(1-a[:,None,None])).astype(np.uint8)
# vignette
X,Y=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)); v=np.clip(1-0.35*(X**2*0.8+Y**2*0.5),0,1)
img=(img*v[...,None]).astype(np.uint8)
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
c.select_font_face('Cinzel',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
def text(t,y,size,col,stroke=10,maxw=W-70):
    fs=size; c.set_font_size(fs)
    while c.text_extents(t)[4]>maxw: fs-=2; c.set_font_size(fs)
    x=(W-c.text_extents(t)[4])/2
    c.move_to(x,y); c.text_path(t); c.set_source_rgba(0,0,0,0.95); c.set_line_width(stroke); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
text('NEVER WAKE THE HUMANS',215,64,(0.95,0.76,0.31),8)
# episode pill
c.set_font_size(58); t=f'EPISODE {ep}'; tw=c.text_extents(t)[4]; px,py,pw,ph=(W-tw)/2-34,262,tw+68,84
r=22; c.new_path(); c.arc(px+pw-r,py+r,r,-1.5708,0); c.arc(px+pw-r,py+ph-r,r,0,1.5708); c.arc(px+r,py+ph-r,r,1.5708,3.1416); c.arc(px+r,py+r,r,3.1416,4.7124); c.close_path()
c.set_source_rgb(0.80,0.08,0.10); c.fill(); c.move_to((W-tw)/2,py+62); c.set_source_rgb(1,1,1); c.show_text(t)
text(l1,1395,150,(1,1,1),14)
text(l2,1580,150,(0.95,0.76,0.31),14)
arr=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4); A=arr[...,3:4].astype(np.float32)/255
img=(img*(1-A)+arr[...,:3]*A).astype(np.uint8)
cv2.imwrite(out,img,[cv2.IMWRITE_JPEG_QUALITY,92]); print(out)
