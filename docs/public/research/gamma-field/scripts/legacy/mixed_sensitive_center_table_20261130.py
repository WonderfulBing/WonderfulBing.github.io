"""Centre volume averages: five actual detector dimensions plus 1 L sphere.

No plots, orientation sweep, detector response calculation, or transport run.
Unverified calibration poses are explicitly conditional, never certified poses.
"""
from pathlib import Path
import ast, csv, json, math, hashlib, shutil
import numpy as np

BASE=Path(r'D:\工作\2.均匀性研究')
OUT=BASE/'04_后处理数据与分析'/'五种真实敏感区_中心体积平均表_20261130'
OUT.mkdir(parents=True,exist_ok=True)
CENTER=np.array([35,10,35])

def import_functions(path,names):
    tree=ast.parse(path.read_text(encoding='utf-8'))
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in names:
            exec(compile(ast.Module(body=[node],type_ignores=[]),str(path),'exec'),globals())

import_functions(BASE/'06_代码与脚本'/'02_数据后处理与统计'/'cube5_deep_volumes.py',{'cube_weights','round_weights'})
import_functions(BASE/'06_代码与脚本'/'02_数据后处理与统计'/'five_sensitive_volumes_20261130.py',{'circle_area_cell','cylinder','load_field','mean_at'})
GAUSS={n:np.polynomial.legendre.leggauss(n) for n in [32,64]}

KROMEK='https://info.kromek.com/hubfs/Brochures/AARM%20A4%20Brochure%20Rev4%20240828.pdf?hsLang=en'
HAM='https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/c12137_series_kacc1196e.pdf'
models=[
    dict(model='Kromek D3S（γ晶体）',shape='正方体',material='CsI(Tl)',published_size_mm='25.4×25.4×25.4',
        source=KROMEK,pose='立方体各边沿x、y、z；不作朝向比较',
        pose_status='立方体交换三个坐标轴不改变本几何采样体；不据此认定整机角响应相同',
        kernel=cube_weights([2.54,2.54,2.54])),
    dict(model='滨松 C12137',shape='长方体',material='CsI(Tl)',published_size_mm='13×13×20（W×D×H）',
        source=HAM,pose='计算坐标x×y×z=13×20×13 mm；H沿束轴',
        pose_status='尺寸已核实；统一检定方向未核实；本行是所列单一固定摆放的条件计算',
        kernel=cube_weights([1.3,2.,1.3])),
    dict(model='滨松 C12137-01',shape='长方体',material='CsI(Tl)',published_size_mm='38×38×25（W×D×H）',
        source=HAM,pose='计算坐标x×y×z=38×25×38 mm；H沿束轴',
        pose_status='尺寸已核实；统一检定方向未核实；本行是所列单一固定摆放的条件计算',
        kernel=cube_weights([3.8,2.5,3.8])),
    dict(model='Ludlum 44-2',shape='圆柱体',material='NaI(Tl)',published_size_mm='Φ25.4×25.4',
        source='https://ludlums.com/images/product_manuals/M44-2.pdf',pose='入口窗面朝向源；圆柱轴沿束轴y',
        pose_status='厂家说明书确认前入口窗及晶体中心标记；本文以入口窗正入射固定摆放，具体证书检定方向未核实',
        kernel=cylinder(2.54,2.54,axis=1,n=64)),
    dict(model='Automess 6150AD-b/H',shape='圆柱体',material='有机塑料闪烁体',published_size_mm='Φ76.2×76.2（3 inch×3 inch）',
        source='https://www.automess.de/assets/documents/en/Prospekt_ADb_E.pdf',pose='圆形前端面朝向源；圆柱轴沿束轴y',
        pose_status='厂家明确0°入射方向垂直圆形前端面',kernel=cylinder(7.62,7.62,axis=1,n=64)),
    dict(model='1 L等效空气球（参考）',shape='球体',material='等效空气采样区',published_size_mm=f'等效球直径{20*(3000/(4*np.pi))**(1/3):.5f}',
        source='用户指定标称体积1000 cm3；半径按等体积球计算',pose='球心位于标称中心；球形无需朝向参数',
        pose_status='满空气等效球，不是PTW32002真实腔体全结构',kernel=round_weights('sphere',2*(3000/(4*np.pi))**(1/3),n=20))
]

