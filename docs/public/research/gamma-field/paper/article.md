---
title: γ辐射场空间均匀性与体积平均效应：论文与复现资料
date: "2026-12-13"
category: MCNP学习
post: true
description: 完整收录研究04稿，提供三个源距的模拟输入、原始输出、后处理数据、五张图的绘图代码及可下载复现包。
---

# γ辐射场空间均匀性与体积平均效应的蒙特卡罗研究

<PostMeta />

这篇文章收录研究04稿的完整正文，并把模型、数据和代码串起来。研究围绕三个问题展开：1、2、3 m处有多大的均匀照射范围；不同敏感区的空间平均值相差多少；仪器水平或竖直偏离参考位置时，平均值如何变化。

论文正文按作者最终稿保留。文后的复现部分补充输入参数来源、程序入口和实际验证范围。全文中的敏感区比较是已有自由空气场的几何空间平均。

## 下载与阅读入口

<a href="/research/gamma-field/downloads/gamma-field-reproduction.zip" download>完整复现包</a> · <a href="/research/gamma-field/paper/manuscript04_public.docx" download>论文04稿Word（去除页脚个人联系方式）</a> · <a href="/research/gamma-field/paper/manuscript04_public.pdf" download>论文04稿PDF</a> · <a href="/research/gamma-field/downloads/simulation-inputs.zip" download>三个距离模拟输入</a> · <a href="/research/gamma-field/downloads/code.zip" download>全部代码</a> · <a href="/research/gamma-field/downloads/data.zip" download>原始输出与数据</a>

图表下载链接就在对应图表旁。原始文献和厂家资料链接列在参考文献与参数来源中；不附第三方全文、MCNP可执行文件或核数据库。

## 论文全文

<p>王振 唐晓川 杜一滨 沈长枫 王宇莹 杨羽超 杨子祥 李晓双 贾美娜</p>

<p>（核工业航测遥感中心　石家庄　050002）</p>

<p>摘要　为明确γ辐射场的可用照射范围及仪器敏感区尺寸对平均照射水平的影响，以核工业航测遥感中心1313计量站γ辐射场为工程背景，采用蒙特卡罗方法研究距源1、2、3 m处的空间均匀性，并比较五种仪器敏感区与1 L等效球的体积平均效应及定位偏差。结果表明，以相对截面中心值的偏差不超过±5%为条件，三个源距下的均匀野总宽度约为19、39和59 cm。1 m处，各敏感区及1 L等效球的比释动能平均值均接近中心值；2、3 m处，各区域平均值均高于中心值，较大敏感区高于中心值的幅度更大。13×13×20 mm长方体虽更接近中心值，其平均值却分别比1 L等效球低0.349%和0.444%，差异大于其余四种敏感区。研究表明，采用1 L电离室定值校准不同敏感体积的仪器时，应同时考虑体积平均差异和定位偏差，并结合均匀野范围确定照射位置。</p>

<p>关键词　γ辐射场；体积平均效应；蒙特卡罗方法</p>

<p>Monte Carlo study of spatial uniformity and volume averaging in a gamma irradiation field</p>

<p>WANG Zhen, TANG Xiaochuan, DU Yibin, SHEN Changfeng, WANG Yuying, YANG Yuchao, YANG Zixiang, LI Xiaoshuang, JIA Meina</p>

<p>(Airborne Survey and Remote Sensing Center of Nuclear Industry, Shijiazhuang 050002, China)</p>

<p>ABSTRACT　To determine the usable irradiation range of a gamma radiation field and assess how instrument sensitive-region dimensions affect mean irradiation levels, Monte Carlo simulations were performed for the gamma radiation field at Station 1313 of the Airborne Survey and Remote Sensing Center of Nuclear Industry. Spatial uniformity was evaluated at source distances of 1, 2, and 3 m, and volume-averaging effects and positioning deviations were compared for five instrument sensitive regions and a 1 L equivalent sphere. Using a criterion that limits deviations from the cross-sectional centre value to ±5%, the uniform-field widths were approximately 19, 39, and 59 cm, respectively. At 1 m, the mean air collision kerma values for all sensitive regions and the equivalent sphere were close to the centre value. At 2 and 3 m, all regional means exceeded the centre value, with larger differences observed for the larger sensitive regions. Although the mean for the 13 × 13 × 20 mm cuboid was closer to the centre value, it was 0.349% and 0.444% lower than the corresponding 1 L sphere mean, respectively, showing greater differences than the other four sensitive regions. These findings indicate that calibration of instruments with different sensitive volumes using field values assigned with a 1 L ionization chamber should account for both volume-averaging differences and positioning deviations, with irradiation positions selected according to the uniform-field extent.</p>

<p>KEYWORDS　Gamma radiation field; Volume-averaging effect; Monte Carlo method</p>

### 引言

<p>γ辐射场用于辐射测量仪器的校准、性能评价和量值传递，在校准时，将仪器示值与参考位置的辐射量值比较，以确定测量偏差。场的定值通常采用具有一定敏感体积的标准电离室，待校仪器的敏感体积可能具有不同的尺寸和形状。当场值随位置变化时，即使两者的参考点重合，敏感体积所覆盖区域的平均场值也可能不同。因此，描述校准照射条件时，需同时明确参考位置、敏感体积及体积平均修正的处理方式。</p>

