from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
from copy import deepcopy
from lxml import etree as E
import ast,csv,json,hashlib,os,re
B=Path(r'D:\工作\2.均匀性研究')
S=B/'01_论文稿件与投稿'/'投稿稿件与期刊模板'/'γ辐射场空间均匀性与体积平均效应的蒙特卡罗研究00_敏感区数据修订版_20261130.docx'
O=S.with_name('γ辐射场空间均匀性与体积平均效应的蒙特卡罗研究00_球形参考值对比修订版_20261130.docx')
DATA=B/'04_后处理数据与分析'/'五种真实敏感区_中心体积平均表_20261130'
QA=B/'08_历史验证与排版检查'/'球形参考值对比修订_QA_20261130'
QA.mkdir(parents=True,exist_ok=True)
FIG=B/'04_后处理数据与分析'/'论文重绘图件_20261201'
FIG.mkdir(parents=True,exist_ok=True)
plot_labels=['25.4×25.4×25.4 mm', '13×13×20 mm', '38×38×25 mm', 'Ø25.4×25.4 mm', 'Ø76.2×76.2 mm', '1 L sphere (Ø124.07 mm)']
os.environ['MPLCONFIGDIR']=str(QA/'matplotlib')
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
center=read(DATA/'中心体积平均_原始均值与系数.csv')
scan=read(DATA/'定位偏差'/'数据'/'五种敏感区及等效球_水平竖直定位偏差.csv')
names=list(dict.fromkeys(r['model'] for r in center));labels=['D3S','C12137','C12137-01','44-2','6150AD-b/H','1 L sphere']
ref={d:next(float(r['Kmean_Gy_per_source_photon']) for r in center if int(r['distance_m'])==d and '1 L' in r['model']) for d in [1,2,3]}
comparisons=[]
for name in names[:-1]:
    for d in [1,2,3]:
        r=next(r for r in center if r['model']==name and int(r['distance_m'])==d)
        mean=float(r['Kmean_Gy_per_source_photon'])
        comparisons.append(dict(model=name,distance_m=d,instrument_mean_Gy_per_source_photon=mean,
            sphere_mean_Gy_per_source_photon=ref[d],mean_over_sphere=mean/ref[d],
            deviation_from_sphere_pct=100*(mean/ref[d]-1)))
with (QA/'五种仪器与1L等效球平均值比较.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(comparisons[0]));w.writeheader();w.writerows(comparisons)

# Match Figure 2: Arial text, plain white panels, thin lines, English axis labels,
# subtle grids and simple source-distance titles. No markers or shaded bands.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'font.family':'Arial','font.size':9,'axes.unicode_minus':False,
    'axes.linewidth':.6,'xtick.major.width':.6,'ytick.major.width':.6,
    'pdf.fonttype':42,'svg.fonttype':'none'})
colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#333333']
styles=['-','--','-.',':',(0,(5,1,1,1)),'-']
fig,axs=plt.subplots(2,3,figsize=(6.5,4.6),layout='constrained',sharey=True)
for row,dr in enumerate(['水平x','竖直z']):
    for col,d in enumerate([1,2,3]):
        ax=axs[row,col]
        for j,name in enumerate(names):
            rr=[r for r in scan if r['model']==name and int(r['distance_m'])==d and r['direction']==dr and r['status']=='valid']
            ax.plot([int(r['offset_cm']) for r in rr],[float(r['position_bias_pct']) for r in rr],
                color=colors[j],ls=styles[j],lw=.85,label=plot_labels[j])
        ax.set(xlim=(-10*d,10*d),ylim=(-60,5),xticks=[-10*d,-5*d,0,5*d,10*d],yticks=[-60,-40,-20,0],
            xlabel=('Horizontal' if row==0 else 'Vertical')+' offset (cm)',
            ylabel='Relative change (%)' if col==0 else '')
        if row==0:ax.set_title(f'{d} m',fontsize=9)
        ax.tick_params(labelsize=8);ax.grid(alpha=.2,lw=.45)
handles,leg=axs[0,0].get_legend_handles_labels();fig.legend(handles,leg,loc='outside lower center',ncol=3,fontsize=7.5,framealpha=.9,edgecolor='#cccccc')
for ext in ['png','pdf','svg']:fig.savefig(FIG/f'图3_定位偏差_敏感体尺寸图例.{ext}',dpi=320,bbox_inches='tight')
plt.close(fig)

