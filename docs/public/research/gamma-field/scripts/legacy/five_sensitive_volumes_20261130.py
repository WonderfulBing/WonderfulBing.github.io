"""Actual published sensitive-region dimensions; free-field geometric averages only.

Run against completed, source-cavity, centre-aligned 1 cm meshes. Does not run
transport, predict detector signals, or alter the manuscript or original meshes.
"""
from pathlib import Path
import os, csv, json, hashlib, ast, math, shutil, html
BASE = Path(r'D:\工作\2.均匀性研究')
OUT = BASE/'04_后处理数据与分析'/'五种仪器敏感区_体积平均与定位响应_20261130'
for p in [OUT, OUT/'数据', OUT/'图件', OUT/'脚本']:
    p.mkdir(parents=True, exist_ok=True)
os.environ['MPLCONFIGDIR'] = str(OUT/'脚本'/'mplconfig')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name(),
    'font.size':10, 'axes.unicode_minus':False, 'pdf.fonttype':42, 'svg.fonttype':'none'})

MODELS = [
    dict(model='44-2', full_name='Ludlum 44-2 γ探头', material='NaI(Tl)', diameter_cm=2.54, length_cm=2.54,
         source='https://ludlums.com/products/all-products/product/model-44-2', dimension_note='厂家标称1 inch × 1 inch；精确换算为25.4 mm'),
    dict(model='RJ32-3602', full_name='上海仁机 RJ32-3602（一体式）主探测器', material='NaI', diameter_cm=3., length_cm=2.5,
         source='https://www.radtek.cn/duogongnengfushejilianglvyi/59.html', dimension_note='主碘化钠闪烁体，不包含副GM探测器'),
    dict(model='RJ34-5502', full_name='上海仁机 RJ34-5502 核素识别仪', material='LaBr3(Ce)', diameter_cm=3., length_cm=3.,
         source='https://radtek.cn/bianxieshifangshexingjianceyib/52.html', dimension_note='官网系列表的溴化镧型，对应溴化镧能谱探头Φ30×30 mm'),
    dict(model='RJ34-3202', full_name='上海仁机 RJ34-3202 核素识别仪', material='NaI(Tl)', diameter_cm=5., length_cm=5.,
         source='https://radtek.cn/bianxieshifangshexingjianceyib/52.html', dimension_note='碘化钠能谱探头Φ50×50 mm'),
    dict(model='6150AD-b/H', full_name='Automess 6150AD-b/H 外接闪烁探头', material='organic plastic', diameter_cm=7.62, length_cm=7.62,
         source='https://www.automess.de/assets/documents/en/Prospekt_ADb_E.pdf', dimension_note='厂家标称3 inch × 3 inch；不是6150AD6/H主机内部GM管'),
]
RADIUS = (3000/(4*np.pi))**(1/3)
REFERENCE = '1 L等效球'
ORIENTATIONS = [('parallel_y',1,'平行束轴 y'), ('perpendicular_x',0,'垂直束轴，沿 x'), ('perpendicular_z',2,'垂直束轴，沿 z')]
COLORS = ['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#222222']
STYLES = ['-','--','-.',':',(0,(5,1,1,1)),'-']
CENTER = np.array([35,10,35])

def write(name, rows):
    with (OUT/'数据'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def save(fig, name):
    for ext in ['png','pdf','svg']:
        fig.savefig(OUT/'图件'/f'{name}.{ext}',dpi=220,bbox_inches='tight',facecolor='white')
    plt.close(fig)

# Import a pure integration function without executing its historical analysis.
tree = ast.parse((BASE/'06_代码与脚本'/'02_数据后处理与统计'/'cube5_deep_volumes.py').read_text(encoding='utf-8'))
node = next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='round_weights')
exec(compile(ast.Module(body=[node],type_ignores=[]),'<round_weights>','exec'))

