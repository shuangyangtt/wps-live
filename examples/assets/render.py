"""把行星贴图渲染成带光影的球体（透明底 PNG）。贴图：Solar System Scope，CC BY 4.0，基于 NASA 影像。"""
import numpy as np, os, sys
from PIL import Image, ImageFilter
from concurrent.futures import ProcessPoolExecutor
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures/'); O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'planets/'); os.makedirs(O,exist_ok=True)
def tex(f): return np.asarray(Image.open(T+f).convert('RGB'),float)/255
def samp(t,u,v):
    h,w=t.shape[:2]; x=(u%1)*w-.5; y=np.clip(v*h-.5,0,h-1.001); x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=(x-x0)[...,None]; fy=(y-y0)[...,None]
    a=t[y0,x0%w]*(1-fx)+t[y0,(x0+1)%w]*fx; b=t[y0+1,x0%w]*(1-fx)+t[y0+1,(x0+1)%w]*fx; return a*(1-fy)+b*fy
def sphere(t,R,S,tilt=0,lon=0,light=(-.55,.45,.7),amb=.035,nod=.15,emit=False):
    c=(S-1)/2; Y,X=np.mgrid[0:S,0:S]; x=(X-c)/R; y=(c-Y)/R; r2=x*x+y*y; z=np.sqrt(np.clip(1-r2,0,1))
    a=np.radians(tilt); x1=x*np.cos(a)+y*np.sin(a); y1=-x*np.sin(a)+y*np.cos(a); y2=y1*np.cos(nod)-z*np.sin(nod); z2=y1*np.sin(nod)+z*np.cos(nod)
    u=np.arctan2(x1,z2)/(2*np.pi)+.5+lon; v=np.arccos(np.clip(y2,-1,1))/np.pi; c3=samp(t,u,v)
    if emit: s=(.75+.25*z)[...,None]; c3=np.clip(c3*1.15*s+.05,0,1)
    else:
        L=np.array(light)/np.linalg.norm(light); d=np.clip(x*L[0]+y*L[1]+z*L[2],0,1); c3=np.clip(c3*((d**.8)*(1.02 if t is not None and t.mean()>.55 else 1.2)+amb)[...,None],0,1)
    al=np.clip((1-np.sqrt(r2))*R+.5,0,1); return c3,al
def glow(R,S,col,k,amt,side=True):
    c=(S-1)/2; Y,X=np.mgrid[0:S,0:S]; d=np.sqrt((X-c)**2+(Y-c)**2)/R; g=np.where(d>=.97,np.exp(-(d-.97)*k),0)*amt
    if side: g*=np.clip(.25+.75*(-(X-c)*.6+(c-Y)*.5)/(R*d+1e-6)+.2,0,1)
    edge=np.clip((S/2/R-d)/(S/2/R-1),0,1); return np.array(col),g*edge
def over(c1,a1,c2,a2):
    a=a1+a2*(1-a1); return (c1*a1[...,None]+c2*(a2*(1-a1))[...,None])/np.maximum(a,1e-6)[...,None],a
def save(n,c,a): Image.fromarray((np.dstack([np.clip(c,0,1),np.clip(a,0,1)])*255+.5).astype('uint8'),'RGBA').save(O+n+'.png',optimize=True)
P={'mercury':('2k_mercury.jpg',0,.1,None),'venus':('2k_venus_atmosphere.jpg',3,.3,(1,.85,.55)),'earth':('2k_earth_daymap.jpg',-23,.78,(.45,.7,1)),'mars':('2k_mars.jpg',-25,.45,(1,.6,.4)),'jupiter':('2k_jupiter.jpg',-3,.2,None),'uranus':('2k_uranus.jpg',-82,0,(.6,.95,1)),'neptune':('2k_neptune.jpg',-28,.3,(.4,.6,1)),'moon':('2k_moon.jpg',0,.5,None)}
def one(n):
    if n=='sun':
        S=1100;R=360;c,a=sphere(tex('2k_sun.jpg'),R,S,emit=True); gc,ga=glow(R,S,(1,.55,.12),3.2,.95,False); c,a=over(c,a,np.broadcast_to(gc,c.shape),ga); save(n,c,a); return n
    if n=='saturn':
        S=2000;R=420;t=tex('2k_saturn.jpg'); inc=.36; tilt=-20; c,a=sphere(t,R,S,tilt,.2,nod=inc)
        ring=np.asarray(Image.open(T+'ring.png').convert('RGBA'),float)/255; line=ring[ring.shape[0]//2]
        k=(S-1)/2;Y,X=np.mgrid[0:S,0:S];x=(X-k)/R;y=(k-Y)/R;q=np.radians(tilt);x1=x*np.cos(q)+y*np.sin(q);y1=-x*np.sin(q)+y*np.cos(q)
        zz=-y1/np.sin(inc); r=np.sqrt(x1**2+zz**2); i=(r-1.239)/(2.27-1.239)*(len(line)-1); ok=(i>=0)&(i<len(line)-1); s=line[np.clip(i,0,len(line)-1).astype(int)]
        L=np.array((-.55,.45,.7));L/=np.linalg.norm(L); 
        px,py,pz=x,y,np.where(True,zz*np.cos(inc),0); b=px*L[0]+py*L[1]+pz*L[2]; perp=np.sqrt(np.clip(px**2+py**2+pz**2-b**2,0,None)); sh=np.where((b<0)&(perp<1),.12,1)
        rc=s[...,:3]*1.1*sh[...,None]; ra=s[...,3]*ok*.95; front=zz>0
        c,a=over(c,a,rc,ra*(~front)); c,a=over(rc,ra*front,c,a); save(n,c,a); return n
    f,tl,lo,atm=P[n]; S=1000;R=440; t=tex(f)
    if n=='earth': cl=tex('2k_earth_clouds.jpg'); cl=np.asarray(Image.fromarray((cl*255).astype('uint8')).resize((t.shape[1],t.shape[0])),float)/255; t=t*1.1*(1-cl*.85)+cl*.85
    c,a=sphere(t,R,S,tl,lo)
    if atm: gc,ga=glow(R,S,atm,26,.55); c,a=over(c,a,np.broadcast_to(gc,c.shape),ga)
    save(n,c,a); return n
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: print(list(e.map(one,['sun','saturn',*P])))
    im=Image.open(T+'2k_stars_milky_way.jpg').convert('RGB').resize((2048,1024)).crop((114,0,1934,1024)); im=im.point(lambda v:int(min(255,v*1.25))); im.save(O+'bg.jpg',quality=88)
