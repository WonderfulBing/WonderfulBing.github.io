import numpy as np

import math

GAUSS={n:np.polynomial.legendre.leggauss(n) for n in [32,64]}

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