def circle_area_cell(x, z, radius, n=64):
    """Integrate disk-square intersection, splitting at every clipping transition."""
    lo, hi = max(x-.5,-radius), min(x+.5,radius)
    if hi <= lo: return 0.
    edges = [lo,hi]
    for boundary in [z-.5,z+.5]:
        if abs(boundary)<radius:
            q = math.sqrt(radius*radius-boundary*boundary)
            edges.extend(v for v in [-q,q] if lo<v<hi)
    edges = sorted(set(edges)); nodes, weights = GAUSS[n]; result=0.
    for a,b in zip(edges[:-1],edges[1:]):
        xx=(a+b)/2+(b-a)*nodes/2
        half=np.sqrt(np.maximum(radius*radius-xx*xx,0))
        length=np.maximum(0,np.minimum(z+.5,half)-np.maximum(z-.5,-half))
        result += (b-a)/2 * (weights@length)
    return result

GAUSS = {n:np.polynomial.legendre.leggauss(n) for n in [32,64]}
def cylinder(D,L,axis,n=64):
    r=D/2; bounds=[r]*3; bounds[axis]=L/2
    ranges=[range(-math.ceil(b+.5),math.ceil(b+.5)+1) for b in bounds]
    perp=[i for i in range(3) if i!=axis]; cells=[]; weights=[]
    for u in ranges[perp[0]]:
        for v in ranges[perp[1]]:
            area=circle_area_cell(u,v,r,n)
            if area<=1e-12: continue
            for t in ranges[axis]:
                overlap=max(0,min(t+.5,L/2)-max(t-.5,-L/2))
                if overlap<=1e-12: continue
                index=[0,0,0]; index[axis]=t; index[perp[0]]=u; index[perp[1]]=v
                cells.append(index); weights.append(area*overlap)
    return np.array(cells),np.array(weights),np.pi*r*r*L

kernels={}; metadata=[]
for model in MODELS:
    model['volume_cm3']=np.pi*(model['diameter_cm']/2)**2*model['length_cm']
    for ori,axis,label in ORIENTATIONS:
        hi=cylinder(model['diameter_cm'],model['length_cm'],axis,64)
        lo=cylinder(model['diameter_cm'],model['length_cm'],axis,32)
        assert np.array_equal(lo[0],hi[0])
        kernels[(model['model'],ori)]=hi
        metadata.append(dict(model=model['model'],orientation=ori,**{
            'exact_volume_cm3':hi[2],'integrated_volume_cm3':float(hi[1].sum()),
            'volume_relative_error_pct':float(100*(hi[1].sum()/hi[2]-1)),
            'weight_L1_change_32_to_64_pct':float(100*np.sum(abs(hi[1]-lo[1]))/hi[2]),
            'number_of_overlapped_voxels':len(hi[1])}))
# Keep the previous sphere's quadrature order for reproducibility; separately
# assess the effect of increasing it. This is numerical integration, not mesh refinement.
kernels[(REFERENCE,'sphere')]=round_weights('sphere',2*RADIUS,n=20)
sphere40=round_weights('sphere',2*RADIUS,n=40)
wi=kernels[(REFERENCE,'sphere')]
metadata.append(dict(model=REFERENCE,orientation='sphere',exact_volume_cm3=1000.,
    integrated_volume_cm3=float(wi[1].sum()),volume_relative_error_pct=float(100*(wi[1].sum()/1000-1)),
    weight_L1_change_32_to_64_pct='',number_of_overlapped_voxels=len(wi[1])))
write('01_五种仪器尺寸与厂家来源.csv',MODELS)
write('02_几何积分核对.csv',metadata)

