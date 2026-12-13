import os
from pathlib import Path
os.environ["MPLCONFIGDIR"]=str(Path(__file__).resolve().parents[1]/"generated/matplotlib")
# -*- coding: utf-8 -*-
"""依据MCNP曲面与栅元卡绘制场地、源装置纵剖面；不修改输入文件。"""
import sys, re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Patch
from matplotlib.colors import ListedColormap, BoundaryNorm

INPUT=Path(__file__).resolve().parents[1]/"inputs/1m/input.i"
OUT=Path(__file__).resolve().parents[1]/"generated/figures"
OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.sans-serif':['Microsoft YaHei'],'axes.unicode_minus':False,'font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
parts=INPUT.read_text().split('\n\n')

def cards(block):
    """把MCNP的续行合并，返回每张卡的完整内容。"""
    result={}; key=None
    for line in block.splitlines():
        if not line.strip() or line.lower().startswith('c'):continue
        if line[0].isspace():result[key]+=' '+line.strip()
        elif line.split()[0].isdigit():
            key=int(line.split()[0]);result[key]=line.split(maxsplit=1)[1]
    return result

surfaces=cards(parts[1]); cellcards=cards(parts[0])
colors=['#ffffff','#f7fbfd','#c0c5cd','#556778','#d49a46']
cmap=ListedColormap(colors);norm=BoundaryNorm(np.arange(-.5,5.5),5)

def section(ymin,ymax,zmin,zmax,ny,nz):
    """在X=160 cm平面逐点判断栅元归属，精确保留孔、铅连接体与钢壳。"""
    ys=np.linspace(ymin,ymax,ny);zs=np.linspace(zmin,zmax,nz)
    Y,Z=np.meshgrid(ys,zs);X=np.full_like(Y,160.)
    cache={}; cells={}
    def surf(number):
        if number in cache:return cache[number]
        words=surfaces[number].split();kind=words[0];v=list(map(float,words[1:]))
        if kind=='px':value=X-v[0]
        elif kind=='py':value=Y-v[0]
        elif kind=='pz':value=Z-v[0]
        elif kind=='cz':value=X*X+Y*Y-v[0]**2
        elif kind=='c/y':value=(X-v[0])**2+(Z-v[1])**2-v[2]**2
        elif kind=='rpp':
            value=np.maximum.reduce([v[0]-X,X-v[1],v[2]-Y,Y-v[3],v[4]-Z,Z-v[5]])
        elif kind=='gq':
            a,b,c,d,e,f,g,h,j,k=v
            value=a*X*X+b*Y*Y+c*Z*Z+d*X*Y+e*Y*Z+f*Z*X+g*X+h*Y+j*Z+k
        else:raise ValueError(kind)
        cache[number]=value;return value
    def cell(number):
        if number in cells:return cells[number]
        material,density,expression=cellcards[number].split(maxsplit=2)
        expression=expression.split('imp:')[0]
        tokens=re.findall(r'#\d+|-?\d+|[():]',expression);pos=0
        # MCNP冒号为并集，空格连接的曲面为交集，#n为第n栅元的补集。
        def union():
            nonlocal pos
            value=intersection()
            while pos<len(tokens) and tokens[pos]==':':
                pos+=1;value=value|intersection()
            return value
        def intersection():
            nonlocal pos
            value=np.ones_like(Y,dtype=bool)
            while pos<len(tokens) and tokens[pos] not in [':',')']:
                t=tokens[pos];pos+=1
                if t=='(':
                    factor=union();assert tokens[pos]==')';pos+=1
                elif t.startswith('#'):factor=~cell(int(t[1:]))
                else:
                    n=int(t);factor=surf(abs(n))<0 if n<0 else surf(n)>0
                value=value&factor
            return value
        result=union();cells[number]=result;return result
    image=np.ones_like(Y,dtype=np.uint8)
    occupied=np.zeros_like(Y,dtype=bool)
    for number in [11,12,13,14,17,18,19]+list(range(20,48)):
        material=int(cellcards[number].split()[0]);mask=cell(number)
        # 相邻曲面上的离散采样点可能落在边界；实体内部不可重叠。
        assert not np.any(occupied&mask), f'overlap cell {number}'
        occupied|=mask;image[mask]=material
    return image

fig,axes=plt.subplots(2,2,figsize=(16,12))
fig.subplots_adjust(left=.06,right=.97,top=.92,bottom=.11,hspace=.30,wspace=.20)
fig.suptitle('圆柱形场地布局与源装置纵剖面示意图',fontsize=21)
ax=axes[0,0]
# 俯视图单位为m，场地轴心为X=Y=0。
ax.add_patch(Circle((0,0),5.8,fc='#dadada',ec='#666666'))
ax.add_patch(Circle((0,0),5.5,fc='white',ec='#444444'))
ax.add_patch(Rectangle((1.31,-2.744),.58,.464,fc=colors[3],ec='black',lw=.6))
ax.add_patch(Rectangle((1.531,-2.28),.138,.19,fc=colors[4],ec='black',lw=.6))
ax.plot(1.6,-2.5,'*',color='#D55E00',ms=10)
ax.annotate('源 S（1.60, −2.50）m',xy=(1.6,-2.5),xytext=(-4.7,-3.8),arrowprops={'arrowstyle':'->'})
ax.annotate('',xy=(1.6,3.0),xytext=(1.6,-2.09),arrowprops={'arrowstyle':'->','color':'#D55E00','lw':1.5})
ax.text(1.8,1.4,'出射方向 +Y',color='#D55E00')
for y,label in [(-1.5,'1 m统计位置'),(.5,'3 m参考位置')]:
    ax.plot([1.05,2.15],[y,y],ls='--',color='#0072B2')
    ax.text(2.3,y,label,va='center',fontsize=9)