<p>国内已有研究采用蒙特卡罗方法分析照射室尺寸对γ辐射场检验点剂量和能谱的影响，并考察小尺度参考场中装置结构与待检剂量计引入的散射变化[<a href="#ref-1">1</a>, <a href="#ref-2">2</a>]。Hranitzky和Stadtmann建立了Seibersdorf 60Co校准场的MCNP模型，分析空气比释动能分布及探测体积的影响[<a href="#ref-3">3</a>]。Carlsson Tedgren等将次级标准60Co装置的模拟结果与测量及已有研究比较，讨论其辐射特性[<a href="#ref-4">4</a>]。这些研究为分析源装置、照射室条件及有限计量体积的影响提供了方法依据。校准场的空间分布还受源装置和周围环境散射的影响。Steele等研究影屏蔽法测量散射的适用性，Petrie等进一步通过照射量率能谱分析散射来源[<a href="#ref-5">5</a>, <a href="#ref-6">6</a>]。Kowatari等建立并表征了环境监测仪器用低剂量率137Cs校准场[<a href="#ref-7">7</a>]；Minniti和Seltzer讨论了采用大体积电离室校准137Cs辐照器的方法[<a href="#ref-8">8</a>]。Palmans等在TRS-483期刊综述中、Das等在AAPM TG-155期刊报告中分别讨论了参考点水吸收剂量与敏感体积所占水区域平均剂量之间的关系[<a href="#ref-9">9</a>, <a href="#ref-10">10</a>]。这些工作主要针对放疗中的水吸收剂量测量，本文采用其空间平均方法，比较自由空气场中理想几何区域的平均空气碰撞比释动能与区域中心值。</p>

<p>本文以核工业航测遥感中心1313计量站γ辐射场为工程背景，采用蒙特卡罗方法比较距源1、2、3 m处的均匀野面积和区域内均匀性，以1 L等体积空气球的平均空气比释动能为参考，比较五种仪器敏感区的平均值，并通过水平和竖直移动分析位置变化的影响。</p>

### 1 计算模型与评价方法

#### 1.1 蒙特卡罗模拟

<p>照射厅按内径11 m、高5 m的圆柱空气区建模。以圆厅地面中心为坐标原点，z轴竖直向上，源工作点为S=(160，−250，150) cm，射束沿+y方向。距源1、2、3 m的束轴中心分别为(160，−150，150)、(160，−50，150)、(160，50，150) cm，相应截面均垂直于y轴。图1给出场地布局及源装置的参数化示意。</p>

![论文图1](/research/gamma-field/figures/paper/figure1.png)

**图1配套资料：** <a href="/research/gamma-field/figures/paper/figure1.png" download>稿内原图</a> · <a href="/research/gamma-field/figures/hires/figure1.png" download>高清重绘PNG</a> · <a href="/research/gamma-field/figures/hires/figure1.svg" download>SVG</a> · <a href="/research/gamma-field/figures/hires/figure1.pdf" download>PDF</a> · <a href="/research/gamma-field/scripts/figure1.py" download>绘图入口</a> · <a href="/research/gamma-field/downloads/figure1-sources.zip" download>代码与数据包</a>。解压完整包后运行 `python scripts/figure1.py`；图2、4、5先运行 `python scripts/analyze.py`。

<p>图1　圆柱形场地布局与源装置纵剖面示意图：（a）场地俯视图；（b）场地纵剖面；（c）源装置纵剖面；（d）六片钨合金光阑及铅连接体放大图</p>

<p>Fig. 1  Cylindrical irradiation hall and longitudinal sections of the source assembly: (a) plan view; (b) longitudinal section of the hall; (c) longitudinal section of the source assembly; (d) enlarged view of the six tungsten-alloy diaphragms and lead connection</p>

<p>源容器是一个外径58 cm、轴向长46.4 cm的水平圆柱，采用铅一体铸造成型，外侧使用5 mm钢壳支撑。外部准直结构使用去散射光阑设计，由六片钨合金光阑组成，W、Ni、Cu质量分数分别为89%、7%和4%。选用多板去散射结构，各片沿射线传播方向排列，单片厚1.5 cm，片间净距2 cm，径向环厚1.5 cm。源至第一片光阑近端的距离为22 cm，内孔全开角为7.4°，外侧设置铅连接结构和钢壳。源位置采用点源描述，其周围空气腔按边长5 cm的立方体简化。</p>

<p>采用蒙特卡罗方法模拟光子在源装置、照射厅空气及周围材料中的输运。137Cs光子谱取自LNHB数据表[<a href="#ref-11">11</a>]，包含661.6553 keV主γ线、两条弱γ线及特征X射线组。X射线组以代表能量近似，输入的八个能量及权重见表1。源谱权重按光子概率归一化，每个源历史对应一个抽样光子。</p>

<p>表1　¹³⁷Cs源的离散光子谱与输入权重</p>

<p>Table 1  Discrete photon spectrum and input weights of the ¹³⁷Cs source</p>

<div class="gamma-table"><table>

<tr><th>光子能量 / keVPhoton energy</th><th>每100次衰变的光子数Photons per 100 decays</th></tr>

<tr><td>4.8824</td><td>0.919</td></tr>

<tr><td>31.8174</td><td>1.99</td></tr>

<tr><td>32.1939</td><td>3.66</td></tr>

<tr><td>36.4457</td><td>1.078</td></tr>

<tr><td>37.3317</td><td>0.272</td></tr>

<tr><td>283.46</td><td>0.0006</td></tr>

<tr><td>378.2</td><td>1.06e-05</td></tr>

<tr><td>661.6553</td><td>85.01</td></tr>

</table></div>

**表1配套资料：** <a href="/research/gamma-field/generated/data/table1.csv" download>数值CSV</a> · <a href="/research/gamma-field/data/reference/paper_table1.csv" download>稿内表格CSV</a> · <a href="/research/gamma-field/scripts/analyze.py" download>提取与计算代码</a>。

<p>源距1、2、3 m处分别计算10⁹个粒子。设置尺寸为71 cm×21 cm×71 cm的计算区域，网格单元边长为1 cm。统计光子注量，并结合各能量的转换系数计算空气碰撞比释动能。转换系数采用NIST干空气质量能量吸收系数[<a href="#ref-12">12</a>]：</p>

<div class="gamma-equation"><img src="/research/gamma-field/formulas/equation1.svg" alt="公式1: K_{\mathrm{coll}}=1.602176634\times10^{-10}\int\Phi_E(E)\,E\,\left(\frac{\mu_{\mathrm{en}}}{\rho}\right)_{\mathrm{air}}(E)\,\mathrm{d}E" /></div>

<p>式中，Φ<sub>E</sub>(E)为按源光子归一化的微分光子注量，E为光子能量，单位为MeV；(μ<sub>en</sub>/ρ)<sub>air</sub>为干空气质量能量吸收系数，单位为cm²/g。转换系数将能量吸收结果换算为Gy，所得K<sub>coll</sub>单位为Gy/源光子，以下用K表示。相对分布及各平均比值均采用相同归一化方式。</p>