def load_field(d):
    src=BASE/'03_MCNP模型与模拟结果'/'正式计算与收敛试算_原gamma-field-results'/f'Cs137_{d}m_Cube5_Centered1cm_GEN2_N1e9_20261116'/'mesh.txt'
    rows=[]; tally=None
    for line in src.open(encoding='ascii',errors='replace'):
        if 'Mesh Tally Number' in line: tally=int(line.split()[-1])
        if tally==114 and len(line.split())==6:
            try: rows.append(list(map(float,line.split())))
            except ValueError: pass
    a=np.array(rows); assert a.shape==(105861,6),a.shape
    coordinates=[np.unique(a[:,j]) for j in [1,2,3]]
    assert [len(c) for c in coordinates]==[71,21,71]
    assert all(np.allclose(np.diff(c),1.) for c in coordinates)
    assert np.allclose([c[i] for c,i in zip(coordinates,CENTER)],[160,-250+100*d,150])
    idx=tuple(np.searchsorted(c,a[:,j]) for c,j in zip(coordinates,[1,2,3]))
    K=np.full((71,21,71),np.nan); R=np.full_like(K,np.nan); K[idx]=a[:,4]; R[idx]=a[:,5]
    assert np.isfinite(K).all() and (K>=0).all()
    return K,R,dict(distance_m=d,path=str(src),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
        mesh_shape=[71,21,71],voxel_side_cm=1.,center_xyz_cm=[float(c[i]) for c,i in zip(coordinates,CENTER)],tally=114)

def mean_at(K,kernel,center):
    ind,w,_=kernel; ii=ind+center
    if (ii<0).any() or (ii>=K.shape).any(): return None
    return float((w/w.sum())@K[tuple(ii.T)])

summary=[]; scans=[]; provenance=[]; coverage=[]; intervals=[]; qcheck=[]
for d in [1,2,3]:
    K,R,info=load_field(d); provenance.append(info); k0=float(K[tuple(CENTER)])
    sphere0=mean_at(K,kernels[(REFERENCE,'sphere')],CENTER)
    for (model,ori),kernel in kernels.items():
        avg=mean_at(K,kernel,CENTER); ind,w,vol=kernel; values=K[tuple((ind+CENTER).T)]
        summary.append(dict(distance_m=d,model=model,orientation=ori,volume_cm3=vol,
            K_center_voxel_Gy_per_source_photon=k0,K_mean_Gy_per_source_photon=avg,
            bV_center_minus_mean_pct=100*(1-avg/k0),mean_minus_center_pct=100*(avg/k0-1),
            kV_center_over_mean=k0/avg,mean_over_1L_sphere=avg/sphere0,
            internal_max_overlapping_voxel_deviation_pct=100*float(np.max(abs(values/k0-1))),
            center_voxel_R=float(R[tuple(CENTER)])))
        for dr,axis in [('水平x',0),('竖直z',2)]:
            valid=[]
            for offset in range(-10*d,10*d+1):
                c=CENTER.copy(); c[axis]+=offset; shifted=mean_at(K,kernel,c)
                row=dict(distance_m=d,model=model,orientation=ori,direction=dr,offset_cm=offset,
                    status='valid' if shifted is not None else 'outside_original_mesh',
                    K_mean_Gy_per_source_photon=shifted if shifted is not None else '',
                    mean_over_nominal=shifted/avg if shifted is not None else '',
                    position_bias_pct=100*(shifted/avg-1) if shifted is not None else '',
                    mean_over_axis_center_voxel=shifted/k0 if shifted is not None else '')
                scans.append(row)
                if shifted is not None: valid.append(row)
            coverage.append(dict(distance_m=d,model=model,orientation=ori,direction=dr,
                requested_min_cm=-10*d,requested_max_cm=10*d,valid_min_cm=valid[0]['offset_cm'],
                valid_max_cm=valid[-1]['offset_cm'],missing_positions=20*d+1-len(valid)))
            byoff={r['offset_cm']:r for r in valid}
            for threshold in [.5,1.,2.,3.,5.]:
                ends=[]; reasons=[]
                for sign in [-1,1]:
                    end=0; reason='requested_scan_limit'
                    for step in range(1,10*d+1):
                        off=sign*step
                        if off not in byoff: reason='original_mesh_boundary'; break
                        if abs(byoff[off]['position_bias_pct'])>threshold: reason='first_failed_sample'; break
                        end=off
                    ends.append(end); reasons.append(reason)
                intervals.append(dict(distance_m=d,model=model,orientation=ori,direction=dr,
                    threshold_pct=threshold,negative_end_cm=ends[0],positive_end_cm=ends[1],
                    symmetric_half_width_cm=min(abs(v) for v in ends),
                    negative_stop_reason=reasons[0],positive_stop_reason=reasons[1],
                    step_cm=1,definition='contiguous from zero; absolute volume-mean change relative to same nominal volume'))
    q40=mean_at(K,sphere40,CENTER)
    qcheck.append(dict(distance_m=d,sphere_mean_n20=sphere0,sphere_mean_n40=q40,
        change_in_bV_percentage_points=100*(sphere0-q40)/k0))
    print(f'Completed distance {d} m; K0={k0:.8g}',flush=True)

