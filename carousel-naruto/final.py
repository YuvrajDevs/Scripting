import sys, numpy as np, cv2
from PIL import Image, ImageFilter
from scipy import ndimage as nd
W,H=1080,1350
GX,GB,GH,KX,KB,KH=map(int,sys.argv[1:7])
g=np.array(Image.open('guy.jpg').convert('RGB'))
ag=np.array(Image.open('guy_cut.png'))[...,3]/255.; aa=np.array(Image.open('guy_a.png'))[...,3]/255.
fill=nd.binary_erosion(nd.binary_fill_holes(nd.binary_closing(ag>0.3,iterations=4)),iterations=1)
m=np.maximum(ag,fill*1.)*np.clip(aa*1.5,0,1)
guy=Image.fromarray(np.dstack([g,(nd.gaussian_filter(m,.7)*255).astype(np.uint8)]),'RGBA').transpose(Image.FLIP_LEFT_RIGHT)
kak=Image.open('kak_a.png').transpose(Image.FLIP_LEFT_RIGHT)
me=Image.open('me.jpg').convert('RGB'); mc=Image.open('me_cut.png')
box=(0,248,480,848)
# better upscale: 2-step lanczos + edge-preserving denoise + sharpen
def up(im):
    a=cv2.resize(np.array(im),(W,H),interpolation=cv2.INTER_LANCZOS4)
    a=cv2.bilateralFilter(a,5,18,5)
    return Image.fromarray(a).filter(ImageFilter.UnsharpMask(1.6,90,2))
mask=(np.array(mc)[...,3]>20).astype(np.uint8)*255
plate=cv2.inpaint(np.array(me)[...,::-1],cv2.dilate(mask,np.ones((15,15),np.uint8)),25,cv2.INPAINT_TELEA)[...,::-1]
bg=up(Image.fromarray(np.ascontiguousarray(plate)).crop(box))
person=up(me.crop(box)); fa=nd.gaussian_filter(np.array(mc.crop(box).resize((W,H),Image.LANCZOS))[...,3]/255.,0.6)
def layer(im,x,bottom,h,side):
    im=im.crop(im.getbbox()); s=h/im.height; im=im.resize((int(im.width*s),h),Image.LANCZOS)
    a=np.array(im).astype(float); xs=np.linspace(0,1,im.width); ys=np.linspace(0,1,im.height)[:,None]
    f=((1.05-.15*xs) if side=='l' else (.9+.15*xs))[None,:]*(1.03-.14*ys)
    rgb=a[...,:3]/255.*f[...,None]; lum=rgb@[.299,.587,.114]
    rgb=lum[...,None]+(rgb-lum[...,None])*.85
    rgb=np.clip(rgb*[1.04,.98,.9]*.94+[.03,.02,.01],0,1)
    im=Image.fromarray(np.dstack([rgb*255,a[...,3]]).astype(np.uint8),'RGBA').filter(ImageFilter.GaussianBlur(.6))
    L=Image.new('RGBA',(W,H),(0,0,0,0)); L.paste(im,(x,bottom-h)); return L
Lg=layer(guy,GX,GB,GH,'r'); Lk=layer(kak,KX,KB,KH,'l')
base=np.array(bg).astype(float)
for L,dx in((Lg,26),(Lk,-20)):
    s=nd.gaussian_filter(nd.shift(np.array(L)[...,3]/255.,(18,dx),order=0),20)*.36
    base*=(1-s)[...,None]
out=Image.fromarray(base.astype(np.uint8)).convert('RGBA')
out=Image.alpha_composite(out,Lk)
o=np.array(out).astype(float)
ca=np.array(Lk)[...,3]/255.
ps=nd.gaussian_filter(fa,14)*(1-fa)*ca*.45          # you cast shadow on them
o[...,:3]*=(1-ps)[...,None]
p=np.array(person).astype(float)
o[...,:3]=o[...,:3]*(1-fa[...,None])+p*fa[...,None]
ga=np.array(Lg)[...,3]/255.
gs=nd.gaussian_filter(nd.shift(ga,(16,-22),order=0),16)*(1-ga)*fa*.5
o[...,:3]*=(1-gs)[...,None]
gl=np.array(Lg).astype(float)
o[...,:3]=o[...,:3]*(1-ga[...,None])+gl[...,:3]*ga[...,None]
yy,xx=np.mgrid[0:H,0:W]; v=1-.18*(((xx-W/2)/(W/1.2))**2+((yy-H/2.2)/(H/1.2))**2)
o=o[...,:3]*v[...,None]+np.random.default_rng(1).normal(0,2.5,(H,W,1))
Image.fromarray(np.clip(o,0,255).astype(np.uint8)).save('slide1.jpg',quality=97)