#### 1.2 空间均匀性与均匀野范围

<p>在距源1、2、3 m的截面上，以截面中心网格单元的空气碰撞比释动能K₀(d)作为比较值，将各单元的计算值除以K₀(d)，得到归一化分布。参照GB/T 12162.2—2025[<a href="#ref-13">13</a>]对辐射场照射条件的要求，本文采用相对截面中心值±5%作为均匀野的评价条件，将相对截面中心值的偏差在±5%以内的网格单元记为合格单元，其集合记为Ω₅(d)。均匀野面积由全部合格单元的截面积相加得到，区域内均匀性采用这些单元相对中心值的最大绝对偏差表示：</p>

<div class="gamma-equation"><img src="/research/gamma-field/formulas/equation2.svg" alt="公式2: U(d)=\max_{i\in\Omega_5(d)}\left|\frac{K_i-K_0(d)}{K_0(d)}\right|\times100\%" /></div>

<p>式中，d为源距，Kᵢ为合格网格单元内的空气碰撞比释动能平均值，K₀(d)为相应截面中心值。U(d)越小，表示该合格区域内各单元的计算值越接近中心值。每个单元截面积为1 cm²；合格区域的水平、竖直总宽度按最外侧合格单元的外边界确定。</p>

#### 1.3 体积平均效应与定位偏差

<p>该γ场使用1 L球形电离室定值，设置体积为1000 cm³、半径为6.2035 cm的等效空气球，以其平均空气比释动能作为本研究的参考值。选取五种测量仪器的敏感体尺寸进行研究。五种仪器型号，厂家和敏感体尺寸见表2。</p>

<p>表2　五种仪器的厂家与敏感体参数</p>

<p>Table 2  Manufacturers and sensitive-region dimensions of the five instruments</p>

<div class="gamma-table"><table>

<tr><th>厂家及型号Manufacturer and model</th><th>敏感体材料Sensitive material</th><th>形状Shape</th><th>敏感体尺寸 / mmDimensions</th><th>体积 / cm³Volume</th></tr>

<tr><td>Kromek（英国） D3S</td><td>CsI(Tl)</td><td>正方体</td><td>25.4×25.4×25.4</td><td>16.387</td></tr>

<tr><td>滨松光子学（日本） C12137</td><td>CsI(Tl)</td><td>长方体</td><td>13×13×20</td><td>3.380</td></tr>

<tr><td>滨松光子学（日本） C12137-01</td><td>CsI(Tl)</td><td>长方体</td><td>38×38×25</td><td>36.100</td></tr>

<tr><td>Ludlum（美国） 44-2</td><td>NaI(Tl)</td><td>圆柱体</td><td>Φ25.4×25.4</td><td>12.870</td></tr>

<tr><td>Automess（德国） 6150AD-b/H</td><td>有机塑料 闪烁体</td><td>圆柱体</td><td>Φ76.2×76.2</td><td>347.500</td></tr>

</table></div>

**表2配套资料：** <a href="/research/gamma-field/generated/data/table2.csv" download>数值CSV</a> · <a href="/research/gamma-field/data/reference/paper_table2.csv" download>稿内表格CSV</a> · <a href="/research/gamma-field/scripts/analyze.py" download>提取与计算代码</a>。

<p>敏感区中心与束轴参考位置重合，探测面朝向源。两种长方体以正方形面朝源，两种圆柱体以前端面朝源。移动时保持各仪器的朝向不变。将敏感区内各网格单元的空气碰撞比释动能，按该单元落在敏感区内的体积加权，得到敏感区平均值：</p>

<div class="gamma-equation"><img src="/research/gamma-field/formulas/equation3.svg" alt="公式3: \overline{K}_V=\frac{\sum_i K_i V_i}{\sum_i V_i}" /></div>

<p>式中，Kᵢ为第i个网格单元内的比释动能平均值，Vᵢ为该单元落在所选区域内的体积。边界单元仅按其位于区域内的实际体积参与计算，球面边界所对应的体积采用数值积分确定。以区域平均值减去相应截面中心值Kc，再除以Kc，得到式（4）所示的体积平均偏差：</p>

<div class="gamma-equation"><img src="/research/gamma-field/formulas/equation4.svg" alt="公式4: b_V=\frac{\overline{K}_V-K_c}{K_c}\times100\%" /></div>

<p>bᵥ&gt;0表示区域内比释动能平均值高于中心值，bᵥ&lt;0表示平均值低于中心值，其绝对值反映二者的相对差异。</p>

<p>分别将各敏感区中心沿水平x和竖直z平移，每次只改变一个方向的中心位置，形状及朝向保持不变。以截面中心为初始位置，按1 cm步长移动。设移动前的中心位置为C，移动后为C+Δr，以移动前后比释动能平均值的相对变化表示定位偏差响应：</p>

<div class="gamma-equation"><img src="/research/gamma-field/formulas/equation5.svg" alt="公式5: b_{\mathrm{pos}}=\frac{\overline{K}_V(C+\Delta r)-\overline{K}_V(C)}{\overline{K}_V(C)}\times100\%" /></div>

<p>式中，K̄ᵥ(C)和K̄ᵥ(C+Δr)分别表示同一区域移动前后的比释动能平均值。bpos&gt;0表示移动后平均值增加，bpos&lt;0表示减小。每次移动后均重新按实际体积加权，因此尺寸和形状对平均值的影响已包含在定位偏差响应中，无须另行叠加体积平均偏差。</p>

### 2 结果与讨论

#### 2.1 均匀野与均匀性

<p>图2给出了距源1、2、3 m处满足±5%偏差条件的区域，以及通过截面中心的水平、竖直比释动能分布。上排填充区域表示比释动能相对截面中心值的偏差不超过±5%的网格单元，未填充区域表示不满足条件，十字标记为截面中心。下排是通过中心的水平和竖直分布图，三个距离中心附近变化较小、接近照射区域边缘时迅速下降，水平与竖直曲线基本重合，说明两个方向的分布较为一致。</p>

