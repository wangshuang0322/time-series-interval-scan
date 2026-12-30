from docx import Document
from docx.shared import Cm,Pt,RGBColor
from docx.oxml import OxmlElement as X
from docx.oxml.ns import qn
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
import re
orig=Document('成果/方案B_时间序列分类实验报告.docx')
src=[p.text for p in orig.paragraphs]
d=Document()
sec=d.sections[0];sec.page_height=Cm(29.7);sec.page_width=Cm(21)
sec.left_margin=sec.right_margin=Cm(2.5);sec.top_margin=sec.bottom_margin=Cm(2.45)
sec.header_distance=sec.footer_distance=Cm(1.4)
black=RGBColor(0,0,0)
def font(r,n=12,b=False,cn='宋体'):
    r.font.name='Times New Roman';r.font.size=Pt(n);r.font.color.rgb=black;r.font.bold=b
    r._element.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),cn)
    return r
for s in ['Normal','Heading 1','Heading 2','Heading 3','Title','Caption','Header','Footer']:
    z=d.styles[s];font(z,12)
    for k in ['w:pBdr','w:spacing']:
        for a in z._element.findall('.//'+qn(k)):a.getparent().remove(a)
    z.font.italic=False
    for name in ['w:asciiTheme','w:hAnsiTheme','w:eastAsiaTheme']:z._element.rPr.rFonts.attrib.pop(qn(name),None)
def para(style='Normal',line=18,space=2,align=3,first=0,keep=False,before=0):
    a=d.add_paragraph(style=style)
    a.alignment=align;f=a.paragraph_format
    f.first_line_indent=Pt(first);f.line_spacing=Pt(line);f.space_after=Pt(space);f.space_before=Pt(before)
    f.keep_with_next=keep;f.widow_control=True
    return a
def txt(a,text,n=12,b=False,cn='宋体'):
    for s in re.split(r'(\[\d+(?:[–-]\d+)?\])',text):
        if not s:continue
        r=font(a.add_run(s),n,b,cn)
        if s.startswith('[') and s.endswith(']'):r.font.superscript=True
    return a
def body(*ids):
    for i in ids:
        t=src[i] if isinstance(i,int) else i
        txt(para(first=21),t,10.5)
def head(t,new=False):
    sub='.' in t[:4];a=para('Heading 2' if sub else 'Heading 1',21 if sub else 24,2,0,0,True,3 if sub else 0)
    a.paragraph_format.page_break_before=new
    txt(a,t,12 if sub else 15,True,'黑体')
def title(t,n=15,b=True):
    txt(para(line=n+9,align=1,keep=True),t,n,b,'黑体' if b else '宋体')
def meta(label,t,n=10.5,ls=16):
    a=para(line=ls,space=4)
    txt(a,label+'　',n,True,'黑体');txt(a,t,n)
def border(a,where,sz):
    z=X('w:'+where);z.set(qn('w:val'),'single');z.set(qn('w:sz'),str(sz));z.set(qn('w:color'),'000000');a.append(z)
def tab(i,name,rows=None,widths=None):
    if rows is None:rows=[[c.text for c in r.cells] for r in orig.tables[i].rows]
    txt(para('Caption',16,2,1,0,True,3),'表 '+str(i+1)+'　'+name,10.5,True)
    t=d.add_table(rows=0,cols=len(rows[0]));t.autofit=False;t.alignment=WD_TABLE_ALIGNMENT.CENTER
    if not widths:widths=[16/len(rows[0])]*len(rows[0])
    for col,w in zip(t.columns,widths):col.width=Cm(w)
    edges=X('w:tblBorders');border(edges,'top',12);border(edges,'bottom',12);t._tbl.tblPr.append(edges)
    for j,row in enumerate(rows):
        rr=t.add_row();tr=rr._tr.get_or_add_trPr();tr.append(X('w:cantSplit'))
        if not j:tr.append(X('w:tblHeader'))
        for k,(val,c) in enumerate(zip(row,rr.cells)):
            c.width=Cm(widths[k]);a=c.paragraphs[0];a.alignment=1
            f=a.paragraph_format;f.line_spacing=Pt(15.5);f.space_after=Pt(0);f.space_before=Pt(0);f.keep_with_next=j<len(rows)-1
            font(a.add_run(val),10.5,j==0,'黑体' if not j else '宋体')
            if j==0:
                e=X('w:tcBorders');border(e,'bottom',6);c._tc.get_or_add_tcPr().append(e)
