"""Position scans at fixed pose; centre bias remains a table, not a plot."""
from pathlib import Path
import os, csv, json, shutil, html

BASE=Path(r'D:\工作\2.均匀性研究')
source=BASE/'06_代码与脚本'/'02_数据后处理与统计'/'mixed_sensitive_center_table_20261130.py'
# Execute only declarations and pure geometric kernels, not the centre-table run.
prefix=source.read_text(encoding='utf-8').split('\ndef write(name,rows):')[0]
exec(compile(prefix,str(source),'exec'))
OUT=BASE/'04_后处理数据与分析'/'五种真实敏感区_中心体积平均表_20261130'/'定位偏差'
for p in [OUT,OUT/'图件',OUT/'数据',OUT/'脚本']:
    p.mkdir(parents=True,exist_ok=True)
os.environ['MPLCONFIGDIR']=str(OUT/'脚本'/'mplconfig')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name(),
    'font.size':10,'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'none'})

def write(name,rows):
    with (OUT/'数据'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

rows=[];coverage=[];inputs=[]
centres=list(csv.DictReader((OUT.parent/'中心体积平均_原始均值与系数.csv').open(encoding='utf-8-sig')))
for d in [1,2,3]:
    K,R,meta=load_field(d);inputs.append(meta)
    for m in models:
        nominal=mean_at(K,m['kernel'],CENTER)
        previous=next(r for r in centres if int(r['distance_m'])==d and r['model']==m['model'])
        assert abs(nominal/float(previous['Kmean_Gy_per_source_photon'])-1)<1e-12
        for direction,axis in [('水平x',0),('竖直z',2)]:
            valid=[]
            for off in range(-10*d,10*d+1):
                centre=CENTER.copy();centre[axis]+=off
                shifted=mean_at(K,m['kernel'],centre)
                rows.append(dict(distance_m=d,model=m['model'],direction=direction,offset_cm=off,
                    status='valid' if shifted is not None else 'outside_original_mesh',
                    nominal_mean_Gy_per_source_photon=nominal,
                    shifted_mean_Gy_per_source_photon='' if shifted is None else shifted,
                    response_ratio='' if shifted is None else shifted/nominal,
                    position_bias_pct='' if shifted is None else 100*(shifted/nominal-1),
                    fixed_pose=m['pose'],pose_status=m['pose_status']))
                if shifted is not None:valid.append(off)
            coverage.append(dict(distance_m=d,model=m['model'],direction=direction,
                requested_min_cm=-10*d,requested_max_cm=10*d,available_min_cm=min(valid),
                available_max_cm=max(valid),missing_positions=20*d+1-len(valid)))
    print(f'Position scans complete: {d} m',flush=True)
assert all(abs(r['position_bias_pct'])<1e-12 for r in rows if r['status']=='valid' and r['offset_cm']==0)
write('五种敏感区及等效球_水平竖直定位偏差.csv',rows)
write('扫描范围及原网格覆盖.csv',coverage)

colors=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#222222']
styles=['-','--','-.',':',(0,(5,1,1,1)),'-']
markers=['o','s','^','v','D','x']
labels=['D3S（正方体）','C12137*（长方体）','C12137-01*（长方体）',
    '44-2†（圆柱）','6150AD-b/H（圆柱）','1 L等效球']

def draw_panel(ax,d,direction):
    for j,m in enumerate(models):
        rr=[r for r in rows if (r['distance_m'],r['model'],r['direction'],r['status'])==(d,m['model'],direction,'valid')]
        ax.plot([r['offset_cm'] for r in rr],[r['position_bias_pct'] for r in rr],color=colors[j],
            ls=styles[j],lw=1.25,marker=markers[j],ms=2.2,label=labels[j])
        if len(rr)<20*d+1:
            ax.plot([rr[0]['offset_cm'],rr[-1]['offset_cm']],
                [rr[0]['position_bias_pct'],rr[-1]['position_bias_pct']],
                's',mfc='white',mec=colors[j],ms=5)
    ax.axhspan(-5,5,color='#b2df8a',alpha=.15)
    ax.axhline(0,color='gray',lw=.6)
    ax.set(title=f'源距 {d} m · {"水平移动" if direction=="水平x" else "竖直移动"}',
        xlabel='敏感区中心偏移 / cm',ylabel='体积平均值相对标称位置变化 / %',
        xlim=(-10*d,10*d),ylim=(-60,6))
    ax.grid(alpha=.18)

def save(fig,name):
    for ext in ['png','pdf','svg']:
        fig.savefig(OUT/'图件'/f'{name}.{ext}',bbox_inches='tight',dpi=220,facecolor='white')
    plt.close(fig)

def finish(fig,ax):
    handles,names=ax.get_legend_handles_labels()
    fig.legend(handles,names,loc='outside lower center',ncol=3,fontsize=9)

fig,axs=plt.subplots(2,3,figsize=(12,7),layout='constrained',sharey=True)
for i,direction in enumerate(['水平x','竖直z']):
    for j,d in enumerate([1,2,3]):draw_panel(axs[i,j],d,direction)
finish(fig,axs[0,0]);save(fig,'定位偏差_水平与竖直_两行三列')
for direction,name in [('水平x','定位偏差_水平移动'),('竖直z','定位偏差_竖直移动')]:
    fig,axs=plt.subplots(1,3,figsize=(12,3.9),layout='constrained',sharey=True)
    for ax,d in zip(axs,[1,2,3]):draw_panel(ax,d,direction)
    finish(fig,axs[0]);save(fig,name)

caption='''五种真实尺寸敏感区与1 L等效空气球在场边缘的平均场值下降程度不同。
上排为水平x移动，下排为竖直z移动；三列依次为距源1、2、3 m。每个对象保持中心表格中的单一摆放，移动时不旋转。
纵轴b_pos=[Kmean(偏移)/Kmean(标称位置)-1]×100%，分母为同一对象在同一源距的未偏移体积平均值，不是中心体素值。
全部曲线用1 cm扫描数据绘制；扫描范围为±10、±20、±30 cm。绿色带为±5%的比较判据，不代表既定法规限值。
空心方块表示体积受原网格覆盖限制的端点；3 m处1 L等效球只能移动至±29 cm，不向±30 cm外推。
* 两款滨松按H沿束轴的既定单一摆放计算，正常检定方向尚未核实；† 44-2按前入口窗朝向源，具体检定证书方向尚未核实。相应曲线是条件结果。
结果是既有自由场空气碰撞比释动能的几何平均，不是仪器实际示值；原网格1 cm，部分体素权重不增加输运空间分辨率。本轮未传播统计误差。
中心体积平均偏差仍保留为上级目录中的表格，不新增中心偏差图。原始输运及论文Word未修改。'''
(OUT/'图注与计算说明.txt').write_text(caption,encoding='utf-8-sig')
(OUT/'数据'/'计算来源.json').write_text(json.dumps(dict(inputs=inputs,
    formula='100*(volume_mean_at_offset/volume_mean_at_nominal-1)',
    transport_rerun=False,rotation_sweep=False,step_cm=1,
    definition_source=str(source),conditional_models=['滨松 C12137','滨松 C12137-01','Ludlum 44-2']),ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copyfile(__file__,OUT/'脚本'/Path(__file__).name)
gallery=''.join(f'<h2>{html.escape(p.stem)}</h2><img src="图件/{p.name}"><p><a href="图件/{p.stem}.pdf">PDF</a> · <a href="图件/{p.stem}.svg">SVG</a></p>' for p in sorted((OUT/'图件').glob('*.png')))
(OUT/'定位偏差图表总览.html').write_text('<!doctype html><html lang="zh"><meta charset="utf-8"><title>固定摆放定位偏差</title><style>body{max-width:1250px;margin:30px auto;font:16px "Microsoft YaHei",sans-serif;padding:0 20px}img{width:100%}pre{white-space:pre-wrap;line-height:1.7}</style><h1>固定摆放的水平、竖直定位偏差</h1><pre>'+html.escape(caption)+'</pre>'+gallery+'</html>',encoding='utf-8')
print('OUTPUT:',OUT)
