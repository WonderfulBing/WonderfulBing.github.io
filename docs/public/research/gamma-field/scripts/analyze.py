"""Recompute the manuscript's data from archived 1 cm meshes. No MCNP launch."""
from pathlib import Path
import csv,json,hashlib,re
import numpy as np
from geometry import cube_weights,round_weights,cylinder
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'generated/data';OUT.mkdir(parents=True,exist_ok=True)
C=np.array([35,10,35])
LABELS=['25.4×25.4×25.4 mm','13×13×20 mm','38×38×25 mm','Ø25.4×25.4 mm','Ø76.2×76.2 mm','1 L sphere (Ø124.07 mm)']
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(name,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def field(d,tally=114):
    a=[];active=None
    for line in (ROOT/f'raw/{d}m/mesh.txt').open(encoding='ascii'):
        if 'Mesh Tally Number' in line:active=int(line.split()[-1])
        if active==tally and len(line.split())==6:
            try:a.append(list(map(float,line.split())))
            except ValueError:pass
    a=np.array(a);assert a.shape==(105861,6)
    coords=[np.unique(a[:,i]) for i in [1,2,3]]
    assert [len(c) for c in coords]==[71,21,71]
    idx=tuple(np.searchsorted(c,a[:,i]) for c,i in zip(coords,[1,2,3]))
    K=np.zeros((71,21,71));R=np.zeros_like(K);K[idx]=a[:,4];R[idx]=a[:,5]
    return K,R,coords
def mean(K,kernel,center=C):
    ix,w,_=kernel;idx=ix+center
    if (idx<0).any() or (idx>=K.shape).any():return None
    return float((w/w.sum())@K[tuple(idx.T)])
def kernels():
    return [cube_weights([2.54]*3),cube_weights([1.3,2,1.3]),cube_weights([3.8,2.5,3.8]),
            cylinder(2.54,2.54,1,64),cylinder(7.62,7.62,1,64),round_weights('sphere',2*(3000/(4*np.pi))**(1/3),n=20)]
def main():
    center=[];scans=[];uniform=[];checks=[];expected=read(ROOT/'data/reference/center_means.csv');oldscan=read(ROOT/'data/reference/position_scans.csv')
    maxmean=0.;maxscan=0.
    for d in [1,2,3]:
        K,R,coords=field(d);k0=float(K[tuple(C)]);sphere=mean(K,kernels()[-1]);plane=K[:,10,:];ratio=plane/k0;dev=100*(ratio-1);mask=abs(dev)<=5
        ix,iz=np.where(mask)
        uniform.append(dict(distance_m=d,width_x_cm=int(ix.max()-ix.min()+1),width_z_cm=int(iz.max()-iz.min()+1),area_cm2=int(mask.sum()),min_pct=float(dev[mask].min()),max_pct=float(dev[mask].max()),U_pct=float(abs(dev[mask]).max())))
        np.savez_compressed(OUT/f'field_{d}m.npz',K=K,R=R,x=coords[0],y=coords[1],z=coords[2])
        source_rows=[]
        for i in range(71):
            for j in range(71):source_rows.append(dict(dx_cm=i-35,dz_cm=j-35,K=plane[i,j],R=R[i,10,j],K_over_center=ratio[i,j],pass_5pct=int(mask[i,j])))
        write(f'plane_{d}m.csv',source_rows)
        for n,kernel in enumerate(kernels()):
            avg=mean(K,kernel);orig=next(r for r in expected if int(r['distance_m'])==d and r['model']==list(dict.fromkeys(x['model'] for x in expected))[n])
            maxmean=max(maxmean,abs(avg/float(orig['Kmean_Gy_per_source_photon'])-1))
            center.append(dict(distance_m=d,region=n,dimensions=LABELS[n],volume_cm3=kernel[2],K0=k0,Kmean=avg,mean_minus_center_pct=100*(avg/k0-1),mean_minus_sphere_pct=100*(avg/sphere-1)))
            for direction,axis in [('水平x',0),('竖直z',2)]:
                for offset in range(-10*d,10*d+1):
                    c=C.copy();c[axis]+=offset;value=mean(K,kernel,c)
                    entry=dict(distance_m=d,region=n,direction='x' if axis==0 else 'z',offset_cm=offset,status='outside_original_mesh' if value is None else 'valid',Kmean='' if value is None else value,position_bias_pct='' if value is None else 100*(value/avg-1))
                    scans.append(entry)
                    old=next(r for r in oldscan if int(r['distance_m'])==d and r['model']==orig['model'] and r['direction']==direction and int(r['offset_cm'])==offset)
                    assert old['status']==entry['status']
                    if value is not None:maxscan=max(maxscan,abs(entry['position_bias_pct']-float(old['position_bias_pct'])))
        assert int(mask.sum())=={1:293,2:1225,3:2800}[d]
    write('center_means.csv',center);write('position_scans.csv',scans);write('table3_uniformity.csv',uniform)
    table4=[]
    for n in range(5):
        rr=[next(r for r in center if r['distance_m']==d and r['region']==n) for d in [1,2,3]]
        table4.append(dict(volume_cm3=rr[0]['volume_cm3'],dimensions=LABELS[n],**{f'{r["distance_m"]}m_deviation_pct':r['mean_minus_sphere_pct'] for r in rr}))
    write('table4_sphere_comparison.csv',table4)
    # Tables 1/2 are input metadata, not transport tallies. Preserve manuscript row order.
    import shutil
    for n in [1,2]:shutil.copyfile(ROOT/f'data/reference/paper_table{n}.csv',OUT/f'table{n}.csv')
    assert maxmean<1e-12 and maxscan<1e-10
    report=dict(transport_rerun=False,all_three_distances=True,max_relative_center_mean_difference=maxmean,max_position_difference_percentage_points=maxscan,areas_cm2=[r['area_cm2'] for r in uniform],comparison='full-precision archived CSV; common mesh and original quadrature',covariance_or_uncertainty_validation=False)
    (ROOT/'generated/numerical_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
