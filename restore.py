from pathlib import Path
from PIL import Image
from dataio import *
s=Path('talk.mjs').read_text(encoding='utf-8-sig')
for a,b in [('#101010','#102D46'),('#111111','#087870'),('#DDDDDD','#78D8C7'),('#353535','#334F64'),('#EEEEEE','#E1F0EF'),('#F9F9F9','#F0F7F7'),("s.background.fill='#FFFFFF'","s.background.fill='#F7FAFA'"),("'排版/'+fn","fn"),('排版/cover','排版/colorcover'),('106,20,navy,true','106,20,teal,true'),('17,navy,true','17,teal,true'),('16.5,navy,true','16.5,teal,true'),('18,navy,true','18,teal,true'),('63,21,navy,true','63,21,teal,true'),('90,28,navy,true','90,28,teal,true'),('排版/finaldraft','排版/colorDraft'),('排版/check3','排版/colorCheck'),('定稿/时间间隔感知的时序图像扫描与分类_课程汇报.pptx','排版/彩色汇报.pptx')]:
    s=s.replace(a,b)
Path('color.mjs').write_text(s,encoding='utf8')
a=read(sets[0],'TEST')[0][5,0];phi=np.arccos((a-a.min())/np.ptp(a))
g=(np.cos(phi[:,None]+phi[None,:])+1)/2
rgb=np.stack([np.interp(g,[0,.5,1],c) for c in [[12,29,255],[37,161,212],[78,161,105]]],2)
Image.fromarray(rgb.astype('uint8')).resize((960,960),0).save('排版/colorcover.png')
for f in ['scan','matched','freq']:assert np.ptp(np.array(Image.open(f+'.png')).astype(float),axis=-1).max()>50