NS={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main','r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
    'wp':'http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing','a':'http://schemas.openxmlformats.org/drawingml/2006/main',
    'm':'http://schemas.openxmlformats.org/officeDocument/2006/math'}
with ZipFile(S) as z:parts={n:z.read(n) for n in z.namelist()}
root=E.fromstring(parts['word/document.xml']);body=root.find('w:body',NS);blocks=list(body);tables=body.findall('w:tbl',NS);log=[]
helper=ast.parse((B/'06_代码与脚本'/'04_论文生成与排版'/'revise_mixed_sensitive_paper_20261130.py').read_text(encoding='utf-8'))
for node in helper.body:
    if isinstance(node,ast.FunctionDef) and node.name in {'q','txt','settext','para','after','style_cell','make_table','keep'}:
        exec(compile(ast.Module(body=[node],type_ignores=[]),'<paper helpers>','exec'))

updates={
4:'为分析球形电离室定值与不同仪器敏感区平均受照量之间的关系，以核工业航测遥感中心1313计量站γ辐射场为对象，研究距源1、2、3 m处的空间均匀性。选取五种仪器，按厂家提供的敏感体尺寸计算平均空气比释动能，并与1 L等效空气球的平均值比较。结果表明，随源距增加，满足中心相对偏差±5%条件的区域面积由293 cm²增至2800 cm²；五种仪器敏感区在束轴中心的平均值与等效球参考值的偏差绝对值均小于0.45%。中心附近的平均值较为稳定，靠近射束边缘时，尺寸较大的敏感区更早出现下降。研究为该γ场的定值和仪器照射位置选择提供参考，也为后续均匀性研究提供基础。',
11:'This study examines the relationship between a spherical reference chamber and the mean irradiation levels over different instrument sensitive regions in the gamma field at Station 1313 of the Nuclear Industry Airborne Survey and Remote Sensing Center. Field uniformity was evaluated at source distances of 1, 2 and 3 m. Sensitive-region dimensions supplied by the manufacturers of five instruments were used to calculate mean air kerma, with the mean value over a 1 L equivalent air sphere as the reference. The area satisfying a centre-relative ±5% criterion increased from 293 to 2800 cm² with source distance. At the beam-axis centre, the absolute deviations of the five regional means from the spherical reference were all below 0.45%. Mean values remained relatively stable near the centre and decreased near the beam edge, with larger sensitive regions showing an earlier decrease. The results provide a reference for field characterization and instrument positioning and a basis for further uniformity studies.',
13:'γ辐射场用于辐射测量仪器的校准和量值传递。场的定值通常采用标准电离室，待校仪器则有不同尺寸和形状的敏感区。当场值随位置变化时，两者即使放在同一参考位置，覆盖区域内的平均场值也可能不同。因此，研究场的均匀性时，需要同时考虑标准电离室和待校仪器的敏感体尺寸，分析它们在同一位置获得的平均照射水平。',
15:'本文研究距源1、2、3 m处的均匀野和均匀性。结合该场采用1 L球形电离室定值的情况，以等体积空气球的平均空气比释动能为参考，比较五种仪器敏感区的平均值，并通过水平和竖直移动分析位置变化的影响。',
22:'源容器为外径58 cm、轴向长46.4 cm的水平圆柱，内部为铅屏蔽体，外侧为5 mm钢壳。出束口外设置六片钨合金光阑，W、Ni、Cu的质量分数分别为89%、7%和4%。每片光阑厚1.5 cm，片间距2 cm，环厚1.5 cm。源至第一片光阑近端的距离为22 cm，内孔全开角为7.4°。光阑之间以铅连接，外侧包覆钢壳。源按点源设置，周围空气腔为边长5 cm的正方体。',
27:'距源1、2、3 m处分别计算10⁹个源光子历史。每处设置71×21×71个网格单元，单元边长1 cm。统计光子注量，并结合各能量的转换系数计算空气碰撞比释动能。转换系数采用NIST干空气质量能量吸收系数[12]：',
31:'在距源1、2、3 m的截面上，以束轴中心网格单元的空气碰撞比释动能K₀(d)为基准，将各单元的计算值除以K₀(d)，得到归一化分布。参照GB/T 12162.2—2025[13]中有效射束面积内比释动能率变化的5%要求，本文以相对中心值的偏差不超过±5%确定均匀野。将合格单元的面积相加，得到均匀野面积；以这些单元相对中心值的最大绝对偏差表示均匀性：',
33:'式中，d为源距，Kᵢ为第i个合格网格单元的空气碰撞比释动能，K₀(d)为截面中心值。U(d)越小，均匀野内各点越接近中心值。每个网格单元的截面积为1 cm²，总宽度按最外侧合格单元的边界计算。',
34:'1.3　仪器参数与平均值比较',
35:'该场采用1 L球形电离室定值。根据PTW 32002的标称敏感体积，设置体积为1000 cm³、半径为6.2035 cm的等效空气球，以其平均空气比释动能作为本研究的参考值。选取Kromek公司的D3S、滨松光子学的C12137和C12137-01、Ludlum Measurements公司的44-2及Automess公司的6150AD-b/H五种仪器，厂家、敏感体尺寸和资料来源见表2。',
36:'表2　五种仪器的厂家与敏感体参数',
37:'Table 2  Manufacturers and sensitive-region dimensions of the five instruments',
39:'仪器摆放时，敏感区中心与束轴参考位置重合，探测面朝向源。两种长方体以正方形面朝源，两种圆柱体以前端面朝源。移动时保持各仪器的朝向不变。',
40:'将敏感区内各网格单元的空气碰撞比释动能，按该单元落在敏感区内的体积加权，得到敏感区平均值：',
42:'式中，Kᵢ为第i个网格单元的空气碰撞比释动能，Vᵢ为该单元落在敏感区内的体积。边界单元按实际覆盖体积计算权重。以1 L等效空气球的平均值K̄ₛ为参考，计算各仪器敏感区平均值K̄ᵥ的相对偏差：',
44:'bᵥ为正时，仪器敏感区平均值高于球形参考值；bᵥ为负时，仪器敏感区平均值较低。所有仪器均采用同一源距下的球形参考值进行比较。',
45:'将各敏感区中心沿水平和竖直方向分别移动，每次移动1 cm。定位偏差按移动后平均值相对该仪器未移动时平均值的变化计算：',
47:'式中，K̄ᵥ(C)和K̄ᵥ(C+Δr)分别为同一敏感区移动前后的平均值。',
52:'图2给出了三个距离的±5%均匀野及通过中心的水平、竖直分布。中心区域变化较小，边缘处迅速下降，水平与竖直曲线基本重合。',
60:'源距由1 m增至2、3 m时，均匀野总宽度由19 cm增至39和59 cm。射束随距离展开，可容纳的仪器尺寸随之增大。',
61:'2.2　与球形参考值的比较',
62:'表4以各源距下1 L等效空气球的平均值为参考，列出了五种仪器敏感区在束轴中心的相对偏差。三个距离下的偏差绝对值均小于0.45%，表明这些敏感区与球形参考体积获得的平均照射水平较为接近。',
63:'表4　五种仪器敏感区平均值相对1 L等效球的偏差',
64:'Table 4  Deviations of the five sensitive-region means from the 1 L sphere mean',
66:'除C12137外，其余四种仪器与球形参考值的偏差绝对值均小于0.07%。C12137的最大偏差为−0.444%。各敏感区覆盖范围不同，计算平均值时各位置的权重也不同。',
67:'2.3　定位偏差',
68:'各仪器在中心附近移动时平均值变化较小，靠近射束边缘后下降（图3）。1 L等效球尺寸较大，平均值较早下降。水平和竖直方向的变化接近。',
70:'图3　五种仪器敏感区与1 L等效球的定位偏差。上排为水平移动，下排为竖直移动，三列依次为1、2、3 m。',
71:'Fig. 3  Positioning deviations of the five sensitive regions and the 1 L sphere. Top: horizontal translation; bottom: vertical translation. Columns correspond to 1, 2 and 3 m.',
79:'源距由1 m增至3 m时，±5%均匀野面积由293 cm²增至2800 cm²。以1 L等效空气球的平均空气比释动能为参考，五种仪器敏感区在束轴中心的平均值偏差绝对值均小于0.45%，说明本场中心位置的平均照射水平较为接近。',
80:'敏感区尺寸对靠近射束边缘时的平均值影响较大，仪器放置应结合均匀野范围及敏感区尺寸确定。本研究为该γ场采用球形电离室定值及不同仪器的照射位置选择提供参考，并为后续均匀性研究提供基础。'
}
for i,t in updates.items():settext(blocks[i],t)
# Remove placement-range material and the manufacturer's entries in the bibliography.
for i in [48,72,73,74,75,76,77]+list(range(99,106)):body.remove(blocks[i])

