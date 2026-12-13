exec(open(r'D:\工作\2.均匀性研究\work\submission_20261121\inspect_figures.py',encoding='utf-8').read().split('for f in files:')[0])
import re
W=Path(r'D:\工作\2.均匀性研究\work\submission_20261121')
mapping={'1 m统计位置':'1 m','3 m参考位置':'3 m','5×5×5 cm空气腔':'Air cavity: 5 × 5 × 5 cm','六片钨合金光阑':'Six W-alloy diaphragms','内壁 R=5.50 m':'Inner R = 5.50 m','外壁 R=5.80 m':'Outer R = 5.80 m','混凝土壁厚0.30 m':'Concrete: 0.30 m','内径8.287 cm':'ID 8.287 cm','外径11.287 cm':'OD 11.287 cm','净高5.00 m':'Clear height: 5.00 m','出射方向 +Y':'Emission +Y','地面Z=0，顶面Z=5.00 m':'Floor Z = 0; roof Z = 5.00 m','外底面−0.30 m，外顶面5.30 m':'Outer: Z = −0.30 to 5.30 m','源 S（1.60, −2.50）m':'S (1.60, −2.50) m','源中心高1.50 m':'Source height: 1.50 m','源（160, −250, 150）cm':'S (160, −250, 150) cm','空气':'Air','铅':'Lead','钢':'Steel','钨合金':'W alloy','混凝土（场地图）':'Concrete','空气出射通道':'Air channel','孔壁延长线交点（锥顶）':'Virtual cone apex','Y≈−273.08 cm，Z=150 cm':'Y ≈ −273.08 cm; Z = 150 cm','距源后方约23.08 cm；半开角3.70°':'23.08 cm behind source; half-angle 3.70°','第1片入口内径5.830 cm':'Inlet ID: 5.830 cm','第6片出口':'Diaphragm 6 outlet','（a）场地俯视图：Z=1.50 m':'(a) Plan view: Z = 1.50 m','（b）场地纵剖面：X=1.60 m':'(b) Hall section: X = 1.60 m','（c）源装置纵剖面：X=160 cm':'(c) Source section: X = 160 cm','（d）六片光阑及铅连接体放大':'(d) Diaphragms and lead connection','水平':'Horizontal','竖直':'Vertical','水平离轴距离 x / cm':'x (cm)','竖直离轴距离 z / cm':'z (cm)','离轴距离 / cm':'Offset (cm)','距源 1 m':'1 m','距源 2 m':'2 m','距源 3 m':'3 m','1 L等效空气球':'1 L sphere','10 cm立方体':'10 cm cube','20×5×10 cm长方体':'Cuboid','中心位置偏移 / cm':'Displacement (cm)','相对标称位置的响应变化 / %':'Relative change (%)','空心方块：原网格可计算端点':'Open squares: mesh limits'}
for i,f in enumerate(files,1):
 root=E.parse(str(f)).getroot()
 for t in list(root.iter('{http://www.w3.org/2000/svg}text')):
  old=''.join(t.itertext());value=mapping.get(old)
  if old in ('圆柱形场地布局与源装置纵剖面示意图','相对束轴中心±5%的均匀野：深蓝通过，浅色不通过'):
   t.getparent().remove(t);continue
  if '归' in old and '释' in old:value='K/K₀'
  if re.match(r'[123] m：',old):value=old.replace('：水平x',', horizontal x').replace('：竖直z',', vertical z')
  if old in ('X（m）','Y（m）','Z（m）','Y（cm）','Z（cm）'):value=old.replace('（',' (').replace('）',')')
  if value is not None:
   for c in list(t):t.remove(c)
   t.text=value
   if '归' in old:t.set('x','0');t.set('y','0');t.set('text-anchor','middle')
  style=t.get('style','')
  style=re.sub(r"font-family:[^;]+",'font-family: Arial',style)
  if i>1:style=re.sub(r'font-size: ([0-9.]+)px',lambda m:f'font-size: {max(15.4,float(m[1]))}px',style)
  t.set('style',style)
 if i in (2,3):
  svg='{http://www.w3.org/2000/svg}'
  labels=[t for t in root.iter(svg+'text') if ''.join(t.itertext()) in ('K/K₀','Relative change (%)','z (cm)')]
  counts={}
  for t in labels:
   value=''.join(t.itertext());counts[value]=counts.get(value,0)+1
   if counts[value]>1:
    t.getparent().remove(t);continue
   if value=='K/K₀':
    t.getparent().set('transform','translate(-3 410) rotate(-90)');t.set('style','font-size: 15.4px; font-family: Arial; text-anchor: middle')
   if value=='Relative change (%)':
    t.set('x','-6');t.set('y','120');t.set('transform','rotate(-90 -6 120)')
  # A shared response label covers both rows of the positioning plot.
  for g in list(root.iter(svg+'g')):
   if not g.get('id','').startswith('legend_'):continue
   for c in list(g):g.remove(c)
   if i==2:
    n=int(g.get('id').split('_')[-1])-1;x=243+288*n;y=480;names=['H','V'];colors=['#0072b2','#d55e00'];width=42;step=17
   else:x=180;y=164;names=['Sphere','Cube','Cuboid'];colors=['#0072b2','#d55e00','#009e73'];width=99;step=18
   bg=E.SubElement(g,svg+'rect',x=str(x),y=str(y),width=str(width),height=str(step*len(names)+4),fill='white',stroke='#cccccc',opacity='0.9')
   for j,(name,color) in enumerate(zip(names,colors)):
    yy=y+15+j*step
    E.SubElement(g,svg+'line',x1=str(x+4),x2=str(x+19),y1=str(yy-5),y2=str(yy-5),stroke=color,**{'stroke-width':'1.3'})
    tt=E.SubElement(g,svg+'text',x=str(x+23),y=str(yy),style='font-size: 15.4px; font-family: Arial');tt.text=name
  vb=[float(v) for v in root.get('viewBox').split()];root.set('viewBox',f'-20 0 {vb[2]+20} {vb[3]}')
 out=W/f'figure_{i}_english.svg';E.ElementTree(root).write(str(out),encoding='utf-8',xml_declaration=True)
 print(out)