def fig(n,file,cap):
    a=para(line=18,space=0,align=1,keep=True,before=6);a.paragraph_format.line_spacing=1.
    a.add_run().add_picture('排版/'+file+'.png',width=Cm(14.1 if n in (2,3) else 15.1))
    txt(para('Caption',16,3,1),'图 '+str(n)+'　'+cap,10.5)
def eq(n,parts):
    a=para(line=25,space=2,align=0)
    a.paragraph_format.tab_stops.add_tab_stop(Cm(8),WD_TAB_ALIGNMENT.CENTER)
    a.paragraph_format.tab_stops.add_tab_stop(Cm(15.95),WD_TAB_ALIGNMENT.RIGHT)
    a.add_run('\t');m=X('m:oMath')
    def run(s):
        r=X('m:r');t=X('m:t');t.set(qn('xml:space'),'preserve');t.text=s;r.append(t);return r
    for part in parts:
        if type(part)==str:m.append(run(part));continue
        node=X('m:sSub' if len(part)==2 else 'm:sSubSup')
        for k,s in zip(['e','sub','sup'],part):
            e=X('m:'+k);e.append(run(s));node.append(e)
        m.append(node)
    a._p.append(m);font(a.add_run('\t('+str(n)+')'),11)
a=sec.header.paragraphs[0];a.alignment=1;font(a.add_run('计算机视觉课程论文　　　　　　　　　时间间隔感知的时序图像扫描与分类'),9)
bb=X('w:pBdr');border(bb,'bottom',5);a._p.get_or_add_pPr().append(bb)
a=sec.footer.paragraphs[0];a.alignment=1;z=X('w:fldSimple');z.set(qn('w:instr'),'PAGE');a._p.append(z)
d.core_properties.title=src[0];d.core_properties.author=''
title(src[0],21);title(src[1],14,False);title('姓名 __________　　学号 __________　　班级 __________',11,False)
meta('摘　要','针对时序图像中相同采样间隔的像素分散在不同行的问题，本文设计按间隔扫描的方法，并引入自适应选带和双尺度预测熵加权。基于三个公开数据集、五个随机种子和八种训练配置，共训练 120 个轻量网络。完整模型在用电、轮廓和运动数据上的平均准确率分别为 95.96%、72.80% 和 63.50%。在尺度与融合规则相同的条件下，自适应选带相对固定选带分别变化 −0.17、−0.57 和 +0.50 个百分点。运动任务中两种尺度的预测存在互补性，按间隔扫描与动态选带的收益则随任务而变。',11,17)
meta('关键词','时间序列分类；格拉姆角和场；选择性状态空间模型；自适应选带；预测熵')
title('Lag-Aware Scanning of Time-Series Images for Classification',14)
meta('Abstract','Pixels on a diagonal of a Gramian angular summation field share a common lag. We evaluate lag-ordered scanning, adaptive selection of three out of six diagonals, and entropy-weighted fusion of two resolutions. We train 120 lightweight networks across three datasets, five random seeds and eight configurations. The full model achieves mean accuracies of 95.96% on ItalyPowerDemand, 72.80% on ArrowHead and 63.50% on BasicMotions. With resolution and fusion held constant, adaptive selection changes accuracy by −0.17, −0.57 and +0.50 percentage points, respectively. The two resolutions complement each other on motion data, but the benefit of adaptive selection varies across tasks.')
meta('Keywords','time series classification, Gramian angular summation field, selective state space model, adaptive band selection, predictive entropy')
head('1　引言')
body(8,'像素 (2, 6) 与 (3, 7) 均表示间隔为 4 的关系。若逐行读取，连续输入的间隔通常不同。沿平行于主对角线的方向读取时，模型能连续观察同一间隔的变化。',10)
head('2　时间间隔感知的视觉状态空间模型',True)
head('2.1　格拉姆角和场与间隔采样')
body(14)
eq(1,['G(i, j) = cos(',('φ','i'),' + ',('φ','j'),'),      τ = j − i'])
body(16)
fig(1,'scan','同一组 21 个像素的逐行与按间隔扫描路径（数字表示读取次序）')
head('2.2　扫描顺序与位置还原')
body(20,21)
head('2.3　轻量 Mamba 模块')
body(25)
eq(2,[('h','t'),' = exp(',('Δ','t'),' A) ⊙ ',('h','t−1'),' + ',('Δ','t'),('u','t'),('B','t'),',     ',('y','t'),' = ',('C','t','T'),('h','t'),' + D',('u','t')])
body(27)
head('2.4　自适应选带与双尺度预测',True)
body(30,31,'两个尺度共享模型参数。训练损失为两项交叉熵的算术平均。设类别数为 K，第 s 个尺度对第 k 类的预测概率为 pₛₖ，归一化熵 Hₛ 与尺度权重 wₛ 定义如下。')
eq(3,[('H','s'),' = −∑ₖ ',('p','sk'),' ln(',('p','sk'),') / ln K,     ',('w','s'),' = exp(−3',('H','s'),') / ∑ᵣ exp(−3',('H','r'),')'])
body('推理时将两个尺度的类别概率按式（3）加权求和。熵越低，分支获得的权重越大。等权对照使用相同的一对预测概率，每个尺度权重为 0.5。')
head('3　实验设计')
head('3.1　数据集与任务')
tab(0,'三个数据集的官方划分与样本维度')
body(36)
head('3.2　对照模型与消融设置')
tab(1,'各模型的扫描方式、尺度与决策规则',widths=[2.1,6.2,3.5,4.2])
body(38)
head('3.3　训练参数与评价指标',True)
body(40,41,28)
head('4　分类结果与消融分析')
head('4.1　扫描顺序与候选带数量')
tab(2,'测试准确率的均值与样本标准差（%）',widths=[4.6,3.8,3.8,3.8])
body('表 3 报告五次运行的均值和样本标准差。原序列 1 近邻不含随机训练过程。运动测试集只有 40 条记录，单条记录对应 2.50 个百分点。',46,47)
head('4.2　宏平均 F1',True)
tab(3,'四种扫描配置的宏平均 F1')
body('运动任务中 R 与 F 的准确率同为 63.50%。F 的宏平均 F1 略高于 R，但低于 L。')
head('4.3　双尺度联合训练与预测融合')
body('T 改为 E 后，用电、轮廓、运动分别变化 −0.23、+6.17、+5.00 个百分点，轮廓五次均提高。该比较同时改变训练目标和推理方式，故进一步分开检验两个尺度的输出。')
tab(4,'共享同一组模型参数时各尺度与融合预测的测试准确率',widths=[5.2,3.6,3.6,3.6])
body(54)
head('4.4　固定尺度与融合方式后的选带对照')
body('为排除训练尺度与投票规则的影响，补充训练固定三带的双尺度逐行模型 R₂ 和按间隔模型 L₂。L₂ 与 F 的尺度、扫描顺序和熵权计算相同，区别在于使用固定三带或由打分网络逐样本选带。')
fig(2,'matched','五个种子下固定选带 L₂ 与自适应选带 F 的配对结果（各图纵轴范围不同）')
body(58,'以 R 为参照，F 在轮廓上提高 2.86 个百分点。但改与双尺度逐行模型 R₂ 比较，F 在轮廓上低 0.11 个百分点，在另外两组也未超过 R₂。因此不能把相对单尺度基线的提升全部归因于选带。')
head('5　选带机制与预测可靠性分析',True)
head('5.1　单带类别分离度与选中率')
body('每条带的七个像素及全部通道展平为向量，不含坐标。令 μ 为训练集均值，μₖ 和 nₖ 为第 k 类均值与样本数，以类间和类内离差平方和的比值度量分离度。')
eq(4,['J = ∑ₖ ',('n','k'),' ‖',('μ','k'),' − μ‖² / (∑ₖ ∑(i∈k) ‖',('x','i'),' − ',('μ','k'),'‖² + 10⁻¹²)'])
body('在单尺度 T 上，逐种子计算六条带的训练集分离度与测试集选中率之间的 Pearson 相关系数 r。六条带彼此相关，这里只作描述性比较。')
fig(3,'freq','单尺度模型 T 的选带频率（每条样本选三带，行内百分数之和约为 300%）')
tab(5,'六条候选带的分离度与选中率的 Pearson 相关系数')
body('六选三共有 20 种组合。运动任务平均用到 15.6 种，但平均相关系数接近零。用电模型在种子 11 时多选短间隔，种子 55 时则偏向长间隔。三个数据集的相关系数均跨过零。单带分离度忽略了间隔之间的互补性，因此还需直接干预选带。')
head('5.2　冻结模型后的固定选带干预')
body('加载 15 份末轮权重，分别取各尺度训练集中最常用的组合（并列取最先出现者），强制全部测试样本使用该组合。')
tab(6,'完整模型在正常选带与强制固定选带下的准确率',widths=[2.5,4,4,5.5])
body('强制换带使运动数据的准确率下降 13.00 个百分点。用电组的平均差主要来自种子 55。强制切换会改变已训练模型的输入分布，不能替代从头训练的固定带对照。差值按未取整结果计算。')
head('5.3　预测熵与分支相对正确性',True)
body(75)
tab(7,'分支可靠性相关系数与从等权到熵权的改判次数',widths=[2.5,2.5,4.6,3.1,3.3])
body(76)
head('5.4　轮廓数据中的改判实例')
body('以种子 11 的轮廓模型为例。测试样本 92 与 121 的真实类别均为 1。两条样本都出现尺度间预测冲突，但熵权融合对两个样本产生相反影响。')
import csv, numpy as np
rows=list(csv.DictReader(open('runs/ArrowHead_11.csv')))
cases=[['样本','预测方式','类别 0','类别 1','类别 2','预测类']]
for j in [92,121]:
    r=rows[j-1];w=float(r['fine_weight'])
    u,v=np.array([[float(r[k+str(i)]) for i in range(3)] for k in ['fine','coarse']])
    for tag,q in [('细尺度',u),('粗尺度',v),('等权',(u+v)/2),('熵权',w*u+(1-w)*v)]:
        cases.append([str(j),tag,*[f'{a:.4f}' for a in q],str(q.argmax())])