![论文图2](/research/gamma-field/figures/paper/figure2.png)

**图2配套资料：** <a href="/research/gamma-field/figures/paper/figure2.png" download>稿内原图</a> · <a href="/research/gamma-field/figures/hires/figure2.png" download>高清重绘PNG</a> · <a href="/research/gamma-field/figures/hires/figure2.svg" download>SVG</a> · <a href="/research/gamma-field/figures/hires/figure2.pdf" download>PDF</a> · <a href="/research/gamma-field/scripts/figure2.py" download>绘图入口</a> · <a href="/research/gamma-field/downloads/figure2-sources.zip" download>代码与数据包</a>。解压完整包后运行 `python scripts/figure2.py`；图2、4、5先运行 `python scripts/analyze.py`。

<p>图2　三种源距下的±5%均匀野及水平、竖直归一化分布（上排为均匀野，下排为通过截面中心的分布）</p>

<p>Fig. 2  Uniform fields satisfying the ±5% criterion (top) and normalized horizontal and vertical profiles through the cross-sectional centres (bottom) at source distances of 1, 2 and 3 m</p>

<p>表3列出了各源距下满足±5%条件的区域总宽度、面积及区域内相对偏差范围。1、2、3 m处合格区域面积分别为293、1225和2800 cm²，区域内最大绝对相对偏差分别为2.101%、3.660%和4.643%。各源距的均匀性分别由其合格区域内的全部网格单元确定。</p>

<p>表3　三种源距下的均匀野范围与区域内均匀性</p>

<p>Table 3  Uniform-field extent and spatial uniformity at three source distances</p>

<div class="gamma-table"><table>

<tr><th>源距 / mSource distance</th><th>合格区域总宽度 / cmTotal width</th><th>合格区域面积 / cm²Qualified area</th><th>区域内相对偏差范围 / %Relative deviation range</th><th>均匀性 U(d) / %Uniformity</th></tr>

<tr><td>1</td><td>19</td><td>293</td><td>-2.101~+0.501</td><td>2.101</td></tr>

<tr><td>2</td><td>39</td><td>1225</td><td>-3.660~+2.508</td><td>3.660</td></tr>

<tr><td>3</td><td>59</td><td>2800</td><td>-3.818~+4.643</td><td>4.643</td></tr>

</table></div>

**表3配套资料：** <a href="/research/gamma-field/generated/data/table3_uniformity.csv" download>数值CSV</a> · <a href="/research/gamma-field/data/reference/paper_table3.csv" download>稿内表格CSV</a> · <a href="/research/gamma-field/scripts/analyze.py" download>提取与计算代码</a>。

<p>源距由1 m增至2、3 m时，合格区域的水平和竖直总宽度分别由约19 cm增至39和59 cm，与射线传播过程中照射范围逐渐展开的几何关系一致。较远位置可以容纳横向尺寸更大的对象；表中的最大偏差对应各自不同大小的合格区域。</p>

#### 2.2 体积平均效应

<p>为比较不同仪器敏感区在同一照射位置的体积平均效应，选取五种测量仪器的敏感体尺寸，用于比较不同的敏感区覆盖范围对比释动能平均值的影响，以1 L等效球代表球形电离室的敏感区。计算时，各敏感区及1 L等效球的几何中心均与相应源距处的截面中心重合，摆放方向如图3所示。正方体的三组边分别平行于水平、竖直和射线传播方向；13×13×20 mm长方体的20 mm边沿射线传播方向，另外两边分别沿水平和竖直方向；38×38×25 mm长方体的25 mm边沿射线传播方向，38 mm边分别沿水平和竖直方向。两个圆柱体的轴线均平行于射线传播方向，其圆形端面垂直于该方向。</p>

![论文图3](/research/gamma-field/figures/paper/figure3.png)

**图3配套资料：** <a href="/research/gamma-field/figures/paper/figure3.png" download>稿内原图</a> · <a href="/research/gamma-field/figures/hires/figure3.png" download>高清重绘PNG</a> · <a href="/research/gamma-field/figures/hires/figure3.svg" download>SVG</a> · <a href="/research/gamma-field/figures/hires/figure3.pdf" download>PDF</a> · <a href="/research/gamma-field/scripts/figure3.py" download>绘图入口</a> · <a href="/research/gamma-field/downloads/figure3-sources.zip" download>代码与数据包</a>。解压完整包后运行 `python scripts/figure3.py`；图2、4、5先运行 `python scripts/analyze.py`。

<p>图3　六种仪器敏感区的形状与摆放方向</p>

<p>Fig. 3  Shapes and orientations of the six instrument sensitive regions</p>

<p>在确定敏感区的形状和朝向后，将覆盖的网格单元按实际体积加权，得到区域内的比释动能平均值。图4以各源距处的截面中心值为零偏差，横坐标为敏感区体积，纵坐标为比释动能平均值相对中心值的偏差。正值表示敏感区平均值高于中心值，负值表示低于中心值。 图中偏差按式（4）计算。</p>

![论文图4](/research/gamma-field/figures/paper/figure4.png)

**图4配套资料：** <a href="/research/gamma-field/figures/paper/figure4.png" download>稿内原图</a> · <a href="/research/gamma-field/figures/hires/figure4.png" download>高清重绘PNG</a> · <a href="/research/gamma-field/figures/hires/figure4.svg" download>SVG</a> · <a href="/research/gamma-field/figures/hires/figure4.pdf" download>PDF</a> · <a href="/research/gamma-field/scripts/figure4.py" download>绘图入口</a> · <a href="/research/gamma-field/downloads/figure4-sources.zip" download>代码与数据包</a>。解压完整包后运行 `python scripts/figure4.py`；图2、4、5先运行 `python scripts/analyze.py`。

<p>图4　五种仪器敏感区及1 L等效球的比释动能平均值相对截面中心值的偏差</p>

<p>Fig. 4  Relative deviations of the mean kerma in five instrument sensitive regions and the 1 L sphere from the cross-sectional centre value</p>

