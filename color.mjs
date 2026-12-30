import fs from 'node:fs'
import path from 'node:path'
import {Presentation,PresentationFile} from '../大作业_初版_改进版/时间分类序列大作业/node_modules/@oai/artifact-tool/dist/artifact_tool.mjs'
import {makeSpeakerNotesParagraphs,finalizePresentation} from 'file:///C:/Users/27327/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.12000/skills/presentations/container_tools/artifact_tool_utils.mjs'
import {defineLayoutSlot,fillLayoutSlot,addSlideNumber} from 'file:///C:/Users/27327/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.12000/skills/presentations/container_tools/native_layout_slots.mjs'
const font='Microsoft YaHei',fontPolicy={basis:'design',families:[font]},p=Presentation.create({slideSize:{width:1280,height:720}})
const navy='#102D46',teal='#087870',white='#FFFFFF',pos=(left,top,width,height)=>({left,top,width,height}),style=(n,color=navy,bold=false)=>({typeface:font,fontSize:n+'pt',bold,color,alignment:'left',verticalAlignment:'middle',insets:{left:0,right:0,top:0,bottom:0}})
let s
function txt(t,x,y,w,h,n=20,c=navy,b=false,name='正文'){
let a=s.shapes.add({name,geometry:'textbox',position:pos(x,y,w,h),fill:'none',line:{style:'solid',width:0,fill:'none'}});a.text=t;a.text.style=style(n,c,b)}
function img(f,x,y,w){s.images.add({blob:fs.readFileSync(f+'.png'),contentType:'image/png',alt:f,position:pos(x,y,w,w)})}
const data='https://www.timeseriesclassification.com/description.php?Dataset=ItalyPowerDemand',paper='https://arxiv.org/abs/1506.00327',exp='课程论文表 3 和表 4，summary.csv、matched.csv'
function note(c,...sources){s.speakerNotes.text=makeSpeakerNotesParagraphs({cues:[c],sources})}
const master=p.masters.add('Research'),l=p.layouts.add('实验');l.setParentLayoutId(master.id)
const title=defineLayoutSlot(l,{name:'Title',type:'title',index:1,position:pos(68,50,1150,80),style:style(32,navy,true)})
addSlideNumber(master,{position:pos(1180,654,65,38),style:style(13,teal)})
function page(t){s=p.slides.add({layoutId:l.id});s.background.fill='#F7FAFA';fillLayoutSlot(s,title,t)}
function row(i,a,b){let y=174+i*148;txt(a,70,y,300,100,22,teal,true);txt(b,375,y,820,100,20)}
function table(rows,y,h,sz=18){
let v=rows.map(a=>a.split('|')),z=s.tables.add({rows:v.length,columns:v[0].length,left:70,top:y,width:1130,height:h,values:v})
v.forEach((r,i)=>r.forEach((a,j)=>{let c=z.getCell(i,j);c.fill=i?(i%2?'#E1F0EF':'#F0F7F7'):navy;c.text.style={...style(sz,i?navy:white,!i),alignment:'center'}}))}
const mamba='https://arxiv.org/abs/2312.00752',vm='https://arxiv.org/abs/2401.10166',base='课程论文第 2 节，model.py',ref='课程论文第 5 节，bands.csv、routes.csv、summary.csv'
function plate(fn,y,w,h,alt){s.images.add({blob:fs.readFileSync(fn+'.png'),contentType:'image/png',alt,position:pos((1280-w)/2,y,w,h)})}
function lead(t){txt(t,70,140,1140,81,19,'#334F64')}
function end(t){txt(t,70,543,1145,106,20,teal,true)}
s=p.slides.add();s.background.fill='#102D46';img('排版/colorcover',560,0,720)
txt('计算机视觉课程汇报',54,90,470,60,19,'#78D8C7')
txt('时间间隔感知的\n时序图像扫描与分类',54,202,501,188,41,white,true,'Title')
txt('轻量 Mamba 模型的选带与融合实验',54,433,494,80,20,white,false,'Subtitle')
note('同一组像素换个顺序交给模型，它会判得更准吗？右侧图像来自用电测试集第 6 条日负荷曲线。',paper,data)
page('同一组像素，按行读和按间隔读有什么区别？')
txt('格拉姆角和场（GASF）用像素表示两点关系。平行于主对角线的像素具有相同间隔。',70,135,1150,83,18)
plate('scan',240,990,371,'用电测试样本 6 上的两种真实扫描次序')
txt('两条路径读取相同的 21 个像素。数字表示读取顺序，模型输出按原位置还原。',74,614,1120,61,17,teal,true)
note('例如 (2, 6) 与 (3, 7) 的位置差均为 4。右图先沿同一间隔连续扫描，再切换到下一条带。',paper,'课程论文图 1')
page('模型如何选择间隔并合并两个尺度的预测？')
row(0,'候选间隔','把序列分别池化到 24 点和 12 点。各取六条对角带，每条等距采样七个位置。')
row(1,'自适应选带','共享打分网络选出得分最高的三条带。轻量 Mamba 模块按间隔顺序读取 21 个位置，逐步更新状态。')
row(2,'双尺度融合','两个尺度共享模型参数。先让它们分别预测，再让预测熵较低的分支获得较高权重。')
note('完整模型使用 PyTorch 实现的选择性状态更新。输入决定步长、写入和读出参数。六带都要打分，因此扫描长度减半并不代表运行时间减半。',mamba,vm,base)
page('轻量 Mamba 如何利用前面读过的像素？')
lead('每读到一个像素，模型都根据当前输入决定保留多少历史信息、写入什么内容。')
txt('当前状态  =  保留的历史状态  +  当前输入写入的信息',70,269,1150,90,28,teal,true)
txt('输入',70,415,173,63,21,teal,true)
txt('每个位置包含各通道的像素值和两个坐标，经线性投影得到 12 维特征。',250,407,953,80,18)
txt('状态更新',70,523,173,63,21,teal,true)
txt('因果卷积提取局部变化。16 个内部通道各维护 4 个状态，扫描时持续传递到下一条带。',250,517,946,88,18)
note('这里使用 PyTorch 自行实现轻量选择性状态更新。当前输入生成步长以及写入、读出参数，扫描次序决定哪些像素先影响状态。程序把每个输出写回原坐标，最后由线性层分类。',mamba,base,'课程论文式（2）')
page('三个任务覆盖用电、图像轮廓和多通道运动信号')
lead('沿用各数据集的官方划分。轮廓数据按空间位置排列，间隔表示位置差。')
table(['数据集','ItalyPowerDemand','ArrowHead','BasicMotions'].map((n,i)=>[n,['任务','日期所属半年','轮廓类别','运动类别'][i],['训练数','67','36','40'][i],['测试数','1,029','175','40'][i],['通道 × 长度','1 × 24','1 × 251','6 × 100'][i]].join('|')),240,253,16)
end('每项任务使用五个随机种子。运动测试集只有 40 条，一条记录就占 2.50 个百分点。')
note('三个任务分别有 2、3、4 个类别。五个种子共享测试集，仅用于衡量训练波动。',data,data.replace('ItalyPowerDemand','ArrowHead'),data.replace('ItalyPowerDemand','BasicMotions'))
page('八种训练配置分别检验扫描、选带和融合')
table(['代号|扫描与选带|尺度长度|决策方法','P|固定三带，无扫描块|24|直接分类','R / L|固定三带，逐行或按间隔|24|直接分类','H / T|全部六带或自选三带|24|按间隔扫描后分类','E / F|按间隔扫描，自选三带|24 和 12|等权或按熵加权','R₂ / L₂|固定三带，逐行或按间隔|24 和 12|按熵加权'],164,343,16)
end('三个数据集共训练 120 次，每次 60 轮。E 与 F 使用同一组预测，只改变融合权重。')
note('先训练六种主配置，再补跑双尺度的两个固定选带对照。采用全批量 AdamW，学习率 0.006，固定用末轮参数。','课程论文表 2，train.py、matched.py')
page('完整模型在用电和运动任务上超过近邻法')
lead('测试准确率为五次运行的平均值。原始序列 1 近邻使用欧氏距离，结果不依赖随机种子。')
table(['模型|用电|轮廓|运动','原始序列 1 近邻|95.53%|80.00%|60.00%','R  逐行扫描|96.17%|69.94%|63.50%','L  按间隔扫描|95.84%|70.06%|65.00%','F  完整模型|95.96%|72.80%|63.50%'],225,293)
end('相对近邻法，完整模型在运动上高 3.50 个百分点，在轮廓上低 7.20 个百分点。')
note('先按任务比较。原始序列保留了轮廓的 251 个采样点，池化到 24 点可能损失局部细节，这仍需单独验证。',exp,'routes.csv 的 raw_1nn 列')
page('只改变扫描顺序，三个任务的结果不一致')
lead('固定三条带、21 个像素和分类头位置，比较按行扫描 R 与按间隔扫描 L。')
table(['准确率变化|用电|轮廓|运动','R  逐行扫描|96.17%|69.94%|63.50%','L  按间隔扫描|95.84%|70.06%|65.00%','L 减 R（百分点）|−0.33|+0.11|+1.50','提高 / 持平 / 下降|2 / 0 / 3|2 / 0 / 3|2 / 1 / 2'],230,285)
end('运动任务的平均提升最大，但五次运行中只有两次提高，另有两次下降。')
note('平均差和胜出次数描述不同问题。还应注意，去掉整个扫描块的 P 在用电上达到 96.68%。',exp)
page('运动任务中，融合结果优于任一尺度单独预测')
lead('使用同一份双尺度模型的输出，区分联合训练和推理时融合的影响。')
table(['读出方式|用电|轮廓|运动','仅细尺度|95.90%|74.29%|59.00%','仅粗尺度|95.02%|69.83%|57.50%','E  等权融合|95.96%|72.80%|63.00%','F  熵权融合|95.96%|72.80%|63.50%'],228,287)
end('轮廓任务的细尺度单独输出达到 74.29%。加入粗尺度后，准确率降至 72.80%。')
note('单尺度自选三带 T 在轮廓上只有 66.63%。双尺度等权比它提高 6.17 个百分点，但联合训练后仅使用细尺度更好。','课程论文表 5，runs 中各任务的 JSON')
page('控制尺度后，自适应选带没有稳定优势')
txt('同为双尺度按间隔扫描和熵权融合，比较固定三带 L₂ 与自选三带 F。各图纵轴范围不同。',70,128,1150,75,18)
plate('matched',208,1024,390,'五个随机种子下的双尺度配对准确率')
txt('相对固定选带，自适应选带在用电、轮廓和运动上分别变化 −0.17、−0.57 和 +0.50 个百分点。',70,602,1140,73,16.5,teal,true)
note('重点看轮廓的种子 22。该次少判对 9 条，所以即便另有三次胜出，平均差仍为负。','课程论文图 2，matched.csv 与 routes.csv')
page('同一批用电样本，不同种子选出的间隔差异很大')
txt('三组数据中，选中率与单带类别分离度的平均相关系数为 0.077、−0.192 和 −0.017。',70,133,1150,85,18)
plate('freq',219,998,390,'每个数据集的间隔选中比例热图')
txt('用电模型在种子 11 时偏好短间隔，在种子 55 时转向长间隔。',70,610,1150,60,18,teal,true)
note('每行选中率相加约为 300%。每个种子只有六个相关计算点，且不是独立观察，所以只作描述。','课程论文图 3、表 6',ref)
page('训练后强制固定选带，运动准确率下降 13 个百分点')
lead('冻结网络参数，把每个尺度的选带结果统一替换为训练集中最常出现的组合。')
table(['测试方式|用电|轮廓|运动','正常选带|95.96%|72.80%|63.50%','强制固定选带|93.68%|64.69%|50.50%','下降（百分点）|2.27|8.11|13.00'],240,256)
end('已训练的模型依赖自己的选择。要判断选带方法是否更好，还要与从头训练的固定带模型比较。')
note('用电数据的平均差主要来自种子 55。临时换带改变了模型熟悉的输入分布，不能把 13 个百分点解释成相对固定网络的增益。差值按未取整数计算。',ref)
page('按预测熵加权，只改变了少数样本的类别')
lead('比较细、粗尺度的熵差与判对情况。正相关表示较低的熵倾向于对应更可靠的预测。')
table(['数据|平均相关系数|纠正数|新增错误|改判总数','用电|0.195|0|0|0','轮廓|0.012|2|2|4','运动|0.221|2|1|3'],240,252)
end('合计五个种子，运动任务净增一次正确预测。用电与轮廓的正确总数保持不变。')
note('二分类中，如果两个尺度意见相反，等权平均已偏向概率离 0.5 更远的分支。熵权继续偏向这一分支，无法翻转原来的决定。','课程论文表 8，summary.csv')
page('两条轮廓样本，一次纠正和一次新增错误')
lead('种子 11 下，两条测试样本的真实类别均为 1。表中列出决定结果的两个类别的预测概率。')
table(['样本编号|融合方式|类别 1 概率|类别 2 概率|预测类别','92|等权|0.4340|0.4551|2','92|熵权|0.5023|0.4128|1','121|等权|0.4979|0.4957|1','121|熵权|0.4763|0.5177|2'],226,286)
end('样本 121 的粗尺度分支对错误类别 2 给出 82.68% 的概率，熵权进一步放大了这个错误。')
note('样本 92 的细尺度权重达到 0.650，纠正了误判。两个案例提醒我们，低熵只表示概率集中。表中未列类别 0。','课程论文表 9，runs/ArrowHead_11.csv')
page('最清楚的收益来自运动任务的双尺度融合')
row(0,'扫描顺序','相同的 21 个像素按间隔读取，运动任务平均提高 1.50 个百分点，但在不同种子下有升有降。')
row(1,'选带方式','自适应模型确实为不同样本选择不同的带。与同条件训练的固定带模型相比，准确率没有稳定提升。')
row(2,'后续验证','运动任务中，等权融合比仅细尺度高 4.00 个百分点。下一步可在独立划分上验证这一收益是否稳定。')
note('结论限定在三个小样本数据集及其官方划分。五个种子仅反映训练波动，不能代替五个独立测试集。','课程论文第 4 至 6 节',paper,mamba,vm)

const root=process.cwd(),dir='C:/Users/27327/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.12000/skills/presentations/container_tools',candidatePath=path.resolve('排版/colorDraft.pptx')
for(let name of ['排版','定稿'])fs.mkdirSync(name,{recursive:true})
await (await PresentationFile.exportPptx(p)).save(candidatePath)
await finalizePresentation({workspaceDir:root,candidatePath,finalPath:path.resolve('排版/彩色版/彩色汇报.pptx'),pythonExecutable:'C:/Users/27327/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',integrityValidatorPath:dir+'/inspect_presentation_package_integrity.py',layoutValidatorPath:dir+'/inspect_presentation_layout_geometry.py',layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry',...[5,6,7,8,9,12,13,14].flatMap(n=>['--require-native-table-slide',String(n)])],requiredNativeTableOwnerSlides:[5,6,7,8,9,12,13,14],fontPolicy,verifyArtifactToolImport:true,receiptPath:path.resolve('排版/colorCheck.json')})

