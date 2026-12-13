from pathlib import Path
import os,re,csv,json,hashlib,base64,html
ROOT=Path(r'D:\工作\2.均匀性研究\后处理_均匀野与归一化分布_20261118')
ROOT.mkdir(exist_ok=True,parents=True)
for name in ['图件','数据','脚本']:(ROOT/name).mkdir(exist_ok=True)
os.environ['MPLCONFIGDIR']=str(ROOT/'脚本'/'matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager,colors
from matplotlib.collections import LineCollection
FONT=font_manager.FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name()
plt.rcParams.update({'font.family':FONT,'font.size':10,'axes.unicode_minus':False,'svg.fonttype':'none','pdf.fonttype':42})
FIG=ROOT/'图件';DATA=ROOT/'数据';cases={};sources=[];center_rows=[]
def write(path,heads,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(heads);w.writerows(rows)
def save(fig,name):
    for ext in ['png','pdf','svg']:fig.savefig(FIG/f'{name}.{ext}',bbox_inches='tight',dpi=220,facecolor='white')
    plt.close(fig)
for d,cy in [(1,-150),(2,-50),(3,50)]:
    src=Path(r'D:\MCNP\MCNP5\gamma-field-results')/f'Cs137_{d}m_Cube5_Centered1cm_GEN2_N1e9_20261116'
    inp=(src/'input.i').read_text(encoding='ascii');out=(src/'out.o').read_text(encoding='ascii',errors='replace')
    assert '170 rpp 157.5 162.5 -252.5 -247.5 147.5 152.5' in inp
    assert re.search(r'run terminated when\s*1000000000 particle histories were done',out)
    records=[];tally=None
    for line in (src/'mesh.txt').open(encoding='ascii',errors='replace'):
        m=re.search(r'Mesh Tally Number\s+(\d+)',line)
        if m:tally=int(m[1])
        if tally==114 and len(line.split())==6:
            try:record=list(map(float,line.split()))
            except ValueError:continue
            records.append(record)
    a=np.array(records);assert a.shape==(105861,6)
    assert [len(np.unique(a[:,i])) for i in [1,2,3]]==[71,21,71]
    center=a[np.all(a[:,1:4]==[160,cy,150],axis=1)];assert len(center)==1
    k0,r0=center[0,4:6]
    plane=a[a[:,2]==cy];assert len(plane)==71*71
    x=np.unique(plane[:,1]);z=np.unique(plane[:,3]);K=np.empty((71,71));R=np.empty_like(K)
    ix=np.searchsorted(x,plane[:,1]);iz=np.searchsorted(z,plane[:,3]);K[ix,iz]=plane[:,4];R[ix,iz]=plane[:,5]
    assert x[35]==160 and z[35]==150 and K[35,35]==k0
    ratio=K/k0;dev=100*(ratio-1);assert ratio[35,35]==1 and dev[35,35]==0
    xx=x-160;zz=z-150
    cases[d]={'x':xx,'z':zz,'K':K,'R':R,'ratio':ratio,'dev':dev,'K0':k0,'R0':r0,'cy':cy}
    rows=[]
    for i in range(71):
        for j in range(71):rows.append([x[i],cy,z[j],xx[i],zz[j],K[i,j],R[i,j],ratio[i,j],dev[i,j],*[abs(dev[i,j])<=t for t in [1,2,3,5,10]]])
    write(DATA/f'{d}m_中心层归一化与均匀野.csv',['x_cm','y_cm','z_cm','dx_cm','dz_cm','Kcoll_Gy_per_photon','MCNP_R','K_over_center_voxel','deviation_pct','pass_1pct','pass_2pct','pass_3pct','pass_5pct','pass_10pct'],rows)
    prows=[]
    for dr,values,errors in [('水平x',K[:,35],R[:,35]),('竖直z',K[35,:],R[35,:])]:
        for off,k,r in zip(xx,values,errors):prows.append([dr,off,k,r,k/k0,100*(k/k0-1)])
    write(DATA/f'{d}m_水平竖直剖面.csv',['direction','offset_cm','Kcoll_Gy_per_photon','MCNP_R','K_over_center_voxel','deviation_pct'],prows)
    center_rows.append([d,160,cy,150,k0,r0,100*r0,1,0])
    srcinfo={'distance_m':d,'source_directory':str(src),'reference_cm':[160,cy,150],'source_kind':'completed 5cm cube-cavity, centered 1cm grid','mesh_bins':[71,21,71],'center_reference':'one original 1cm3 voxel; no interpolation','slice':'original y-center layer, thickness 1cm','files':{}}
    for name in ['input.i','out.o','mesh.txt']:srcinfo['files'][name]={'bytes':(src/name).stat().st_size,'sha256':hashlib.sha256((src/name).read_bytes()).hexdigest()}
    sources.append(srcinfo)
write(DATA/'三个距离的中心参考值.csv',['distance_m','x_cm','y_cm','z_cm','Kcoll_Gy_per_photon','MCNP_R','MCNP_R_pct','normalized_center','center_deviation_pct'],center_rows)
(DATA/'数据来源.json').write_text(json.dumps(sources,ensure_ascii=False,indent=2),encoding='utf-8')

edges=np.arange(72,dtype=float)-35.5
def base_axes(ax,d):
    ax.set(xlabel='水平离轴距离 x / cm',ylabel='竖直离轴距离 z / cm',xlim=(-35.5,35.5),ylim=(-35.5,35.5),aspect='equal',title=f'距源 {d} m')
    ax.set_xticks([-30,-20,-10,0,10,20,30]);ax.set_yticks([-30,-20,-10,0,10,20,30]);ax.tick_params(labelsize=9)
def outlines(mask):
    segments=[]
    for i,j in zip(*np.where(mask)):
        x0,x1=edges[i:i+2];z0,z1=edges[j:j+2]
        if i==0 or not mask[i-1,j]:segments.append([(x0,z0),(x0,z1)])
        if i==70 or not mask[i+1,j]:segments.append([(x1,z0),(x1,z1)])
        if j==0 or not mask[i,j-1]:segments.append([(x0,z0),(x1,z0)])
        if j==70 or not mask[i,j+1]:segments.append([(x0,z1),(x1,z1)])
    return segments

fig,axs=plt.subplots(1,3,figsize=(12,4.25),layout='constrained')
vmax=max(1.10,float(np.ceil(max(float(c['ratio'].max()) for c in cases.values())*20)/20))
for (d,c),ax in zip(cases.items(),axs):
    im=ax.pcolormesh(edges,edges,c['ratio'].T,cmap='viridis',vmin=0,vmax=vmax,shading='flat',rasterized=True)
    base_axes(ax,d);ax.plot(0,0,'+',color='black',ms=7,mew=1)
fig.colorbar(im,ax=axs,label=r'归一化空气碰撞比释动能 $K/K_0$',shrink=.85,pad=.02)
fig.suptitle('三个源距的归一化二维分布',fontsize=15)
save(fig,'图1_三个距离归一化二维分布')

def profile(ax,c):
    ax.plot(c['x'],c['ratio'][:,35],'-',color='#0072B2',lw=1.15,label='水平')
    ax.plot(c['z'],c['ratio'][35,:],'--',color='#D55E00',lw=1.15,label='竖直')
    ax.set(xlim=(-35,35),ylim=(0,1.10),xlabel='离轴距离 / cm',ylabel=r'归一化空气碰撞比释动能 $K/K_0$')
    ax.set_xticks([-30,-20,-10,0,10,20,30]);ax.grid(alpha=.2);ax.legend(fontsize=8,loc='lower right')
    ax.tick_params(labelsize=9)

# Reference-style layout: top spatial maps and bottom line profiles.
fig=plt.figure(figsize=(12,7.3),layout='constrained')
gs=fig.add_gridspec(2,4,width_ratios=[1,1,1,.045],height_ratios=[1,1])
for col,(d,c) in enumerate(cases.items()):
    top=fig.add_subplot(gs[0,col]);im=top.pcolormesh(edges,edges,c['ratio'].T,cmap='viridis',vmin=0,vmax=vmax,shading='flat',rasterized=True)
    base_axes(top,d);bottom=fig.add_subplot(gs[1,col]);profile(bottom,c)
cbax=fig.add_subplot(gs[0,3]);fig.colorbar(im,cax=cbax,label=r'$K/K_0$')
save(fig,'图5_归一化分布与剖面组合图')

fig,axs=plt.subplots(1,3,figsize=(12,3.7),layout='constrained')
for (d,c),ax in zip(cases.items(),axs):profile(ax,c);ax.set_title(f'距源 {d} m')
save(fig,'图6_归一化剖面独立曲线图')

fig,axs=plt.subplots(2,3,figsize=(12,7.6),layout='constrained')
for col,(d,c) in enumerate(cases.items()):
    ax=axs[0,col];mask=abs(c['dev'])<=5
    ax.pcolormesh(edges,edges,mask.T,cmap=colors.ListedColormap(['#f0f2f5','#245b88']),vmin=0,vmax=1,shading='flat',rasterized=True)
    ax.add_collection(LineCollection(outlines(mask),colors='black',linewidths=.45))
    base_axes(ax,d);ax.plot(0,0,'+',color='#cf502d',ms=7,mew=1)
    profile(axs[1,col],c)
fig.suptitle('相对束轴中心±5%的均匀野：深蓝通过，浅色不通过',fontsize=14)
save(fig,'图7_百分之五均匀野与剖面组合图')

fig,axs=plt.subplots(2,3,figsize=(12,6.8),layout='constrained')
for col,(d,c) in enumerate(cases.items()):
    for row in [0,1]:
        ax=axs[row,col]
        ax.axhspan(.95,1.05,color='#dce9e4',alpha=.65,label='中心值±5%' if row==0 else None)
        ax.axhline(1,color='#777',lw=.6)
        ax.plot(c['x'],c['ratio'][:,35],'o-',color='#0072B2',ms=2.5,lw=1,label='水平x')
        ax.plot(c['z'],c['ratio'][35,:],'s--',color='#D55E00',ms=2.3,lw=1,label='竖直z')
        ax.set(xlabel='离轴距离 / cm',ylabel=r'$K/K_0$',title=f'{d} m'+('：完整剖面' if row==0 else '：中心区放大'),xlim=(-35,35) if row==0 else (-10*d,10*d),ylim=(0,1.1) if row==0 else (.93,1.06))
        ax.grid(alpha=.2);ax.legend(fontsize=8,loc='lower center' if row==0 else 'lower left')
save(fig,'图2_归一化水平竖直剖面')

fig,axs=plt.subplots(1,3,figsize=(12,4.25),layout='constrained')
for (d,c),ax in zip(cases.items(),axs):
    mask=abs(c['dev'])<=5
    ax.pcolormesh(edges,edges,mask.T,cmap=colors.ListedColormap(['#f0f2f5','#245b88']),vmin=0,vmax=1,shading='flat',rasterized=True)
    ax.add_collection(LineCollection(outlines(mask),colors='black',linewidths=.45))
    base_axes(ax,d);ax.plot(0,0,'+',color='#cf502d',ms=7,mew=1)
fig.suptitle('相对束轴中心±5%的均匀野：深蓝通过，浅色不通过',fontsize=14)
save(fig,'图3_百分之五均匀野')

palette=['#243b7c','#315f9e','#3a91a0','#80b7a8','#d9d89c','#f0f2f5']
cmap=colors.ListedColormap(palette)
fig,axs=plt.subplots(1,3,figsize=(12,4.25),layout='constrained')
for (d,c),ax in zip(cases.items(),axs):
    # Values exactly on a criterion belong to the passing side.
    classified=np.searchsorted(np.array([1,2,3,5,10]),abs(c['dev']),side='left')
    im=ax.pcolormesh(edges,edges,classified.T,cmap=cmap,vmin=-.5,vmax=5.5,shading='flat',rasterized=True)
    ax.add_collection(LineCollection(outlines(abs(c['dev'])<=5),colors='black',linewidths=.5));base_axes(ax,d)
cb=fig.colorbar(im,ax=axs,ticks=range(6),shrink=.85,pad=.02);cb.ax.set_yticklabels(['≤1%','1%–2%','2%–3%','3%–5%','5%–10%','>10%']);cb.set_label('相对中心的绝对偏差')
fig.suptitle('均匀野按五个偏差判据分区（黑线为±5%通过格边界）',fontsize=14)
save(fig,'图4_五种判据均匀野分区')

captions=[('图1_三个距离归一化二维分布','归一化二维分布：每个距离除以自身束轴中心体素K₀；三图采用相同坐标、色标和1 cm格宽。黑色加号表示束轴中心。'),
('图2_归一化水平竖直剖面','归一化剖面：水平和竖直方向均直接读取原网格中心线；上排完整剖面，下排中心区放大。点间连线仅辅助阅读，没有平滑或重建更细的输运网格。'),
('图3_百分之五均匀野','±5%均匀野：按|K/K₀−1|≤5%标记原体素。边界逐格绘制，没有用等值线插值或拟合圆替代数据；孤立未通过格也保留。'),
('图4_五种判据均匀野分区','五判据分区：展示1%、2%、3%、5%、10%的相对偏差范围。各颜色描述原体素平均值的偏差，不是连续空间每一点均满足该条件的保证。')]
captions=[('图5_归一化分布与剖面组合图','组合图：上排为二维归一化分布，下排为经过束轴的水平、竖直归一化剖面；每列分别为1、2、3 m。所有曲线由原1 cm采样值连线，未做平滑或重新插值。'),('图6_归一化剖面独立曲线图','独立曲线图：蓝色实线为水平方向，橙色虚线为竖直方向，均以各自源距的中心体素归一化。')]+captions
sections=[]
captions.insert(0,('图7_百分之五均匀野与剖面组合图','上排为相对束轴中心±5%的均匀野，下排为对应截面的水平、竖直归一化剖面；每列分别为1、2、3 m，采用原1 cm网格数据。'))
for name,cap in captions:
    data=base64.b64encode((FIG/f'{name}.png').read_bytes()).decode();sections.append(f'<figure><img src="data:image/png;base64,{data}" alt="{html.escape(name)}"><figcaption>{html.escape(cap)}</figcaption></figure>')
text='''# 本轮后处理说明

本轮从MCNP原始mesh.txt重新提取，不读取上一轮后处理结果。只绘制自由场的均匀野和归一化分布，不计算电离室体积平均效应。

数据为5cm正方体源空气腔模型，三个距离各10亿历史，71×21×71格，每格1cm。计分卡114的物理量为空气碰撞比释动能，单位Gy/源光子。

归一化：每个距离分别使用自身束轴中心的一个原始体素K₀，归一化结果K/K₀，中心严格等于1。源距1、2、3m的中心全局坐标分别为(160,-150,150)、(160,-50,150)、(160,50,150)cm。没有使用两个网格插值、三线性插值或中心平滑。

二维图使用以相应y中心为格心、厚1cm的原始网格层。每个图块对应1cm³体素平均值，不是理想数学点值。

均匀野主要判据为|K/K₀−1|≤5%，并补充1%、2%、3%、10%分区。此为本轮明确采用的中心归一化定义，不直接宣称满足某项标准的全部要求。不将通过格强制拟合成圆，也不把最大值归一化与中心值归一化混用。

图件提供PNG、矢量PDF与SVG。数据中保留每个格的原始K、MCNP相对误差R、归一化值、偏差及五个判据的通过状态；R不是归一化比值的传播不确定度。本轮没有进行新的MCNP模拟或不确定度传播。

图1：归一化二维分布；图2：水平与竖直剖面；图3：±5%通过格；图4：五判据分区。

图5：上排二维分布、下排剖面曲线的两行三列组合图；图6：独立的一行三列归一化剖面曲线。

图7：上排±5%均匀野、下排水平与竖直归一化剖面曲线的两行三列组合图。

本轮“均匀野”先按二维通过格图表达，没有额外输出带有亚厘米精度含义的圆半径。
'''
(ROOT/'说明.md').write_text(text,encoding='utf-8-sig')
rows=''.join('<tr>'+''.join('<td>'+html.escape(str(v))+'</td>' for v in row)+'</tr>' for row in center_rows)
table='<table><tr><th>源距/m</th><th>x/cm</th><th>y/cm</th><th>z/cm</th><th>K₀/(Gy/源光子)</th><th>R</th><th>R/%</th><th>K₀/K₀</th><th>中心偏差/%</th></tr>'+rows+'</table>'
css='body{font-family:Microsoft YaHei,sans-serif;max-width:1300px;margin:30px auto;padding:0 22px;line-height:1.8;color:#222}h1{font-size:25px}img{width:100%}figure{margin:30px 0 45px}figcaption{font-size:14px}table{border-collapse:collapse;width:100%;font-size:12px}td,th{padding:7px;border:1px solid #ddd;text-align:center}th{background:#edf1f5}'
page='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>均匀野与归一化分布</title><style>'+css+'</style><h1>均匀野与归一化分布：1、2、3 m</h1><p>5 cm源空腔模型；1 cm网格；各截面用自身中心体素归一化。中心直接读取，没有插值。二维图对应中心原网格层，图块为体素平均量。</p>'+table+''.join(sections)+'</html>'
(ROOT/'图表总览.html').write_text(page,encoding='utf-8')
(ROOT/'脚本'/'fresh_field_figures_20261118.py').write_text(Path(__file__).read_text(encoding='utf-8'),encoding='utf-8')
print(json.dumps({'output':str(ROOT),'figures':6,'center_reference':[{'distance_m':r[0],'K0':r[4],'R0':r[5]} for r in center_rows],'sources':len(sources),'normalization':'direct center voxel; no interpolation'},ensure_ascii=False))