write('03_中心体积平均效应.csv',summary)
write('04_水平竖直定位扫描_含缺失标记.csv',scans)
write('05_允许中心位置区间_按平均响应判据.csv',intervals)
write('06_原网格可计算范围.csv',coverage)
write('07_等效球积分阶数对照.csv',qcheck)

# Reproduce the historical sphere result before comparing any new geometries.
oldpath=BASE/'04_后处理数据与分析'/'均匀野与归一化分布_20261118'/'99_已停用几何体比较_20261130'/'三种形状_体积平均与定位偏差'/'数据'/'三种形状_中心体积平均效应.csv'
old=list(csv.DictReader(oldpath.open(encoding='utf-8-sig'))); repeat=[]
for d in [1,2,3]:
    a=next(r for r in summary if r['distance_m']==d and r['model']==REFERENCE)
    b=next(r for r in old if int(r['distance_m'])==d and r['shape']=='1 L等效空气球')
    err=abs(a['K_mean_Gy_per_source_photon']/float(b['Kmean_Gy_per_source_photon'])-1)
    assert err<1e-10,(d,err)
    repeat.append(dict(distance_m=d,old_sphere_mean=float(b['Kmean_Gy_per_source_photon']),
        new_sphere_mean=a['K_mean_Gy_per_source_photon'],relative_difference=err))
write('08_既有等效球结果复现核对.csv',repeat)

def center_row(d,model,ori):
    return next(r for r in summary if (r['distance_m'],r['model'],r['orientation'])==(d,model,ori))
def scan_rows(d,model,ori,dr):
    return [r for r in scans if (r['distance_m'],r['model'],r['orientation'],r['direction'],r['status'])==(d,model,ori,dr,'valid')]

fig,axs=plt.subplots(1,3,figsize=(12,4.3),layout='constrained',sharey=True)
ori_colors=['#0072B2','#D55E00','#009E73']; ori_markers=['o','s','^']
for ax,d in zip(axs,[1,2,3]):
    x=np.arange(5)
    for j,(ori,axis,label) in enumerate(ORIENTATIONS):
        ax.plot(x+(j-1)*.13,[center_row(d,m['model'],ori)['bV_center_minus_mean_pct'] for m in MODELS],
            marker=ori_markers[j],ls='none',color=ori_colors[j],label=label,ms=5)
    ax.axhline(center_row(d,REFERENCE,'sphere')['bV_center_minus_mean_pct'],color='#222222',ls='-.',label=REFERENCE)
    ax.axhline(0,color='gray',lw=.6); ax.grid(alpha=.18)
    ax.set(title=f'源距 {d} m',xticks=x,xticklabels=[m['model'] for m in MODELS],ylabel='中心−平均的相对偏差 b_V / %')
    ax.tick_params(axis='x',rotation=38)
