# 计量边界对北京住宅光伏配储的影响

论文计算附件 | 2026-12-15

## 使用范围

海淀区18栋、2800余户社区为主样本。公区分项由已发表图表读取，住户日总量依据同一研究按2800户计算。逐时数据均由模型分配，无现场逐时总表、原始账单、施工图或设备运行记录。北京另一区域两段周负荷线用于替代检验。屋顶轮廓来自北京另一个项目，轮廓面积按假设缩放。20栋1500户只作规模迁移。未经用户号、产权、接线和合同确认，不可将合并抵扣理解为可直接实施的结算方案。

主算例为550 m²、18栋、每栋36块570 W组件，共369.36 kWp。先看 audit.txt、bounds.csv、tech.csv、limit.csv、design.csv、whole.csv、rotation.csv 和 weektest.csv。文中以万元呈现的净现值在CSV内统一用元。功率单位kW，装机单位kWp，电量单位kWh，单价单位元/kWh。百分数在CSV按小数存放。410.40 kWp为对照点，超过基准570 W组件在30°、内缩0.2 m下的3种试排容量。更大装机用于寻找经济边界。

## 复算

在副本上运行，脚本会覆盖目录下同名结果。Python 3.12，Linux，g++，版本见 requirements.txt。绘图需 Noto Serif CJK，其他字体路径可在 figures.py 调整。

```sh
python -m pip install -r requirements.txt
python audit.py
bash reproduce.sh
```

audit.py 直接读取已算出的结果表，独立重算现金流并核对计数、阈值和线性规划误差。reproduce.sh 从气象存档、monthly.csv、周曲线坐标、屋顶坐标及文中假设开始，重新编译调度内核并重算。无需联网下载第三方论文。原图复核入口另见下文。输入和脚本与结果在同一目录。不同平台可能有浮点末位差异或gzip时间戳差异。完整复算生成PNG、PDF及SVG，EMF排版文件未收入本仓库，可用 Inkscape 将SVG另存为EMF。

## 论文与数据的对应关系

1. 图1与表1。monthly.csv 含19个月的图形坐标及分项日均电量。按2021年1至12月建立公区分月约束。图中小色块有像素取整误差，供暖项目仅用于附加情景。loads.py 保存全部24小时权重、分季规则及温度调整。profiles2021.csv 提供8760个小时，inputs25.csv.gz 共219168个北京时间小时中点，含7个闰日，annual_load.csv 为各年合计。f为降额、限幅前每kWp出力。R是住户，A是楼内照明加电梯，B在A上增加二次供水和其他项，C为A加R。D在B上增加R和锅炉房供暖，见whole.py。D未计入972组。计量情景不预设可以跨户抵扣。
2. 图2。polygons.json 为原图像素坐标，原点在左上。cells.json 的键是单栋面积、倾角、内缩距离、竖排标志的组合，值为各组件的投影矩形坐标。layout.csv 共90种，图2采用550_30_0.2_1。排布只检验几何边界和行距，不含结构承载、逐栋阴影、组串、电气、消防和现场复核。
3. 式（2）至式（5）。calibration.py 以PVGIS多年平均年输出除以典型年原模型输出得到固定系数。weather.py 计算逐时出力。weather.csv.gz 含水平辐照、单位出力、气温。annual.csv 与 checkweather.csv 中GHI单位kWh/m²，Y为限幅与逐年降额前单位出力总和。NASA与PVGIS按UTC整年，主序列按北京时间整年。相对偏差取重叠年份GHI/对照−1的平均，PVGIS与主序列同源。
4. 模型与核验。flow.cpp、model.py 计算各年的直供、放电、发电、未修正年末余量、充电和峰值。annual_flow.csv 为369.36 kWp、0至4柜、各寿命与衰减率组合。年末剩余不计收益、不可跨年。若为满足零终值而回减充电，年充电量应扣除 end_SOC/√0.9。verify.py 以零终值全年线性规划核验32组放电量，结果见lpcheck.csv。投运年度从1计数，按服役年限更换，年运维、年收入在年末折现。基准不计期末残值，salvage.csv 另试直线剩余价值。
5. 图3和图4。curve.csv 给出基准首柜曲线。scenarios.csv 以10 kWp搜索变号段并用Brent求根，factor=0.92为限幅前出力下降8%。whole.csv 另列无余电上限、25年余电及附加边界D。share.csv 含6个装机点各101个住户份额，先按1个百分点扫描再求根。mix_sensitivity.csv 为4类公区×3类住户分配的12个经济临界值。weektest.csv 按两周各168种整小时移位，以每24小时内读数为权重再按海淀样本日总量归一，间隔0.1扫描并对变号区间求根。336个结果依赖同两条曲线，不是336个独立样本。经济临界值与无余电临界值的定义不同。
6. 图5、图6、表2至表5。base.csv 为三种边界、121个光伏水平和19个柜数的基准净现值。delta是相对相同光伏装机不装储能时的增量，NPV为相对全部购电时的项目净现值，cmax为给定正柜数下的单位采购价临界值，负值表示免费购入仍不能覆盖运维。grid.csv 含972组，按光伏上限编号20、34、36、37、40、80、120表示每栋块数。delta36为既有369.36 kWp加首柜的净现值增量，k36为最优增配柜数，jointK36与jointGain36为可在该上限内调节光伏规模时的最优柜数和相对最优纯光伏的增值。Pnew等未加后缀的联合决策列对应每栋120块上限。组合计数不代表概率。
7. design.csv 提供试排与迁移、不同小时假设下的选型。A20与C20按1500/2800缩放，光伏步长11.4 kWp。Ccity另取北京市统计用电强度作补充。flat、day、night分别为均匀、日间偏高、夜间偏高。pixlow、pixhigh为合计柱高减、加4像素。Cearly与Clate为住户提前、推迟2小时。step.csv 以连续搜索附近网格点复核0.57 kWp步长。export.csv 允许全部余电恒价出售，临界值在无放电时留空。rotation.csv 整年同步轮换气象和负荷，重置设备年龄，检查起始年影响。F1至F6为论文六幅图的独立文件。