tab(8,'轮廓测试样本 92 与 121 的预测概率及分类结果',cases,[2,3.5,2.75,2.75,2.75,2.25])
body('样本 92 的细尺度权重由 0.5 升至 0.650，模型从类别 2 改判为类别 1。样本 121 的粗尺度分支给错误类别 2 分配了 0.8268 的概率。其熵较低，获得约 0.533 的权重，最终把原本正确的类别 1 改为类别 2。','置信度能反映预测分布的集中程度，却不能保证预测正确。表 8 中轮廓组有两次纠正和两次新增错误。两种融合方法平均准确率相同，但逐条预测有差异。')
head('6　讨论与结论',True)
body(82,83,84)
head('附录 A　实验复现与结果核验')
body(86,87)
head('参考文献')
refs=['WANG Z, OATES T. Imaging time-series to improve classification and imputation[C]//Proceedings of the 24th International Joint Conference on Artificial Intelligence. 2015. https://arxiv.org/abs/1506.00327.', 'GU A, DAO T. Mamba: Linear-time sequence modeling with selective state spaces[EB/OL]. (2023-12-01)[2026-12-14]. https://arxiv.org/abs/2312.00752.', 'LIU Y, TIAN Y, ZHAO Y, et al. VMamba: Visual state space model[C]//Advances in Neural Information Processing Systems. 2024. https://arxiv.org/abs/2401.10166.']+[f'UCR/UEA. {name}[DS/OL]. [2026-12-14]. https://www.timeseriesclassification.com/description.php?Dataset={name}.' for name in ('ItalyPowerDemand','ArrowHead','BasicMotions')]+['sktime developers. Time series datasets[DS/OL]. [2026-12-14]. https://github.com/sktime/sktime/tree/main/sktime/datasets/data.']
for i,r in enumerate(refs,1):
    a=para(line=15,space=4,align=0,first=-20);a.paragraph_format.left_indent=Pt(20);a.paragraph_format.keep_together=True
    font(a.add_run(f'[{i}]  '+r),10.5)
d.save('定稿/时间间隔感知的时序图像扫描与分类.docx')