<p>在1 m处，五种敏感区及1 L等效球的平均值均与中心值接近，偏差绝对值不超过0.041%。其中，五种敏感区的平均值略高于中心值，1 L等效球的平均值略低于中心值。此时，不同形状和尺寸对应的平均照射水平基本一致。在2、3 m处，五种敏感区及1 L等效球的平均值均高于中心值，体积最小的13×13×20 mm长方体与中心值较为接近，偏差分别为0.292%和0.516%。其余四种较大敏感区的偏差分别为0.586%～0.647%和0.895%～0.948%，1 L等效球则分别为0.643%和0.964%。与小长方体相比，较大敏感区的平均值高于中心值的幅度更大。</p>

<p>实际校准中，场的定值由1 L标准电离室给出。为比较待校仪器与电离室的平均照射差异，以同一源距处1 L等效球的平均值为参照，计算相对偏差，结果见表4。</p>

<p>表4　五种仪器敏感区的比释动能平均值相对1 L等效球的偏差</p>

<p>Table 4  Relative deviations of the mean kerma in five instrument sensitive regions from the 1 L sphere mean</p>

<div class="gamma-table"><table>

<tr><th>体积 / cm³Volume</th><th>敏感体尺寸 / mmDimensions</th><th>1 m偏差 / %Deviation at 1 m</th><th>2 m偏差 / %Deviation at 2 m</th><th>3 m偏差 / %Deviation at 3 m</th></tr>

<tr><td>16.387</td><td>25.4×25.4×25.4</td><td>+0.061</td><td>+0.003</td><td>−0.045</td></tr>

<tr><td>3.380</td><td>13×13×20</td><td>+0.020</td><td>−0.349</td><td>−0.444</td></tr>

<tr><td>36.100</td><td>38×38×25</td><td>+0.037</td><td>+0.003</td><td>−0.059</td></tr>

<tr><td>12.870</td><td>Φ25.4×25.4</td><td>+0.034</td><td>−0.057</td><td>−0.016</td></tr>

<tr><td>347.500</td><td>Φ76.2×76.2</td><td>+0.058</td><td>−0.054</td><td>−0.068</td></tr>

</table></div>

**表4配套资料：** <a href="/research/gamma-field/generated/data/table4_sphere_comparison.csv" download>数值CSV</a> · <a href="/research/gamma-field/data/reference/paper_table4.csv" download>稿内表格CSV</a> · <a href="/research/gamma-field/scripts/analyze.py" download>提取与计算代码</a>。

<p>正值表示敏感区平均值高于1 L等效球平均值，负值表示低于该值。在1 m处，五种敏感区与1 L等效球的平均值接近，偏差绝对值均不超过0.061%。在2、3 m处，其余四种敏感区与1 L等效球的偏差绝对值均不超过0.068%，而13×13×20 mm长方体的平均值分别比1 L等效球低0.349%和0.444%，差异明显大于其他敏感区。结合图4可知，小长方体虽然更接近中心值，但其与1 L等效球平均值的差异反而更大。这是因为1 L等效球覆盖范围较广，其平均值高于中心值的幅度更大，而小长方体的平均值仍较接近中心附近的照射水平。</p>

<p>上述结果表明，采用1 L球形电离室定值时，电离室与待校仪器即使放置在同一中心位置，也会因敏感区覆盖范围不同而产生平均照射偏差。对于小敏感体积的剂量率仪，偏差更为明显。在本研究中，小长方体在2、3 m处相对1 L等效球的偏差分别达到−0.349%和−0.444%。因此，使用1 L电离室的定值结果校准小敏感体积剂量率仪时，应考虑两者体积平均效应不同所带来的偏差。</p>

#### 2.3 定位偏差

<p>将五种仪器敏感区与1 L等效球按同样朝向，沿水平和竖直方向平移，比较位置变化引起的比释动能平均值变化。各区域均以自身中心位于标称位置时的平均值为参照，按照式（5）计算定位偏差，如图5所示。图中正值表示移动后平均值增加，负值表示减小。</p>

![论文图5](/research/gamma-field/figures/paper/figure5.png)

**图5配套资料：** <a href="/research/gamma-field/figures/paper/figure5.png" download>稿内原图</a> · <a href="/research/gamma-field/figures/hires/figure5.png" download>高清重绘PNG</a> · <a href="/research/gamma-field/figures/hires/figure5.svg" download>SVG</a> · <a href="/research/gamma-field/figures/hires/figure5.pdf" download>PDF</a> · <a href="/research/gamma-field/scripts/figure5.py" download>绘图入口</a> · <a href="/research/gamma-field/downloads/figure5-sources.zip" download>代码与数据包</a>。解压完整包后运行 `python scripts/figure5.py`；图2、4、5先运行 `python scripts/analyze.py`。

<p>图5　五种仪器敏感区与1 L等效球的定位偏差（上排为水平移动，下排为竖直移动，各列依次为1、2、3 m）</p>

<p>Fig. 5  Positioning deviations of five instrument sensitive regions and the 1 L sphere: horizontal translation (top) and vertical translation (bottom), with columns corresponding to 1, 2 and 3 m</p>

<p>三个距离下，各敏感区在中心附近移动时，平均值变化较小。接近照射区域边缘后，平均值迅速下降。正、负方向的曲线基本对称，水平与竖直移动的结果也较为接近。随着源距由1 m增至2、3 m，曲线中部接近零偏差的区间逐渐加宽，说明照射范围扩大后，敏感区能够在更大的移动范围内保持平均照射水平稳定。不同敏感区的差异主要出现在曲线两侧。1 L等效球最早出现明显下降，然后是Φ76.2×76.2 mm圆柱体，较小敏感区在更大的中心位移下仍能保持平均值接近标称位置。13×13×20 mm长方体的横向尺寸最小，曲线保持平坦的范围较宽。正方体与Φ25.4×25.4 mm圆柱体的横向尺寸相同，移动曲线较为接近；38×38×25 mm长方体的横向尺寸较大，平均值会提前下降。图中表现为大区域的下降过程较宽缓，小区域的下降较集中。</p>