handles,labels=axs[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=4,fontsize=9)
save(fig,'图1_中心体积平均偏差与朝向')

all_names=[m['model'] for m in MODELS]+[REFERENCE]
for dr,filename in [('水平x','图2_水平移动响应'),('竖直z','图3_竖直移动响应')]:
    fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained',sharey=True)
    for row,(ori,label) in enumerate([('parallel_y','圆柱轴∥束轴'),('perpendicular_x','圆柱轴沿 x，⊥束轴')]):
        for col,d in enumerate([1,2,3]):
            ax=axs[row,col]
            for i,model in enumerate(all_names):
                oo='sphere' if model==REFERENCE else ori
                rs=scan_rows(d,model,oo,dr)
                ax.plot([r['offset_cm'] for r in rs],[r['position_bias_pct'] for r in rs],
                    color=COLORS[i],ls=STYLES[i],marker=['o','s','^','v','D','x'][i],markevery=5,
                    ms=3,lw=1.3,label=model)
                if len(rs)<20*d+1:
                    ax.plot([rs[0]['offset_cm'],rs[-1]['offset_cm']],[rs[0]['position_bias_pct'],rs[-1]['position_bias_pct']],
                        's',mfc='white',mec=COLORS[i],ms=5)
            ax.axhspan(-5,5,color='#b2df8a',alpha=.16);ax.axhline(0,color='gray',lw=.6)
            ax.set(title=f'{d} m；{label}',xlabel=f'敏感区中心{dr}偏移 / cm',ylabel='平均场值相对同形状标称位置变化 / %',
                xlim=(-10*d,10*d));ax.grid(alpha=.18)
    handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=3,fontsize=9)
    save(fig,filename)

# Axis intervals are not a two-dimensional placement-area calculation.
fig,axs=plt.subplots(1,3,figsize=(12,4.5),layout='constrained',sharey=True)
for ax,d in zip(axs,[1,2,3]):
    for j,(ori,dr,label) in enumerate([
        ('parallel_y','水平x','∥束轴：水平'),('parallel_y','竖直z','∥束轴：竖直'),
        ('perpendicular_x','水平x','轴沿x：水平'),('perpendicular_x','竖直z','轴沿x：竖直')]):
        vals=[];censored=[]
        for model in all_names:
            oo='sphere' if model==REFERENCE else ori
            r=next(r for r in intervals if (r['distance_m'],r['model'],r['orientation'],r['direction'],r['threshold_pct'])==(d,model,oo,dr,5.))
            vals.append(r['symmetric_half_width_cm'])
            censored.append(r['negative_stop_reason']!='first_failed_sample' or r['positive_stop_reason']!='first_failed_sample')
        xx=np.arange(6)+(j-1.5)*.17
        ax.plot(xx,vals,ls='none',marker=['o','s','^','D'][j],color=COLORS[j],label=label,ms=5)
        for x,y,c in zip(xx,vals,censored):
            if c:ax.annotate('≥',(x,y),xytext=(0,5),textcoords='offset points',ha='center',fontsize=8)
    ax.set(title=f'{d} m；平均响应 ±5%',xticks=np.arange(6),xticklabels=all_names,
        ylabel='对称连续合格区间半宽 / cm',ylim=(0,32));ax.tick_params(axis='x',rotation=38);ax.grid(alpha=.18)
handles,labels=axs[0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=4,fontsize=9)
save(fig,'图4_百分之五平均响应允许中心区间')