links=[
 'https://info.kromek.com/hubfs/Brochures/AARM%20A4%20Brochure%20Rev4%20240828.pdf?hsLang=en',
 'https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/c12137_series_kacc1196e.pdf',
 'https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/c12137_series_kacc1196e.pdf',
 'https://ludlums.com/images/product_manuals/M44-2.pdf',
 'https://www.automess.de/assets/documents/en/Prospekt_ADb_E.pdf']
param_rows=[
 ['Kromek（英国）\nD3S','CsI(Tl)','正方体','25.4×25.4×25.4','16.387','产品资料'],
 ['滨松光子学（日本）\nC12137','CsI(Tl)','长方体','13×13×20','3.380','数据手册'],
 ['滨松光子学（日本）\nC12137-01','CsI(Tl)','长方体','38×38×25','36.100','数据手册'],
 ['Ludlum（美国）\n44-2','NaI(Tl)','圆柱体','Φ25.4×25.4','12.870','用户手册'],
 ['Automess（德国）\n6150AD-b/H','有机塑料\n闪烁体','圆柱体','Φ76.2×76.2','347.500','产品手册']]
new_param=make_table(['厂家及型号','敏感体材料','形状','敏感体尺寸/mm','体积/cm³','厂家资料'],param_rows,[2550,1000,800,2050,900,1006])
body.replace(blocks[38],new_param)
rels=E.fromstring(parts['word/_rels/document.xml.rels']);RN='{http://schemas.openxmlformats.org/package/2006/relationships}'
def hyperlink(p,label,url,i):
    rid=f'rIdManufacturerSource{i}'
    rel=E.SubElement(rels,RN+'Relationship');rel.set('Id',rid);rel.set('Type',NS['r']+'/hyperlink');rel.set('Target',url);rel.set('TargetMode','External')
    oldrun=p.find('w:r',NS);rp=deepcopy(oldrun.find('w:rPr',NS)) if oldrun is not None else None
    for x in list(p):
        if x.tag!=q('pPr'):p.remove(x)
    h=E.SubElement(p,q('hyperlink'));h.set('{'+NS['r']+'}id',rid);run=E.SubElement(h,q('r'))
    if rp is not None:run.append(rp)
    else:rp=E.SubElement(run,q('rPr'))
    E.SubElement(rp,q('u')).set(q('val'),'single');E.SubElement(run,q('t')).text=label
