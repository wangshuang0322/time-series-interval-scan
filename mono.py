from stats import *
from PIL import Image,ImageDraw,ImageFont
def font(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
ink='#000000';teal='#191919';orange='#535353'
def label(x,y,t,n=32,color=ink,anchor='mm'):pen.text((x,y),t,fill=color,font=font(n),anchor=anchor)
im=Image.new('RGB',(1600,600),'white');pen=ImageDraw.Draw(im)
a=read(sets[0],'TEST')[0][5,0];phi=np.arccos((a-a.min())/np.ptp(a))
g=(np.cos(phi[:,None]+phi[None,:])+1)/2
rgb=np.stack([np.interp(g,[0,.5,1],c) for c in [[8,130,251]]*3],2)
im.paste(Image.fromarray(rgb.astype('uint8')).resize((456,456),0),(30,65))
Image.fromarray(rgb.astype("uint8")).resize((960,960),0).save("排版/cover.png")
for c,title in enumerate(['用电测试样本 6 的 GASF','R    按行读取','L    按间隔读取']):
    x=30+535*c
    label(x+228,28,title,33)
    if not c:continue
    pen.rectangle((x,65,x+456,521),fill='#F6F6F6')
    for i in [0,6,12,18,23]:
        pt=9.5+19*i
        pen.line((x+pt,65,x+pt,521),'#DDDDDD',2)
        pen.line((x,65+pt,x+456,65+pt),'#DDDDDD',2)
        label(x+pt,551,str(i),22)
        label(x-23,65+pt,str(i),22)
    loc=[(int(i),int(i)+k) for k in [0,4,10] for i in np.rint(np.linspace(0,23-k,7))]
    if c==1:loc.sort()
    points=[(x+9.5+19*j,74.5+19*i) for i,j in loc]
    pen.line(points,fill='#888888',width=4)
    for i,(a,b) in enumerate(points):
        pen.ellipse((a-15,b-15,a+15,b+15),fill=teal if i not in (0,20) else orange)
        label(a,b-1,str(i+1),19,'white')
label(258,557,'深色为低值，浅色为高值',26)
im.save('排版/scan.png')
im=Image.new('RGB',(1600,610),'white');pen=ImageDraw.Draw(im)
for ix,(d,title) in enumerate(zip(sets,['用电','轮廓','运动'])):
    x=90+ix*530
    label(x+190,36,title,35)
    r=data('matched',d,'entropy_acc','L');f=data('routes',d,'natural')
    lo,hi=[(95,97),(68,79),(50,75)][ix]
    def y(q):return 480-385*(q-lo)/(hi-lo)
    for v in np.linspace(lo,hi,5):
        pen.line((x, y(v),x+370,y(v)),fill='#CCCCCC',width=2)
        label(x-11,y(v),f'{v:.2f}'.rstrip('0').rstrip('.'),24,ink,'rm')
    for i,(u,v) in enumerate(zip(r,f)):
        color=teal if v>u else orange if v<u else '#666666'
        xx=x+44+70*i
        pen.line((xx,y(u),xx,y(v)),color,6)
        pen.rectangle((xx-10,y(u)-10,xx+10,y(u)+10),outline=ink,width=4)
        pen.ellipse((xx-7,y(v)-7,xx+7,y(v)+7),fill=color)
        label(xx,508,str(seeds[i]),25)
label(800,574,'横轴为随机种子，纵轴为测试准确率（%）。空方框为固定选带，实心圆为自适应选带。',29)
im.save('排版/matched.png')
im=Image.new('RGB',(1600,625),'white');pen=ImageDraw.Draw(im)
for ix,(d,title) in enumerate(zip(sets,['用电','轮廓','运动'])):
    label(300+ix*521,38,title,35)
    z=analyze(d)[1]
    for r in range(5):
        label(53+ix*521,110+r*88,str(seeds[r]),24)
        for j in range(6):
            val=z[r,j];x=90+ix*521+74*j;y=69+88*r
            col=tuple(int(a+(b-a)*val/100) for a,b in zip((248,248,248),(0,0,0)))
            pen.rectangle((x,y,x+70,y+83),fill=col)
            label(x+35,y+41,f'{val:.0f}',26,'white' if val>=57 else ink)
    for j in range(6):label(125+ix*521+74*j,539,str(j*2),25)
label(800,595,'列为细尺度间隔，行为随机种子。色块越深，选中该间隔的测试样本占比越高（%）。',29)
im.save('排版/freq.png')

