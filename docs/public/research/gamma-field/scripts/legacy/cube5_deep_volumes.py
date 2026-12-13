from pathlib import Path
import os,csv,json,math
ROOT=Path(r'D:\工作\2.均匀性研究\outputs\Cube5_研究深化_20261117');DATA=ROOT/'数据';FIG=ROOT/'图件'
os.environ['MPLCONFIGDIR']=str(ROOT/'matplotlib')
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=r'C:\Windows\Fonts\msyh.ttc').get_name(),'font.size':10,'axes.unicode_minus':False,'svg.fonttype':'none','pdf.fonttype':42})
def write(name,rows):
    with (DATA/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def save(fig,name):
    for ext in ['png','svg','pdf']:fig.savefig(FIG/f'{name}.{ext}',bbox_inches='tight',dpi=180,facecolor='white')
    plt.close(fig)
def cube_weights(size):
    inds=[np.arange(-math.ceil(l/2+.5),math.ceil(l/2+.5)+1) for l in size]
    ws=[np.maximum(0,np.minimum(a+.5,l/2)-np.maximum(a-.5,-l/2)) for a,l in zip(inds,size)]
    mask=(ws[0][:,None,None]*ws[1][None,:,None]*ws[2][None,None,:])
    ix=np.array(np.meshgrid(*inds,indexing='ij')).reshape(3,-1).T;v=mask.ravel();return ix[v>1e-12],v[v>1e-12],float(np.prod(size))
def round_weights(kind,D,L=None,axis=1,n=8):
    radius=D/2;bounds=[radius]*3
    if kind=='cylinder':bounds[axis]=L/2
    inds=[np.arange(-math.ceil(b+.5),math.ceil(b+.5)+1) for b in bounds]
    ix=np.array(np.meshgrid(*inds,indexing='ij')).reshape(3,-1).T;w=np.zeros(len(ix))
    # Gauss integration in two coordinates; exact intersection length along the third.
    nodes,ww=np.polynomial.legendre.leggauss(n);nodes=nodes/2;ww=ww/2
    if kind=='sphere':
        for u,wu in zip(nodes,ww):
            for v,wv in zip(nodes,ww):
                rad2=radius**2-(ix[:,0]+u)**2-(ix[:,2]+v)**2;half=np.sqrt(np.maximum(rad2,0));length=np.maximum(0,np.minimum(ix[:,1]+.5,half)-np.maximum(ix[:,1]-.5,-half));w+=length*wu*wv*(rad2>0)
        expected=4*np.pi*radius**3/3
    else:
        perp=[j for j in range(3) if j!=axis];length=np.maximum(0,np.minimum(ix[:,axis]+.5,L/2)-np.maximum(ix[:,axis]-.5,-L/2))
        lo=np.maximum(ix[:,perp[0]]-.5,-radius);hi=np.minimum(ix[:,perp[0]]+.5,radius);span=np.maximum(0,hi-lo)
        for u,wu in zip(nodes,ww):
            coord=(hi+lo)/2+u*span;half=np.sqrt(np.maximum(0,radius**2-coord**2));lb=np.maximum(0,np.minimum(ix[:,perp[1]]+.5,half)-np.maximum(ix[:,perp[1]]-.5,-half));w+=length*lb*span*wu
        expected=np.pi*radius**2*L
    return ix[w>1e-12],w[w>1e-12],expected

class Field:
    def __init__(self,d):
        a=np.load(DATA/f'field_{d}m.npz');self.K=a['K'];self.R=a['R'];self.sigma=self.K*self.R;self.k0=self.K[35,10,35];self.d=d
    def metric(self,weights,offset=(0,0,0)):
        ind,w,expected=weights;idx=ind+np.array([35,10,35])+offset
        if (idx<0).any() or (idx>=np.array(self.K.shape)).any():return None
        ii=tuple(idx.T);v=self.K[ii];sig=self.sigma[ii];p=w/w.sum();avg=p@v;ic=np.array([35,10,35])+offset;kc=self.K[tuple(ic)];s0=self.sigma[tuple(ic)]
        b=avg/kc-1;kv=kc/avg
        # First-order covariance-free upper bounds: sum |gradient_i| sigma_i.
        g=p/kc;gk=-kc*p/avg**2
        hit=np.where(np.all(idx==ic,axis=1))[0]
        extra=s0*avg/kc**2 if not len(hit) else 0;extrak=s0/avg if not len(hit) else 0
        if len(hit):g[hit[0]]-=avg/kc**2;gk[hit[0]]+=1/avg
        ub=100*(np.sum(abs(g)*sig)+extra);uk=np.sum(abs(gk)*sig)+extrak
        lo=np.maximum(v-sig,0)/(kc+s0);hi=(v+sig)/(kc-s0)
        if len(hit):lo[hit[0]]=hi[hit[0]]=1.
        low_abs=np.where((lo<=1)&(hi>=1),0,np.minimum(abs(lo-1),abs(hi-1)))
        U_box_low=100*np.max(low_abs);U_box_high=100*np.max(np.maximum(abs(lo-1),abs(hi-1)))
        # Axis-line and transverse-plane diagnostics are not an additive partition.
        iy=np.unique(idx[:,1]);xz=np.unique(idx[:,[0,2]],axis=0)
        uax=100*np.max(abs(self.K[ic[0],iy,ic[2]]/kc-1));utr=100*np.max(abs(self.K[xz[:,0],ic[1],xz[:,1]]/kc-1))
        return {'K_average':avg,'K_center_voxel':kc,'bV_pct':100*b,'kV':kv,'U_internal_pct':100*np.max(abs(v/kc-1)),
            'u_mean_cov_upper':p@sig,'u_mean_independent_voxels_assumption':math.sqrt(np.sum((p*sig)**2)),
            'u_bV_cov_upper_pct':ub,'u_kV_cov_upper':uk,'U_input_1sigma_box_lower_pct':U_box_low,'U_input_1sigma_box_upper_pct':U_box_high,'U_axisline_pct':uax,'U_transverseplane_pct':utr,
            'A_axis_pct':100*(avg/self.k0-1),'n_voxels':len(w),'volume_quadrature_cm3':float(w.sum()),'volume_exact_cm3':expected,
            'quadrature_volume_error_pct':100*(w.sum()/expected-1)}
fields={d:Field(d) for d in [1,2,3]}
D1L=(6000/np.pi)**(1/3)
SHAPES={'C4':cube_weights([4]*3),'C6':cube_weights([6]*3),'B824':cube_weights([8,2,4]),'sphere_1L':round_weights('sphere',D1L,n=12),
    'NaI_3inch_parallel':round_weights('cylinder',7.62,7.62,axis=1,n=12),'NaI_3inch_perp_x':round_weights('cylinder',7.62,7.62,axis=0,n=12),
    'param_cylinder_D2_L6_parallel':round_weights('cylinder',2,6,axis=1,n=12),'param_cylinder_D2_L6_perp_x':round_weights('cylinder',2,6,axis=0,n=12),
    'finger_illustrative_D0p6_L2_parallel_UNRESOLVED':round_weights('cylinder',.6,2,axis=1,n=20)}
shapemeta=[]
for name,weights in SHAPES.items():shapemeta.append({'shape':name,'n_voxels_at_center':len(weights[1]),'exact_volume_cm3':weights[2],'quadrature_volume_cm3':weights[1].sum(),'volume_error_pct':100*(weights[1].sum()/weights[2]-1),'material':'air sampling geometry only; NaI name denotes dimensions, not scintillator response','status':'under-resolved at 1cm' if 'UNRESOLVED' in name else 'free-field geometric averaging'})
write('形状与积分体积核对.csv',shapemeta)
allrows=[];centerrows=[]
for d,field in fields.items():
    for shape,w in SHAPES.items():
        r=field.metric(w);centerrows.append({'distance_m':d,'shape':shape,**r})
        for direction,ia in [('x',0),('z',2)]:
            for off in range(-35,36):
                offset=np.zeros(3,dtype=int);offset[ia]=off;r=field.metric(w,offset)
                if r is not None:allrows.append({'distance_m':d,'shape':shape,'direction':direction,'offset_cm':off,**r})
    print('volume profiles',d,flush=True)
write('所有形状_束轴平均与一阶不确定度上界.csv',centerrows);write('所有形状_1cm离轴扫描.csv',allrows)

# Dimensionless comparisons are tested for fixed cubes, not asserted universal for all shapes.
dim=[];size_scan=[]
for d,field in fields.items():
    for q in np.linspace(.01,.06,11):
        side=q*100*d;r=field.metric(cube_weights([side]*3))
        if r:
            # Center reference is itself a 1cm cube average: subtract h^2 term.
            b_analytic=100*(side**2-1)/(12*(100*d)**2)
            dim.append({'distance_m':d,'side_cm':side,'a_over_d':q,'bV_analytic_second_order_pct':b_analytic,'kV_analytic_second_order':1/(1+b_analytic/100),**r})
    for side in np.arange(1,20.001,.25):
        r=field.metric(cube_weights([side]*3));size_scan.append({'distance_m':d,'side_cm':side,**r})
write('无量纲立方体曲线.csv',dim);write('轴上尺寸扫描.csv',size_scan)
amax=[]
for d in [1,2,3]:
    for lim in [1,2,3,5,10]:
        rs=[r for r in size_scan if r['distance_m']==d];prefix=[]
        for r in rs:
            if abs(r['bV_pct'])<=lim and r['U_internal_pct']<=lim:prefix.append(r)
            else:break
        mx=prefix[-1]['side_cm'] if prefix else 0
        amax.append({'distance_m':d,'criterion_pct':lim,'largest_prefix_cube_side_cm':mx,'upper_scan_limit_cm':20,'censored_by_size_scan':bool(mx==20),'rule':'axis centered, both abs(bV) and internal U <= limit; contiguous from smallest sampled side','voxel_step_cm':1,'side_search_step_cm':.25})
write('最大允许立方体边长_条件点估计.csv',amax)

passes=[]
fig,axs=plt.subplots(3,3,figsize=(11,10),layout='constrained')
for row,(shape,w) in enumerate((k,SHAPES[k]) for k in ['C4','C6','B824']):
    for col,(d,field) in enumerate(fields.items()):
        image=np.full((61,61),np.nan)
        for ix,x in enumerate(range(-30,31)):
            for iz,z in enumerate(range(-30,31)):
                r=field.metric(w,(x,0,z))
                if r is None:continue
                passed=abs(r['A_axis_pct'])<=5 and r['U_internal_pct']<=5;image[iz,ix]=int(passed)
                passes.append({'distance_m':d,'shape':shape,'dx_cm':x,'dz_cm':z,'A_axis_pct':r['A_axis_pct'],'U_internal_pct':r['U_internal_pct'],'pass_5pct':passed})
        ax=axs[row,col];ax.imshow(image,origin='lower',extent=(-30.5,30.5,-30.5,30.5),cmap='Blues',vmin=0,vmax=1,interpolation='none');ax.set(title=f'{shape}, {d} m',xlabel='x / cm',ylabel='z / cm',aspect='equal')
save(fig,'图6_每厘米候选中心通过图');write('每厘米候选中心通过图.csv',passes)

fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
for d,ax in zip([1,2,3],axs):
    for shape in ['C4','C6','B824']:
        tangent=float(np.load(DATA/f'field_{d}m.npz')['tangent'])
        rs=[r for r in allrows if r['distance_m']==d and r['shape']==shape and r['direction']=='x' and abs(r['offset_cm'])<=100*d*tangent];ax.plot([r['offset_cm'] for r in rs],[r['U_internal_pct'] for r in rs],'.-',lw=1,ms=3,label=shape)
    ax.set(title=f'{d} m',xlabel='水平离轴 / cm',ylabel='内部最大偏离 / %',yscale='log',ylim=(.5,150));ax.legend();ax.grid(alpha=.2)
save(fig,'图4_内部偏离对数轴')
fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for d in [1,2,3]:
    rows=[r for r in dim if r['distance_m']==d];q=[r['a_over_d'] for r in rows]
    axs[0].errorbar(q,[r['kV'] for r in rows],yerr=[r['u_kV_cov_upper'] for r in rows],fmt='.-',lw=1,label=f'{d} m（保守u上界）')
    axs[1].plot(q,[r['U_internal_pct'] for r in rows],'.-',label=f'{d} m')
axs[0].plot(q,[1/(1+x*x/12) for x in q],'k--',label='连续点源二阶近似');axs[0].set(ylabel='kV');axs[1].set(ylabel='内部最大偏离 / %')
for ax in axs:ax.set_xlabel('立方体边长 a / 源距 d');ax.legend(fontsize=8);ax.grid(alpha=.2)
save(fig,'图5_无量纲曲线检验')
fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for d in [1,2,3]:
    rows=[r for r in amax if r['distance_m']==d];axs[0].plot([r['criterion_pct'] for r in rows],[r['largest_prefix_cube_side_cm'] for r in rows],'.-',label=f'{d} m')
for shape in ['C4','C6','B824','sphere_1L','NaI_3inch_parallel','NaI_3inch_perp_x']:
    rows=[r for r in centerrows if r['shape']==shape];axs[1].plot([r['distance_m'] for r in rows],[r['U_internal_pct'] for r in rows],'.-',label=shape)
axs[0].set(xlabel='共同阈值 / %',ylabel='轴上最大连续通过边长 / cm');axs[1].set(xlabel='源距 / m',ylabel='轴上内部最大偏离 / %')
for ax in axs:ax.legend(fontsize=7);ax.grid(alpha=.2)
save(fig,'图7_允许尺寸与形状比较')

# Full 3D sphere overlap weighting: integrates over axial variation, not just a 1D kernel.
convolution=[];convwidth=[]
for d in [1,2,3]:
    field=fields[d];rows=[]
    for dr in ['x','z']:
        p=[r for r in allrows if r['distance_m']==d and r['shape']=='sphere_1L' and r['direction']==dr]
        center=next(r['K_average'] for r in p if r['offset_cm']==0)
        peak=max(r['K_average'] for r in p)
        for r in p:
            item={'distance_m':d,'direction':dr,'offset_cm':r['offset_cm'],'sphere_mean':r['K_average'],'relative_sphere_center':r['K_average']/center,'relative_profile_peak':r['K_average']/peak};convolution.append(item);rows.append(item)
        for lim in [1,5]:
            for ref in ['relative_sphere_center','relative_profile_peak']:
                passed=[]
                for r in sorted({abs(r['offset_cm']) for r in p}):
                    val=[a[ref] for a in rows if a['direction']==dr and abs(a['offset_cm'])<=r]
                    if all(abs(v-1)<=lim/100 for v in val):passed.append(r)
                    else:break
                convwidth.append({'distance_m':d,'direction':dr,'criterion_pct':lim,'normalization':ref,'symmetric_sampled_diameter_cm':2*max(passed) if passed else 0,'center_step_cm':1,'support_limited_3m':d==3})
write('1L球三维卷积剖面.csv',convolution);write('1L球卷积均匀范围.csv',convwidth)
fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
raw=list(csv.DictReader((DATA/'1cm直接剖面.csv').open(encoding='utf-8-sig')))
for ax,dr in zip(axs,['x','z']):
    a=[r for r in raw if r['distance_m']=='3' and r['direction']==dr];b=[r for r in convolution if r['distance_m']==3 and r['direction']==dr]
    ax.plot([float(r['offset_cm']) for r in a],[float(r['ratio_center']) for r in a],'.-',label='1 cm³原体素');ax.plot([r['offset_cm'] for r in b],[r['relative_sphere_center'] for r in b],'.-',label='1 L球三维平均（完整覆盖点）')
    ax.axhline(.95,c='gray',ls='--',lw=.7);ax.set(title=f'3 m，{dr}方向',xlabel='离轴距离 / cm',ylabel='相对各自中心',ylim=(0,1.08));ax.legend(fontsize=8);ax.grid(alpha=.2)
save(fig,'图8_1L球三维平均与原剖面')

# Exact inverse-square axial tolerance, positive and negative directions differ slightly.
tolerances=[]
for d in [1,2,3]:
    for pct in [.5,1,2,3,5]:
        t=pct/100;neg=1000*d*(1-1/math.sqrt(1+t));pos=1000*d*(1/math.sqrt(1-t)-1)
        tolerances.append({'distance_m':d,'allowed_response_pct':pct,'toward_source_mm':neg,'away_from_source_mm':pos,'symmetric_tolerance_mm':min(neg,pos),'first_order_mm':1000*d*t/2,'basis':'ideal point-source inverse-square, axis only; not measured positioning uncertainty'})
write('定位容差表_解析基线.csv',tolerances)

# Verify numerical overlap sensitivity once; this is integration quadrature, not transport grid convergence.
quad=[]
for shape in ['sphere','cylinder']:
    for n in [8,12,20]:
        w=round_weights(shape,D1L if shape=='sphere' else 7.62,None if shape=='sphere' else 7.62,axis=1,n=n)
        for d,f in fields.items():quad.append({'shape':shape,'quadrature_order':n,'distance_m':d,**f.metric(w)})
write('部分体素积分阶数对照.csv',quad)
(DATA/'体积指标定义.json').write_text(json.dumps({'reference':'central single 1cm3 voxel; not mathematical point','bV':'100*(volume_average/local_center_voxel-1)','kV':'local_center_voxel/volume_average','U_internal':'100*max(abs(intersecting_original_voxel/local_center_voxel-1))','u_cov_upper':'first-order sum(abs(gradient_i)*sigma_i); unknown covariance bounded, not empirical 95% CI','components':'axis-line and transverse-plane diagnostics, not an additive decomposition of maximum','dimensionless':'collapse is tested, not assumed; fixed shape/aspect and normalized offsets also required','sphere_D_cm':D1L,'NaI':'free-air averaging over crystal-size cylinder only; no NaI response model','small_finger':'illustrative dimensions; under-resolved by 1cm transport grid'},indent=2),encoding='utf-8')
print(json.dumps({'center_results':centerrows,'amax':amax,'convolution_width':convwidth},ensure_ascii=False,default=float,indent=2))