8. bounds.csv 将基准组件的试排值与410.40 kWp扩展情景放在同一表中。econ是首柜盈亏份额，no_surplus为无余电份额。gap是两者之差，乘100后单位为百分点。direct_frac与delivered_frac分别表示直供、直供加放电占25年发电量的比例。前者按未配储计算，后者按固定容量增配最优柜数计算。
9. 第5.4节。limit.py 对7档并网点外送功率上限分别执行25年逐年理想预知调度。limit_annual.csv 共175行。from_curtail 为本会被限发的电量中用于充电的部分，from_sale 为充电挤占的可售电量，gross_yuan 等于放电价值减去被挤占的售电收入。limit.csv 的电量为年均值，gain 为25年折现后扣除储能投资、更换与运维的增量净现值。各档上限仅为情景设定，非北京项目获批参数。
10. 第6节。modules.csv 列出组件参数，tech.py 对550 m²、南向、退距0.2 m的屋顶按10°与30°重新试排并计算倾斜面辐照和温度效应。tech_layout.json 键的尾数0指横排、1指竖排。tech_grid.csv 给出每个光伏容量处的最优柜数与净现值。tech.csv 共4组技术参数×2倾角×3边界。gen、direct和discharge为满装最优增配下年均发电、直供和放电量。kg_per_roof仅含组件，不等同于屋面结构荷载。alpha仅适用边界A。premium_yuan_per_kWp 是保持同倾角和计量边界，以T的最优新建净现值为目标，在所有非零装机容量处求净现值差与容量比值的最大值。负数表示要降价才可达到等值。X只测试功率，质量留空，其余计算与H相同。未给高温、抗遮挡、防眩光、防积灰或双面发电附加一个固定收益率。

## 资料来源与核对办法

1. 李阳等，2022，环境工程技术学报，12(6)，1898–1904。https://doi.org/10.12153/j.issn.1674-991X.20220426
   下载 https://www.hjgcjsxb.org.cn/cn/article/pdf/preview/10.12153/j.issn.1674-991X.20220426.pdf 。取6组户均日电量，6—8月为夏、12—2月为冬，周六日为周末。日期分组为本文假设。图3左上子图为公共设施分项，digitize.py 检查下载文件的SHA256并读取图形。可将原刊 PDF 存为 source/haidian.pdf 后运行 python digitize.py 核对。