# Per-instrument panels reveal all three cylinder-axis orientations without
# overlaying fifteen curves on a single plot.
for model in [m['model'] for m in MODELS]:
    fig,axs=plt.subplots(2,3,figsize=(11.5,6.5),layout='constrained',sharey=True)
    for row,dr in enumerate(['水平x','竖直z']):
        for col,d in enumerate([1,2,3]):
            ax=axs[row,col]
            for j,(ori,axis,label) in enumerate(ORIENTATIONS):
                rs=scan_rows(d,model,ori,dr)
                ax.plot([r['offset_cm'] for r in rs],[r['position_bias_pct'] for r in rs],color=ori_colors[j],
                    ls=['-','--',':'][j],marker=ori_markers[j],ms=3,markevery=5,label=label)
            rs=scan_rows(d,REFERENCE,'sphere',dr)
            ax.plot([r['offset_cm'] for r in rs],[r['position_bias_pct'] for r in rs],color='#222222',ls='-.',label=REFERENCE)
            ax.axhspan(-5,5,color='#b2df8a',alpha=.16);ax.axhline(0,color='gray',lw=.6);ax.grid(alpha=.18)
            ax.set(title=f'{model}；{d} m；{dr}',xlabel='敏感区中心偏移 / cm',ylabel='相对标称平均场值变化 / %',xlim=(-10*d,10*d))
    handles,labels=axs[0,0].get_legend_handles_labels();fig.legend(handles,labels,loc='outside lower center',ncol=4,fontsize=9)
    save(fig,'附图_'+model.replace('/','_')+'_三种朝向与等效球对照')

maxerr=max(abs(r['volume_relative_error_pct']) for r in metadata if r['model']!=REFERENCE)
maxq=max(abs(r['change_in_bV_percentage_points']) for r in qcheck)
assert maxerr < .001, maxerr
assert maxq < .002, maxq
assert all(abs(r['position_bias_pct'])<1e-10 for r in scans if r['status']=='valid' and r['offset_cm']==0)
manifest=dict(date='2026-11-30',transport_rerun=False,original_engine='MCNP5',inputs=provenance,
    models=MODELS,reference_sphere_radius_cm=RADIUS,units='Gy per source photon',
    bV_definition='100*(K0-Kmean)/K0; positive means center voxel exceeds volume mean',
    position_bias_definition='100*(Kmean(offset)/Kmean(nominal)-1)',
    averaging='free-field geometric volume average; original voxel values are piecewise constant',
    uncertainty='No new uncertainty propagation or statistical significance claim; source R preserved in center table',
    cylinder_quadrature_max_volume_error_pct=maxerr,sphere_quadrature_max_bias_change_percentage_points=maxq)
(OUT/'数据'/'计算来源与定义.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')