<p>因此，采用1 L电离室定值并放置待校仪器时，除了比较标称位置处的平均值，还应根据各自敏感区的横向尺寸确定允许的移动范围，以控制定位偏差引起的平均照射偏差。</p>

### 3 结论

<p>本文采用蒙特卡罗方法，研究了核工业航测遥感中心1313计量站γ辐射场的均匀野、体积平均效应和定位偏差。距源1、2、3 m处满足相对中心值±5%条件的区域面积分别为293、1225和2800 cm²，总宽度约为19、39和59 cm，区域内最大绝对相对偏差分别为2.101%、3.660%和4.643%。</p>

<p>1 m处，五种仪器敏感区及1 L等效球的比释动能平均值均接近中心值；2、3 m处，各区域平均值均高于中心值，较大敏感区高于中心值的幅度更大。13×13×20 mm长方体的平均值虽更接近中心值，却分别比1 L等效球低0.349%和0.444%。因此，采用1 L电离室定值校准小敏感体积剂量率仪时，需考虑两者的体积平均差异。各敏感区在中心附近移动时平均值变化较小，接近照射范围边缘后迅速下降。源距增大后，平均值保持稳定的移动范围扩大；横向尺寸较大的敏感区则更早出现明显偏差。照射位置的选择需同时考虑均匀野范围、敏感区尺寸及定位偏差。</p>

<p>作者贡献声明　王振完成了本工作的蒙特卡罗模拟和论文的撰写；唐晓川指导本研究开展；杜一滨和沈长枫负责论文构思；王宇莹和杨羽超负责辅助数据分析；杨子祥、李晓双和贾美娜负责辅助初稿写作。所有作者均已阅读并认可该论文最终版的所有内容。</p>

### 参考文献

<span id="ref-1"></span>

<p>[1] 黄宇晨, 钱易坤, 冯鹏, 等. 放射性同位素伽玛源准直照射辐射场模拟研究[J]. 强激光与粒子束, 2021, 33(3):036002. <a href="https://doi.org/10.11884/HPLPB202133.200294" target="_blank" rel="noopener">https://doi.org/10.11884/HPLPB202133.200294</a></p>

<p>HUANG Yuchen, QIAN Yikun, FENG Peng, et al. Simulation of radiation field from isotopic gamma source collimation[J]. High Power Laser and Particle Beams, 2021, 33(3): 036002. DOI: 10.11884/HPLPB202133.200294.</p>

<span id="ref-2"></span>

<p>[2] 钱易坤, 冯鹏, 刘易鑫, 等. 面向个人剂量计校准的小尺度伽玛参考辐射模拟研究[J]. 强激光与粒子束, 2021, 33(4):046002. <a href="https://doi.org/10.11884/HPLPB202133.200280" target="_blank" rel="noopener">https://doi.org/10.11884/HPLPB202133.200280</a></p>

<p>QIAN Yikun, FENG Peng, LIU Yixin, et al. Personal dosimeter calibration based on minitype reference radiation[J]. High Power Laser and Particle Beams, 2021, 33(4): 046002. DOI: 10.11884/HPLPB202133.200280.</p>

<span id="ref-3"></span>

<p>[3] HRANITZKY C, STADTMANN H. Monte Carlo study of a 60Co calibration field of the Dosimetry Laboratory Seibersdorf[J]. Radiation Protection Dosimetry, 2007, 125(1–4):153–156. <a href="https://doi.org/10.1093/rpd/ncm183" target="_blank" rel="noopener">https://doi.org/10.1093/rpd/ncm183</a></p>

<span id="ref-4"></span>

<p>[4] CARLSSON TEDGREN Å, DE LUELMO S, GRINDBORG J E. Characterization of a 60Co unit at a secondary standard dosimetry laboratory: Monte Carlo simulations compared to measurements and results from the literature[J]. Medical Physics, 2010, 37(6):2777–2786. <a href="https://doi.org/10.1118/1.3392198" target="_blank" rel="noopener">https://doi.org/10.1118/1.3392198</a></p>

<span id="ref-5"></span>

<p>[5] STEELE D R, PETRIE C M, HERMINGHUYSEN K, et al. Evaluation of the shadow shield technique for the measurement of scattered radiation[J]. Health Physics, 2011, 101(1):59–66. <a href="https://doi.org/10.1097/HP.0b013e31820be840" target="_blank" rel="noopener">https://doi.org/10.1097/HP.0b013e31820be840</a></p>

<span id="ref-6"></span>

<p>[6] PETRIE C M, BLUE T E, HERMINGHUYSEN K. Evaluation of scattered radiation in a calibration range using exposure rate energy spectra[J]. Health Physics, 2012, 102(1):71–80. <a href="https://doi.org/10.1097/HP.0b013e3182259a98" target="_blank" rel="noopener">https://doi.org/10.1097/HP.0b013e3182259a98</a></p>

<span id="ref-7"></span>

<p>[7] KOWATARI M, YOSHITOMI H, NISHINO S, et al. Establishment of a low dose rate gamma ray calibration field for environmental radiation monitoring devices[J]. Radiation Protection Dosimetry, 2019, 187(1):61–68. <a href="https://doi.org/10.1093/rpd/ncz138" target="_blank" rel="noopener">https://doi.org/10.1093/rpd/ncz138</a></p>

<span id="ref-8"></span>

<p>[8] MINNITI R, SELTZER S M. Calibration of a 137Cs gamma-ray beam irradiator using large size chambers[J]. Applied Radiation and Isotopes, 2007, 65(4):401–406. <a href="https://doi.org/10.1016/j.apradiso.2006.10.008" target="_blank" rel="noopener">https://doi.org/10.1016/j.apradiso.2006.10.008</a></p>

<span id="ref-9"></span>

<p>[9] PALMANS H, ANDREO P, HUQ M S, et al. Dosimetry of small static fields used in external photon beam radiotherapy: Summary of TRS-483, the IAEA-AAPM international Code of Practice for reference and relative dose determination[J]. Medical Physics, 2018, 45(11):e1123-e1145. <a href="https://doi.org/10.1002/mp.13208" target="_blank" rel="noopener">https://doi.org/10.1002/mp.13208</a></p>