for i,(row,url,label) in enumerate(zip(new_param.findall('w:tr',NS)[1:],links,[r[-1] for r in param_rows]),1):
    hyperlink(row.findall('w:tc',NS)[-1].find('w:p',NS),label,url,i)
# The reference chamber's manufacturer is linked in the methods, outside the bibliography.
ptw=para('',blocks[35])
hyperlink(ptw,'PTW 32002','https://www.ptwdosimetry.com/en/products-metrology/spherical-chamber-1-liter-32002/',6)
left,right=txt(blocks[35]).split('PTW 32002',1)
settext(blocks[35],left)
h=ptw.find('w:hyperlink',NS);ptw.remove(h);blocks[35].append(h)
rr=E.SubElement(blocks[35],q('r'));rp=deepcopy(blocks[35].find('w:r/w:rPr',NS))
if rp is not None:rr.append(rp)
E.SubElement(rr,q('t')).text=right

table_rows=[]
for name,label in zip(names[:-1],labels[:-1]):
    vals=[next(r['deviation_from_sphere_pct'] for r in comparisons if r['model']==name and r['distance_m']==d) for d in [1,2,3]]
    table_rows.append([label]+[f'{v:+.3f}'.replace('-','−') for v in vals])
new_comparison=make_table(['仪器','1 m偏差/%','2 m偏差/%','3 m偏差/%'],table_rows,[3000,1768,1768,1770])
body.replace(blocks[65],new_comparison)

# Native editable equation: bV = (mean_V - mean_s) / mean_s * 100%.
def m(s):return '{'+NS['m']+'}'+s
def mr(parent,text):rr=E.SubElement(parent,m('r'));E.SubElement(rr,m('t')).text=text
def sub(parent,base,index,bar=False):
    ss=E.SubElement(parent,m('sSub'));ee=E.SubElement(ss,m('e'))
    if bar:
        bb=E.SubElement(ee,m('bar'));bp=E.SubElement(bb,m('barPr'));E.SubElement(bp,m('pos')).set(m('val'),'top');mr(E.SubElement(bb,m('e')),base)
    else:mr(ee,base)
    mr(E.SubElement(ss,m('sub')),index)
eq=blocks[43];pp=eq.find('w:pPr',NS)
for x in list(eq):
    if x is not pp:eq.remove(x)