lines=[
    '五种仪器敏感区的空间平均与定位响应（2026-11-30）',
    '本次读取源位含5 cm空腔的新模型1、2、3 m原始114三维网格，不重新运行输运，不修改原始文件。',
    '对象：5种厂家公开闪烁体尺寸的圆柱几何，以及1 L等效满空气球（半径6.203505 cm）。',
    '圆柱轴朝向：y平行束轴；x和z为两种相互不同的垂直束轴朝向。主图分平行y和垂直x两排，附图同时显示三种朝向。',
    '几何平均：Kmean = sum(K_i * overlap_volume_i) / sum(overlap_volume_i)。体素内按原1 cm得分常数处理。',
    '圆柱：轴向长度交叠精确计算，圆盘截面分段Gauss积分；球沿用前次20阶双重Gauss积分并以40阶作对照。部分体素加权不增加输运空间分辨率。',
    '中心值K0：标称位置中心1 cm³体素均值，不是理想点值。',
    '体积平均偏差bV = (K0-Kmean)/K0 *100%，正值表示中心高于平均。另存反号字段mean_minus_center_pct，避免与历史算法符号混淆。',
    'kV = K0/Kmean，仅为几何平均比；mean_over_1L_sphere是同中心被检尺寸平均值/1 L等效球平均值。均不直接称仪器校准修正。',
    '定位偏差 = [Kmean(offset)/Kmean(0)-1]*100%，每个对象以自身标称均值归一化。扫描步长1 cm，x与z分别单独移动，无前后y移动。',
    '允许中心区间：在所要求扫描范围内，从0开始连续满足平均定位偏差阈值的左右采样点区间；不是整个敏感体积内部均满足该阈值，也不是二维合格区域。',
    '阈值0.5%、1%、2%、3%、5%是用于比较的分析判据，不自动等同法规标准；区间端点只到1 cm采样精度，不插值成毫米级容差。',
    '图4的≥表示在扫描上限或原网格边界处仍未观测到不合格点，不能解释为已确定最大容差。停止原因在CSV中明确记录。',
    '扫描范围1、2、3 m分别±10、±20、±30 cm。3 m等效球完整落在网格内只能到±29 cm；不补零、不镜像、不外推。',
    '内部最大偏离字段：所有相交原体素得分相对K0的最大偏差，属于体素尺度诊断；不能解释为敏感体内连续点的真实最大值。',
    '本次不传播统计误差、不评判小差异显著性。厂家尺寸仅用于自由场采样，未加入晶体、腔壁、电极、补偿层或能量/角响应，结果不是实际仪器示值。',
    '1 L满空气球仍是等效几何，并非PTW 32002真实腔体全结构。',
    f'圆柱积分体积最大相对误差：{maxerr:.8g}%；球积分由20阶改40阶时中心bV最大变化：{maxq:.8g}个百分点。原1 L球均值已逐距复现。',
    '', '中心bV（%），每行依次为1、2、3 m：'
]
for model in all_names:
    for ori in (['sphere'] if model==REFERENCE else [o[0] for o in ORIENTATIONS]):
        vals=[center_row(d,model,ori)['bV_center_minus_mean_pct'] for d in [1,2,3]]
        lines.append(f'{model} / {ori}: '+', '.join(f'{v:+.5f}' for v in vals))
lines.extend(['','图件目录：',
    '图1：各仪器中心体积平均偏差；1 L等效球为参考水平线。',
    '图2、图3：水平和竖直移动；上排轴平行束轴，下排轴垂直束轴沿x；绿色带为±5%比较判据；空心方块为受原网格截断的可计算端点。',
    '图4：±5%平均定位响应下的对称连续允许中心区间半宽。',
    '五张附图：每种仪器分别比较x、y、z三种轴朝向，并与1 L等效球对照。',
    '每图均提供PNG、PDF和SVG；CSV为UTF-8 BOM，可直接用Excel打开。',
    '本次未修改论文Word；结果应先审阅后再决定如何写入。'
])
(OUT/'计算方法与结果说明.txt').write_text('\n'.join(lines),encoding='utf-8-sig')
gallery=[]
for p in sorted((OUT/'图件').glob('*.png')):
    gallery.append(f'<section><h2>{html.escape(p.stem)}</h2><a href="图件/{p.stem}.pdf">PDF</a> · <a href="图件/{p.stem}.svg">SVG</a><img src="图件/{p.name}" alt="{html.escape(p.stem)}"></section>')
report='''<!doctype html><html lang="zh"><meta charset="utf-8"><title>五种仪器敏感区分析</title><style>body{font:16px "Microsoft YaHei",sans-serif;max-width:1250px;margin:30px auto;padding:0 20px;color:#222}img{width:100%;height:auto}pre{white-space:pre-wrap;line-height:1.7}section{border-top:1px solid #ddd;margin-top:30px}</style><h1>五种仪器敏感区：体积平均与定位响应</h1><p>既有三维网格的自由场几何平均；不是实际探测器示值。PNG预览，PDF/SVG用于排版。</p>'''
report+=''.join(gallery)+'<h2>计算方法与完整结果</h2><pre>'+html.escape('\n'.join(lines))+'</pre></html>'
(OUT/'图表总览.html').write_text(report,encoding='utf-8')
shutil.copyfile(__file__,OUT/'脚本'/Path(__file__).name)
print('\n'.join(lines[-30:]),flush=True)
print('OUTPUT:',OUT,flush=True)