<span id="ref-10"></span>

<p>[10] DAS I J, FRANCESCON P, MORAN J M, et al. Report of AAPM Task Group 155: Megavoltage photon beam dosimetry in small fields and non-equilibrium conditions[J]. Medical Physics, 2021, 48(10):e886–e921. <a href="https://doi.org/10.1002/mp.15030" target="_blank" rel="noopener">https://doi.org/10.1002/mp.15030</a></p>

<span id="ref-11"></span>

<p>[11] LEBLOND S. Table de Radionucléides: 137Cs[DB/OL]. LNE-LNHB/CEA, 2023-07-18[2026-11-14]. <a href="https://www.lnhb.fr/nuclides/Cs-137_tables.pdf" target="_blank" rel="noopener">https://www.lnhb.fr/nuclides/Cs-137_tables.pdf</a></p>

<span id="ref-12"></span>

<p>[12] NIST. X-Ray Mass Attenuation Coefficients: Air, Dry[DB/OL]. [2026-11-14]. <a href="https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/air.html" target="_blank" rel="noopener">https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/air.html</a></p>

<span id="ref-13"></span>

<p>[13] 国家市场监督管理总局, 国家标准化管理委员会. 用于校准剂量仪和剂量率仪及确定其能量响应的X和γ参考辐射 第2部分：辐射防护用的能量范围为8 keV～1.3 MeV和4 MeV～9 MeV的剂量测定：GB/T 12162.2—2025[S]. 2025. <a href="https://std.samr.gov.cn/gb/search/gbDetailed?id=42BA7D06A353E936E06397BE0A0ACDC9" target="_blank" rel="noopener">https://std.samr.gov.cn/gb/search/gbDetailed?id=42BA7D06A353E936E06397BE0A0ACDC9</a></p>

<p>State Administration for Market Regulation, Standardization Administration of China. X and gamma reference radiation for calibrating dosemeters and doserate meters and for determining their response as a function of photon energy—Part 2: Dosimetry for radiation protection over the energy ranges from 8 keV to 1.3 MeV and 4 MeV to 9 MeV: GB/T 12162.2—2025[S]. 2025.</p>


## 从输入到图表

```text
inputs/1m、2m、3m/input.i
  → MCNP5 光子输运（重跑时才需要）
  → raw/1m、2m、3m/mesh.txt 与 out.o
  → scripts/analyze.py
  → generated/data：中心层、体积平均、定位扫描、表1—4
  → scripts/figure1.py — figure5.py
  → generated/figures：PNG、PDF、SVG
```

图1从输入文件中的曲面与空间组合画出模型剖面，图3从敏感体尺寸画出摆放方式，两者是几何示意。图2、4、5使用正式输运输出计算；没有用示意图反推剂量分布。

### 参数从哪里来