ax.annotate('内壁 R=5.50 m\n外壁 R=5.80 m\n混凝土壁厚0.30 m',xy=(-4.4,3.3),xytext=(-1.7,4.0),arrowprops={'arrowstyle':'->'})
ax.plot(0,0,'+',color='black');ax.text(-.15,-.5,'O')
ax.set(xlim=(-6.3,6.3),ylim=(-6.3,6.3),xlabel='X（m）',ylabel='Y（m）',title='（a）场地俯视图：Z=1.50 m')
ax.set_aspect('equal');ax.grid(alpha=.12)

# 通过源轴的场地纵剖面，圆筒侧壁位置由X=160 cm截得，而非直接使用半径。
ax=axes[0,1];inner=np.sqrt(550**2-160**2)/100;outer=np.sqrt(580**2-160**2)/100
ax.add_patch(Rectangle((-outer,-.3),2*outer,5.6,fc='#dadada',ec='#666666'))
ax.add_patch(Rectangle((-inner,0),2*inner,5,fc='white',ec='#444444'))
ax.add_patch(Rectangle((-2.744,1.21),.464,.58,fc=colors[3],ec='black',lw=.6))
ax.add_patch(Rectangle((-2.28,1.431),.19,.138,fc=colors[4],ec='black',lw=.6))
ax.plot(-2.5,1.5,'*',color='#D55E00',ms=10)
ax.plot([-2.5,3.5],[1.5,1.5],ls='-.',color='#D55E00',lw=1)
ax.annotate('源中心高1.50 m',xy=(-2.5,1.5),xytext=(-4.7,2.7),arrowprops={'arrowstyle':'->'})
ax.text(-4.8,4.1,'净高5.00 m\n地面Z=0，顶面Z=5.00 m\n外底面−0.30 m，外顶面5.30 m',fontsize=10)
ax.set(xlim=(-6.1,6.1),ylim=(-.7,5.8),xlabel='Y（m）',ylabel='Z（m）',title='（b）场地纵剖面：X=1.60 m')
ax.set_aspect('equal');ax.grid(alpha=.12)

# 装置与光阑的局部剖面，均用真实比例绘制。
for ax,extent,shape,title in [
    (axes[1,0],(-277,-205,118,182),(1800,1600),'（c）源装置纵剖面：X=160 cm'),
    (axes[1,1],(-229,-208,141.5,158.5),(1800,1450),'（d）六片光阑及铅连接体放大')]:
    y0,y1,z0,z1=extent
    image=section(y0,y1,z0,z1,*shape)
    ax.imshow(image,extent=extent,origin='lower',cmap=cmap,norm=norm,interpolation='nearest',rasterized=True)
    ax.axhline(150,color='#333333',ls='-.',lw=.7)
    ax.set(xlim=(y0,y1),ylim=(z0,z1),xlabel='Y（cm）',ylabel='Z（cm）',title=title)
    ax.set_aspect('equal')

ax=axes[1,0]
# 将六片光阑孔内壁反向延长到各自锥顶；输入尺寸取整使锥顶相差不足0.006 cm。
# 这里标示的是锥面顶点，在纵剖面上表现为上下孔壁延长线的交点。
for inner,front in [(131,-228),(137,-224.5),(143,-221),(149,-217.5),(155,-214),(161,-210.5)]:
    coef=list(map(float,surfaces[inner].split()[1:]))
    cone_slope=np.sqrt(-coef[1])
    vertex_y=-coef[7]/(2*coef[1])
    line_y=np.linspace(vertex_y,front,200)
    for sign in [-1,1]:
        ax.plot(line_y,150+sign*cone_slope*(line_y-vertex_y),ls='--',color='#0072B2',lw=.9,zorder=5)
ax.plot(vertex_y,150,'o',color='#0072B2',ms=4,zorder=6)
ax.annotate('孔壁延长线交点（锥顶）\nY≈−273.08 cm，Z=150 cm\n距源后方约23.08 cm；半开角3.70°',
            xy=(vertex_y,150),xytext=(-274,157),
            arrowprops={'arrowstyle':'->','color':'#0072B2'},fontsize=8,color='#0072B2',zorder=7)
