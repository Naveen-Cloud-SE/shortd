import sys, subprocess, numpy as np, cv2, cairocffi as cairo, json
src, a, b, l1, l2, boom, whoosh, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5], sys.argv[6], sys.argv[7], sys.argv[8]
import os; BV=os.environ.get('BV','0.8')
W,H,FPS=1080,1920,30; d=b-a; n=int(round(d*FPS))
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-i',src,'-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W,3)
def text_layer(scale, alpha):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s)
    # dark band so the words read on any shot
    g=cairo.LinearGradient(0,170,0,720); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(0.25,0,0,0,0.55*alpha); g.add_color_stop_rgba(0.8,0,0,0,0.55*alpha); g.add_color_stop_rgba(1,0,0,0,0)
    c.rectangle(0,170,W,550); c.set_source(g); c.fill()
    c.select_font_face('Cinzel',cairo.FONT_SLANT_NORMAL,cairo.FONT_WEIGHT_BOLD)
    for txt,y,col,size in [(l1,365,(1,1,1),112),(l2,515,(0.95,0.76,0.31),112)]:
        fs=size; c.set_font_size(fs)
        while c.text_extents(txt)[4]>W-90: fs-=2; c.set_font_size(fs)
        c.save(); c.translate(W/2,y-fs*0.35); c.scale(scale,scale); c.translate(-W/2,-(y-fs*0.35))
        e=c.text_extents(txt); x=(W-e[4])/2
        c.move_to(x,y); c.text_path(txt); c.set_source_rgba(0,0,0,0.9*alpha); c.set_line_width(14); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
        c.set_source_rgba(*col,alpha); c.fill(); c.restore()
    arr=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)
    return arr[:,:,:3].copy(), arr[:,:,3:4].astype(np.float32)/255
cache={}
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p',out+'.tmp.mp4'],stdin=subprocess.PIPE)
rng=np.random.default_rng(3)
for i,f in enumerate(fr):
    t=i/FPS; p=t/d
    z=1.0+0.08*(1-(1-p)**2)                      # punch-in
    sh=max(0,1-t/0.25); dx,dy=(rng.uniform(-1,1,2)*14*sh)  # impact shake
    M=np.float32([[z,0,(1-z)*W/2+dx],[0,z,(1-z)*H/2+dy]])
    img=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    img=cv2.addWeighted(img,1.12,img,0,-8)        # a touch more contrast
    k=min(1,t/0.14); sc=round(1.35-0.35*(1-(1-k)**3),3); al=round(min(1,t/0.08),2)
    if (sc,al) not in cache: cache[(sc,al)]=text_layer(sc,al)
    rgb,A=cache[(sc,al)]
    img=(img*(1-A)+rgb[:,:,::-1][:,:,::-1]*A).astype(np.uint8) if False else (img*(1-A)+rgb*A).astype(np.uint8)
    if t<0.06: img=cv2.addWeighted(img,0.4,np.full_like(img,255),0.6,0)        # flash on the hit
    if d-t<0.12: q=1-(d-t)/0.12; img=cv2.addWeighted(img,1-q*0.85,np.full_like(img,255),q*0.85,0)  # flash into the episode
    enc.stdin.write(img.tobytes())
enc.stdin.close(); enc.wait()
# audio: the original mix for this moment + an impact at 0 + a whoosh into the cut
subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(n/FPS),'-i',src,'-i',boom,'-i',whoosh,'-filter_complex',
 f'[0:a]aresample=48000,volume=1.0[o];[1:a]aresample=48000,volume={BV},atrim=0:2[bm];[2:a]aresample=48000,volume=0.7,adelay={int(max(0,n/FPS-0.45)*1000)}:all=1[wh];'
 f'[o][bm][wh]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89[a]','-map','[a]','-c:a','pcm_s16le','-ar','48000','-ac','2',out+'.wav'],check=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.tmp.mp4','-i',out+'.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',out],check=True)
print('hook',out,n/FPS)