|参数|采用值与依据|来源类别|
|---|---|---|
|照射厅|净内径11 m、净高5 m；源点(160,−250,150) cm，沿+y出束|用户提供场地图及布置说明；未将内部说明书收入公开包|
|源容器|外径58 cm、轴向46.4 cm；其中长度为历史图上的粗测值|工程资料与参数化建模|
|源腔和外壳|5 cm立方空气腔、5 mm钢壳|建模假设；不宣称是标准规定尺寸|
|六片光阑|厚1.5 cm、净距2 cm、环厚1.5 cm；孔壁全开角7.4°，首片距源22 cm|最终确认的模型图及输入卡|
|连接部位|铅连接体，外包钢壳|用户纠正后采用的模型结构|
|材料组成与密度|以输入文件m卡和栅元卡为准；钨合金W/Ni/Cu=89/7/4，密度17 g/cm³|参数化材料；输入值可逐项查看|
|¹³⁷Cs离散光子谱|八个输入能量及权重见表1；X射线组用代表能量|[LNHB原始数据表](https://www.lnhb.fr/nuclides/Cs-137_tables.pdf)及本研究分组近似|
|注量到空气碰撞比释动能|DE114/DF114；能量×干空气质量能量吸收系数×单位转换|[NIST干空气数据表](https://physics.nist.gov/PhysRefData/XrayMassCoef/ComTab/air.html)|
|25.4 mm正方体|Kromek D3S的γ敏感晶体尺寸|[Kromek产品资料](https://info.kromek.com/hubfs/Brochures/AARM%20A4%20Brochure%20Rev4%20240828.pdf?hsLang=en)|
|两种长方体|C12137：13×13×20 mm；C12137-01：38×38×25 mm|[滨松数据手册](https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/c12137_series_kacc1196e.pdf)|
|小圆柱|Ludlum 44-2：直径25.4 mm、长25.4 mm|[厂家说明书](https://ludlums.com/images/product_manuals/M44-2.pdf)|
|大圆柱|Automess 6150AD-b/H：3 inch×3 inch，即直径76.2 mm、长76.2 mm|[厂家产品手册](https://www.automess.de/assets/documents/en/Prospekt_ADb_E.pdf)|
|参考球|1 L=1000 cm³；r=(3V/4π)^(1/3)=6.2035 cm|用户说明采用1 L球形电离室，本文作等体积空气球近似|

各敏感体的计算朝向以论文图3为准。两款滨松模块在计算中采用正方形面朝源；现有尺寸资料不能单独证明这一朝向是某项统一检定规程规定的方向。Automess资料给出了垂直圆形前端面的0°方向。几何平均没有加入晶体、探头外壳或电离室壁对响应的影响。

### 怎样利用已有结果重现

下载完整包，解压后在包的根目录打开终端。建议使用Python 3.11或更新版本：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe reproduce.py
```

Linux/macOS可使用`.venv/bin/python`运行相同脚本。若系统没有Arial，图形可能采用替代字体；数值计算不受字体替代影响。完整验证所用Python、NumPy与Matplotlib版本见环境记录。

`reproduce.py`只读包内已有输出，不调用MCNP。它先重新计算数据，再顺序生成五张图。部分边界按覆盖体积加权；球的积分阶数沿用原分析的n=20，圆柱采用64点积分。

|单独操作|命令|输出|
|---|---|---|
|后处理与表格|`python scripts/analyze.py`|`generated/data/`、数值一致性报告|
|场地与源装置|`python scripts/figure1.py`|`generated/figures/figure1.*`|
|均匀野与剖面|`python scripts/figure2.py`|`generated/figures/figure2.*`|
|敏感体摆放|`python scripts/figure3.py`|`generated/figures/figure3.*`|
|中心为参考的体积平均偏差|`python scripts/figure4.py`|`generated/figures/figure4.*`|
|水平、竖直定位偏差|`python scripts/figure5.py`|`generated/figures/figure5.*`|

图2、4、5需要先生成数据。每张图的小资料包包含代码及其实际依赖；如果只下载一个`.py`，应保持相同的包目录。`scripts/legacy/`保存历史作者代码供追溯；其中的本机路径没有伪装成可移植入口，请运行上表的新入口。

### 怎样重新运行粒子输运

本次没有重新运行模拟。原输出显示MCNP5_RSICC 1.14，MCNP version 5，ld=05052003；使用mcplib04中的ENDF/B-VI Release 8光子原子数据。每份输入保留原随机数GEN2种子、stride、10⁹个历史以及角度偏倚设置。详见运行记录和原始out.o的print table 100。

需要自己准备有权使用的MCNP程序和相应核数据库，将每份输入放进新的运行目录。以下命令以程序已在PATH中、当前目录含有`input.i`为前提：

```powershell
mcnp5 i=input.i o=out.o r=run.r meshtal=mesh.txt
```

三个距离应分别在各自的新目录运行，避免覆盖已存档输出。按本机安装设置DATAPATH和xsdir；原始xsdir的哈希与所用库标识已记录，核数据库文件不随资料包分发。重新模拟耗时取决于本机配置，统计结果也可能随程序、库、并行设置和浮点运算变化。

### 结果与图表应如何对应

- `FMESH104:P`给出按源光子归一化的光子注量；`FMESH114:P`几何相同，增加DE/DF转换为空气碰撞比释动能。
- 中心值取三维网格索引(35,10,35)，对应源距1、2、3 m的实际坐标。它是中心1 cm³网格单元的平均值，没有通过相邻网格插值得到。
- 图2用中心y层，逐单元除以同层中心值。表3统计满足相对中心±5%的单元。
- 图4分母为中心网格值；表4分母为同源距1 L等效球平均值；图5分母为同一种敏感体未平移时的平均值。三者不是同一个偏差定义。
- 网格沿y方向只有21层，本次定位扫描只沿x、z移动。3 m处1 L球的完整覆盖限制为±29 cm，代码不会补造±30 cm的数据。

## 复现核对与资料边界

本次核对的是“已有输运输出→论文数据→图表”的计算链。三个源距的均匀野面积重新得到293、1225、2800 cm²，中心体积平均值与原全精度CSV的最大相对差异为0，定位偏差与原CSV的最大差异为0个百分点。重绘图的内容与数值对应，字体、画布等呈现可能与Word中的压缩原图不同。

没有重新实施输运、误差传播、网格收敛或实测验证。原始R随网格保存，但不同网格得分的协方差没有存档；本次没有把独立单元假设当作最终指标的不确定度。

正文中的“小敏感体积偏差更明显”保留04稿原文。现有比较同时改变了形状和尺寸，中心附近的统计起伏也会影响小区域平均，不能据此直接推出对所有小体积探测器都成立的单调规律。1 L球是几何参考，不能等同于真实电离室的完整示值模型。

来源清单区分实物布置信息、厂家尺寸、核数据、建模假设和代码派生量。共同作者署名、论文网络公开权及单位场地几何信息仍需作者在正式公开前确认。作者个人出生年月和联系方式仅保留在本地私有原稿，未放入网站下载目录。

## 文件与版本清单

<a href="/research/gamma-field/provenance/manifest.json" download>逐文件SHA256清单</a> · <a href="/research/gamma-field/provenance/runs.json" download>模拟版本与随机数记录</a> · <a href="/research/gamma-field/docs/README.txt" download>复现步骤</a> · <a href="/research/gamma-field/docs/sources.json" download>参数及图表来源</a> · <a href="/research/gamma-field/docs/environment.json" download>验证环境</a> · <a href="/research/gamma-field/generated/numerical_verification.json" download>数值核对结果</a> · <a href="/research/gamma-field/formulas/equations.tex" download>五个公式TeX源</a>

### 三个源距的原始文件下载

|源距|MCNP输入|原始网格输出|运行日志|
|---|---|---|---|
|1 m|<a href="/research/gamma-field/inputs/1m/input.i" download>input.i</a>|<a href="/research/gamma-field/raw/1m/mesh.txt" download>mesh.txt</a>|<a href="/research/gamma-field/raw/1m/out.o" download>out.o</a>|
|2 m|<a href="/research/gamma-field/inputs/2m/input.i" download>input.i</a>|<a href="/research/gamma-field/raw/2m/mesh.txt" download>mesh.txt</a>|<a href="/research/gamma-field/raw/2m/out.o" download>out.o</a>|
|3 m|<a href="/research/gamma-field/inputs/3m/input.i" download>input.i</a>|<a href="/research/gamma-field/raw/3m/mesh.txt" download>mesh.txt</a>|<a href="/research/gamma-field/raw/3m/out.o" download>out.o</a>|

原始mesh文件包含104与114两组得分及各单元R；out.o保留源卡、核数据表、历史数和原运行诊断。重新运行时请复制input.i到新的目录。

原稿中的公式已重建为SVG用于网页显示，并提供TeX源。正文的文字、表格、图序和引用号保留，公式说明中的嵌入符号改为网页上可读的下标写法。公开Word仅清理页脚个人信息与文档作者元数据，不改正文。

<style>
.gamma-equation { overflow-x:auto; margin:1.5rem 0; padding:.7rem; background:white; border-radius:6px; }
.gamma-equation img { min-width:480px; width:100%; }
.gamma-table { overflow-x:auto; }
.gamma-table th,.gamma-table td { min-width:90px; }
</style>