if pp is None:pp=E.Element(q('pPr'));eq.insert(0,pp)
for x in pp.findall('w:tabs',NS):pp.remove(x)
tabs=E.SubElement(pp,q('tabs'))
for value,position in [('center','4153'),('right','8306')]:
    tab=E.SubElement(tabs,q('tab'));tab.set(q('val'),value);tab.set(q('pos'),position)
jc=pp.find('w:jc',NS)
if jc is None:jc=E.SubElement(pp,q('jc'))
jc.set(q('val'),'left')
rr=E.SubElement(eq,q('r'));E.SubElement(rr,q('tab'))
om=E.SubElement(eq,m('oMath'));sub(om,'b','V');mr(om,'=');frac=E.SubElement(om,m('f'))
num=E.SubElement(frac,m('num'));sub(num,'K','V',True);mr(num,'−');sub(num,'K','s',True)
sub(E.SubElement(frac,m('den')),'K','s',True);mr(om,'×100%')
rr=E.SubElement(eq,q('r'));E.SubElement(rr,q('tab'));rr=E.SubElement(eq,q('r'));E.SubElement(rr,q('t')).text='（4）'

# Match the position plot's dimensions to Figure 2 and preserve all other images.
blip=blocks[69].find('.//a:blip',NS);rid=blip.get('{'+NS['r']+'}embed');target=next(r.get('Target') for r in rels if r.get('Id')==rid)
parts['word/'+target]=(FIG/'图3_定位偏差_敏感体尺寸图例.png').read_bytes()
from PIL import Image
im=Image.open(FIG/'图3_定位偏差_敏感体尺寸图例.png');cx=int(8306*635);cy=int(cx*im.height/im.width)
for x in blocks[69].findall('.//wp:extent',NS)+blocks[69].findall('.//a:xfrm/a:ext',NS):x.set('cx',str(cx));x.set('cy',str(cy))

for textnode in root.findall('.//w:t',NS):
    if textnode.text:textnode.text=textnode.text.replace('体素','网格单元').replace('公开配置','')
for table in [new_param,new_comparison]:
    rows=table.findall('w:tr',NS)
    for row in rows[:-1]:
        for p in row.findall('w:tc/w:p',NS):keep(p,'keepNext')
# Keep the comparison heading, explanation and numeric table readable as one unit.
keep(blocks[61],'keepNext');keep(blocks[62],'keepLines')
for i in [33,42,56,66]:keep(blocks[i],'keepLines')
for i in [36,37,63,64]:keep(blocks[i],'keepNext')
for i in [67,68]:keep(blocks[i],'keepNext')
keep(blocks[69],'keepNext');keep(blocks[70],'keepNext')

parts['word/document.xml']=E.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
parts['word/_rels/document.xml.rels']=E.tostring(rels,encoding='UTF-8',xml_declaration=True,standalone=True)
with ZipFile(O,'w',ZIP_DEFLATED) as z:
    for name,value in parts.items():z.writestr(name,value)
with ZipFile(S) as z:
    assert all(parts[n]==z.read(n) for n in z.namelist() if n.startswith('word/embeddings/') or n.endswith('.wmf'))
text='\n'.join(txt(p) for p in body.findall('w:p',NS))
for banned in ['公开配置','体素','扫描范围','放置区间','[14]','[15]','[16]','[17]','[18]','[19]','[20]','MCNP']:
    assert banned not in text,banned
assert len(body.findall('w:tbl',NS))==4
assert len(new_param.findall('w:tr',NS))==6
assert max(abs(r['deviation_from_sphere_pct']) for r in comparisons)<.45
(QA/'修订正文.txt').write_text(text,encoding='utf-8-sig')
(QA/'修改记录.json').write_text(json.dumps(dict(source=str(S),source_sha256=hashlib.sha256(S.read_bytes()).hexdigest(),output=str(O),
    changes=log,comparison_formula='100*(instrument_volume_mean/sphere_volume_mean-1)',
    comparison_data=str(QA/'五种仪器与1L等效球平均值比较.csv'),figure_style='Arial, thin lines, white panels, matching Figure 2',
    manufacturer_sources_in_bibliography=False,manufacturer_links=links,raw_transport_unchanged=True),ensure_ascii=False,indent=2),encoding='utf-8')
print('OUTPUT',O);print('MAX_REFERENCE_DEVIATION_PCT',max(abs(r['deviation_from_sphere_pct']) for r in comparisons))