ax.plot(-250,150,'*',color='#D55E00',ms=11)
ax.annotate('源（160, −250, 150）cm\n5×5×5 cm空气腔',xy=(-250,150),xytext=(-270,135),arrowprops={'arrowstyle':'->'},fontsize=10)
ax.annotate('空气出射通道',xy=(-237,151.9),xytext=(-248,164),arrowprops={'arrowstyle':'->'},fontsize=9)
ax.annotate('六片钨合金光阑',xy=(-217,154),xytext=(-224,169),arrowprops={'arrowstyle':'->'},fontsize=9)
ax=axes[1,1]
for i in range(6):
    y=-228+3.5*i
    ax.text(y+.75,157.45,str(i+1),ha='center',fontweight='bold')
ax.annotate('第1片入口内径5.830 cm',xy=(-228,152.915),xytext=(-226.7,155.6),arrowprops={'arrowstyle':'->'},fontsize=8)
ax.annotate('第6片出口\n内径8.287 cm\n外径11.287 cm',xy=(-209,154.1435),xytext=(-216,149.2),arrowprops={'arrowstyle':'->'},fontsize=8)
# 局部放大图保留光阑序号，去掉各片位置数字及Y方向的坐标刻度。
ax.set_xticks([])
legend=[Patch(facecolor=colors[i],edgecolor='#777777',label=name) for i,name in [(1,'空气'),(2,'铅'),(3,'钢'),(4,'钨合金')]]
legend.append(Patch(facecolor='#dadada',edgecolor='#777777',label='混凝土（场地图）'))
fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.5,.052),ncol=5,frameon=False,fontsize=11)
# 不再绘制图片底部的说明段落；保留材料图例，便于识别剖面。

from matplotlib.text import Text
mapping={'1 m统计位置': '1 m', '3 m参考位置': '3 m', '5×5×5 cm空气腔': 'Air cavity: 5 × 5 × 5 cm', '六片钨合金光阑': 'Six W-alloy diaphragms', '内壁 R=5.50 m': 'Inner R = 5.50 m', '外壁 R=5.80 m': 'Outer R = 5.80 m', '混凝土壁厚0.30 m': 'Concrete: 0.30 m', '内径8.287 cm': 'ID 8.287 cm', '外径11.287 cm': 'OD 11.287 cm', '净高5.00 m': 'Clear height: 5.00 m', '出射方向 +Y': 'Emission +Y', '地面Z=0，顶面Z=5.00 m': 'Floor Z = 0; roof Z = 5.00 m', '外底面−0.30 m，外顶面5.30 m': 'Outer: Z = −0.30 to 5.30 m', '源 S（1.60, −2.50）m': 'S (1.60, −2.50) m', '源中心高1.50 m': 'Source height: 1.50 m', '源（160, −250, 150）cm': 'S (160, −250, 150) cm', '空气': 'Air', '铅': 'Lead', '钢': 'Steel', '钨合金': 'W alloy', '混凝土（场地图）': 'Concrete', '空气出射通道': 'Air channel', '孔壁延长线交点（锥顶）': 'Virtual cone apex', 'Y≈−273.08 cm，Z=150 cm': 'Y ≈ −273.08 cm; Z = 150 cm', '距源后方约23.08 cm；半开角3.70°': '23.08 cm behind source; half-angle 3.70°', '第1片入口内径5.830 cm': 'Inlet ID: 5.830 cm', '第6片出口': 'Diaphragm 6 outlet', '（a）场地俯视图：Z=1.50 m': '(a) Plan view: Z = 1.50 m', '（b）场地纵剖面：X=1.60 m': '(b) Hall section: X = 1.60 m', '（c）源装置纵剖面：X=160 cm': '(c) Source section: X = 160 cm', '（d）六片光阑及铅连接体放大': '(d) Diaphragms and lead connection', '水平': 'Horizontal', '竖直': 'Vertical', '水平离轴距离 x / cm': 'x (cm)', '竖直离轴距离 z / cm': 'z (cm)', '离轴距离 / cm': 'Offset (cm)', '距源 1 m': '1 m', '距源 2 m': '2 m', '距源 3 m': '3 m', '1 L等效空气球': '1 L sphere', '10 cm立方体': '10 cm cube', '20×5×10 cm长方体': 'Cuboid', '中心位置偏移 / cm': 'Displacement (cm)', '相对标称位置的响应变化 / %': 'Relative change (%)', '空心方块：原网格可计算端点': 'Open squares: mesh limits'}
if fig._suptitle:fig._suptitle.remove()
for t in fig.findobj(Text):
    s=t.get_text();t.set_text(mapping.get(s,'\n'.join(mapping.get(v,v) for v in s.split('\n'))).replace('（',' (').replace('）',')'))
    t.set_fontfamily('Arial');t.set_fontsize(t.get_fontsize()+3)
for ax in axes.flat:
    for t in ax.texts:
        if t.get_text()=='Six W-alloy diaphragms':t.set_position((-241,173))
        elif t.get_text().startswith('Diaphragm 6 outlet'):t.set_position((-216,148.5))
        elif t.get_text().startswith('Inner R ='):t.set_position((-1.7,3.5))
for ext in ['png','pdf','svg']:fig.savefig(OUT/f'figure1.{ext}',dpi=300,bbox_inches='tight')
plt.close(fig)