2. 北京市规划和自然资源委员会网站，《审图常见问题解析》2025年12月总第29期，纸页20图2，PDF第22页。
   https://ghzrzyw.beijing.gov.cn/zhengwuxinxi/gzdt/sj/202603/P020260303628782793825.pdf
   原图853×334，手工读取轮廓，未随包分发原刊。可在解压目录中执行 python get_figure.py 下载并叠加核对。也可自行将该文件置于 source/roof.pdf 离线核对。文件更新时请先人工检查页码与图像。组件规格参考 https://www.jinkosolar.com/uploads/JKM560-580N-72HL4-BDV-F6-EN.pdf 。

3. 王利利等，CN111292121A，[0103]、[0112]与说明书附图6、7。https://patents.google.com/patent/CN111292121A/zh 。下载 https://patentimages.storage.googleapis.com/01/21/ed/6e041cdba92c4c/CN111292121A.pdf 至 source/pat.pdf，SHA256 为 fac59ad019de1be2b4f3f95a2c30eada9b27880f223840d1f83f8dcba909ebc8 。可运行 python mark.py 获取相同网格复查。图6横轴像素88.5～844.5对应0～170 h，图7为92.5～886.5，按1至168 h读取。图6放大后纵坐标625至−7对应50至85 MW，图7纵坐标665至−6对应50至90 MW。

可运行 python weeks.py 由录入坐标换算，mark.py 仅用于复查原图网格。原图不随包分发。

4. 清华大学建筑节能研究中心，Current Energy Use in Urban Residential Buildings，2026，图3.2、3.3附近正文。https://doi.org/10.1007/978-981-95-8200-6_3 。使用发表的汇总统计。2023年调查覆盖16区1475栋173891户，年均2895.93 kWh/户。仅用于Ccity敏感性。

5. Weather data by Open-Meteo, https://open-meteo.com/en/docs/historical-weather-api ，CC BY 4.0。Contains modified Copernicus Climate Change Service information (ERA5, ECMWF), https://doi.org/10.24381/cds.adbb2d47 。Neither the European Commission nor ECMWF is responsible for the use made of the information.
   https://archive-api.open-meteo.com/v1/archive?latitude=39.9&longitude=116.4&start_date=2000-01-01&end_date=2024-12-31&hourly=temperature_2m,shortwave_radiation,direct_normal_irradiance,diffuse_radiation&models=era5&timezone=Asia%2FShanghai
   wx.json 为25年原始响应。end.json 同参数起止改为2025-01-01，仅用于最后一小时。辐照为前一小时均值，气温取相邻整点均值。按中点算太阳位置，沿用算例海拔55 m。处理结果 weather.csv.gz 共219168行。未使用逐年强制归一的发电量。
6. NASA POWER Project, NASA Langley Research Center, CERES SYN1deg / MERRA-2. https://power.larc.nasa.gov/docs/services/api/temporal/hourly/
   https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=ALLSKY_SFC_SW_DWN,T2M&community=RE&longitude=116.4&latitude=39.9&start=20010101&end=20241231&format=CSV&time-standard=UTC
   nasa25.csv 为2001—2024年24个UTC年。NASA仅用于年辐照量对照。另用原始材料所附的欧盟委员会联合研究中心 PVGIS 5.3 ERA5 水平面序列 era5_series_2005_2023.csv，https://re.jrc.ec.europa.eu/pvg_tools/en/ 。PVGIS与主序列共享再分析来源。

Open-Meteo许可 https://creativecommons.org/licenses/by/4.0/ 。本包对气象数据进行了小时中点对齐、辐照转换和汇总。PVGIS另提供tmy_beijing.json及pvcalc_t30.json，原始请求位置与参数见文件内inputs。

北京电价分类 https://fgw.beijing.gov.cn/bmcx/djcx/jzldj/202110/t20211025_2520169.htm 。电价、成本和余电价值均用于情景测试，未取得某一项目的结算合同与供应商报价。

7. 隆基绿能官方产品规格及技术公告，查阅日期2026-12-15。H为防眩光背接触组件LR7-72HVH-670M，L为轻质背接触组件LR7-60HVHL-560M。X参考公告所述同尺寸最高680 W，仅将H的功率改为680 W，温度系数为假设值。未取得本地供货价、载荷实测或该型号现场数据。
   H https://www.longi.com/cn/products/modules/hi-mo-x10-guardian-anti-glare/
   L https://www.longi.com/cn/products/modules/hi-mo-x10-guardian-light-design/
   X https://www.longi.com/cn/news/hi-mo-x10-full-screen-release/