def write(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

details=[];provenance=[];checks=[]
for d in [1,2,3]:
    K,R,info=load_field(d);provenance.append(info);k0=float(K[tuple(CENTER)])
    for m in models:
        index,w,volume=m['kernel'];mean=mean_at(K,m['kernel'],CENTER)
        assert abs(w.sum()/volume-1)<1e-4
        details.append(dict(distance_m=d,model=m['model'],shape=m['shape'],volume_cm3=float(volume),
            K0_Gy_per_source_photon=k0,Kmean_Gy_per_source_photon=mean,
            bV_center_minus_mean_pct=100*(1-mean/k0),kV_center_over_mean=k0/mean,
            pose=m['pose'],pose_status=m['pose_status']))
        if d==1:
            checks.append(dict(model=m['model'],analytic_volume_cm3=float(volume),integrated_volume_cm3=float(w.sum()),
                integration_relative_error_pct=float(100*(w.sum()/volume-1)),overlapping_voxels=len(w)))

table=[]
for m in models:
    r=dict(对象=m['model'],敏感体形状=m['shape'],厂家尺寸_mm=m['published_size_mm'],体积_cm3=float(m['kernel'][2]))
    for d in [1,2,3]:
        v=next(r for r in details if r['distance_m']==d and r['model']==m['model'])
        r[f'{d}m_中心减平均偏差_pct']=v['bV_center_minus_mean_pct']
    r.update(单一摆放=m['pose'],摆放证据状态=m['pose_status']);table.append(r)
write('中心体积平均偏差_汇总表.csv',table)
write('中心体积平均_原始均值与系数.csv',details)
write('几何积分体积核对.csv',checks)
write('敏感区尺寸与摆放依据.csv',[{k:v for k,v in m.items() if k!='kernel'} for m in models])

# Existing reference values must be reproduced; no new transport is performed.
old=BASE/'04_后处理数据与分析'/'五种仪器敏感区_体积平均与定位响应_20261130'/'数据'/'03_中心体积平均效应.csv'
previous=list(csv.DictReader(old.open(encoding='utf-8-sig')))
for model,oldname in [('Ludlum 44-2','44-2'),('Automess 6150AD-b/H','6150AD-b/H'),('1 L等效空气球（参考）','1 L等效球')]:
    for d in [1,2,3]:
        r=next(r for r in details if r['model']==model and r['distance_m']==d)
        p=next(p for p in previous if p['model']==oldname and int(p['distance_m'])==d and p['orientation'] in ['parallel_y','sphere'])
        assert abs(r['Kmean_Gy_per_source_photon']/float(p['K_mean_Gy_per_source_photon'])-1)<1e-12

notes=[
    '五种真实敏感区中心体积平均偏差（表格版，2026-11-30）',
    '本次不画图，不做朝向扫描，不做定位移动扫描，不重跑输运，不改论文Word或历史结果。',
    '选型：D3S正方体、两款滨松长方体、44-2与6150AD-b/H两款圆柱，另有1 L等效球。',
    '计算量为既有空气碰撞比释动能场的几何空间平均，不是晶体吸收剂量或仪器示值。',
    'Kmean=sum(K_i * V_overlap_i)/sum(V_overlap_i)；K0为束轴中心原1 cm3体素均值。',
    'bV=(K0-Kmean)/K0×100%。正值表示中心体素值高于体积平均值，负值表示体积平均值较高。',
    '体素内部按原得分常数处理；长方体交叠体积精确计算，圆柱/球使用部分体素数值积分。',
    '每个对象只计算表中列出的单一摆放。Automess有明确0°方向依据；D3S立方体沿三坐标轴的边互换不改变几何，但仪器响应仍可能有角度依赖。',
    '关键限制：滨松是探测模块而非带统一检定规程的整机。厂家尺寸表不能证明统一检定方向。两行结果按H沿束轴进行条件计算，不能在论文中标成已经确认的正常检定方向结果。',
    'Ludlum按原厂注明的前入口窗正入射，具体检定证书方向未获得；不声称已核对站内证书摆放。',
    '若必须只采用已经证实的站内正常检定方向，方向待核实的各行暂不进入正式结论。',
    '1 L球仅为满空气等效采样区，不能当作PTW32002真实腔体。',
    '本次仍用1 cm原网格；不把数值积分精度当作输运空间分辨率。未传播统计误差，不据微小差异判定型号优劣。',
    '中心、球及两款圆柱结果已与上一轮对应数据逐项复现；原始数据路径和SHA256见计算来源.json。',
    '', '表格（百分数，保留三位小数用于展示）：',
    '对象 | 敏感体形状 | 体积/cm3 | 1m bV/% | 2m bV/% | 3m bV/%'
]
for m,r in zip(models,table):
    vals=[r[f'{d}m_中心减平均偏差_pct'] for d in [1,2,3]]
    notes.append(f"{m['model']} | {m['shape']} | {m['kernel'][2]:.3f} | "+' | '.join(f'{v:+.3f}' for v in vals))
(OUT/'计算说明与表格.txt').write_text('\n'.join(notes),encoding='utf-8-sig')
(OUT/'计算来源.json').write_text(json.dumps(dict(inputs=provenance,transport_rerun=False,
    original_engine='MCNP5',plotting_performed=False,orientation_sweep=False,position_scan=False,
    conditional_rows=['滨松 C12137','滨松 C12137-01'],manuscript_modified=False),ensure_ascii=False,indent=2),encoding='utf-8')
shutil.copyfile(__file__,OUT/Path(__file__).name)
print('\n'.join(notes[-8:]));print('OUTPUT:',OUT)
