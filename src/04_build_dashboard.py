"""Create a completely offline interactive dashboard and report figures."""
from pathlib import Path
import json, shutil
import pandas as pd
import numpy as np
from plotly.offline import get_plotlyjs
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"G36"; ASSETS=OUT/"assets"
TEAL="#087F83"; NAVY="#142B3A"; GOLD="#CA8A27"

def main():
    ASSETS.mkdir(parents=True,exist_ok=True)
    p=ROOT/"data/processed"
    s=pd.read_csv(p/"station_summary.csv").fillna({"stop_name":"","district":"未配對行政區","bike_category":"未配對","dock_category":"未配對"})
    s["matched_supply"]=s.matched_supply.eq(True)
    d=pd.read_csv(p/"daily_city.csv");h=pd.read_csv(p/"hourly_city.csv")
    qa=json.loads((p/"quality_report.json").read_text())
    def first(name): return pd.read_csv(ROOT/"results"/name).iloc[0].to_dict()
    payload=dict(stations=json.loads(s.to_json(orient="records",force_ascii=False)),
       daily=json.loads(d.to_json(orient="records",force_ascii=False)),
       hourly=json.loads(h.to_json(orient="records",force_ascii=False)),
       geography=json.loads((p/"district_boundaries.json").read_text()), quality=qa,
       welch=first("welch_test.csv"),bootstrap=first("block_bootstrap.csv"),
       station_test=first("station_test.csv"),baseline=first("baseline_comparison.csv"))
    (ASSETS/"plotly.min.js").write_text(get_plotlyjs(),encoding="utf-8")
    template=(ROOT/"src/dashboard_template.html").read_text(encoding="utf-8")
    html=template.replace("__PAYLOAD__",json.dumps(payload,ensure_ascii=False,allow_nan=False).replace("</","<\\/"))
    (OUT/"index.htm").write_text(html,encoding="utf-8")
    font=Path('/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
    if font.exists():
        font_manager.fontManager.addfont(str(font));plt.rcParams['font.family']=font_manager.FontProperties(fname=str(font)).get_name()
    else:
        available={f.name for f in font_manager.fontManager.ttflist}
        candidates=['Noto Sans CJK TC','Noto Sans CJK JP','Microsoft JhengHei','PingFang TC','Heiti TC','SimHei']
        selected=next((name for name in candidates if name in available),None)
        if selected is None:
            raise RuntimeError('Please install a Chinese font such as Noto Sans CJK TC before rebuilding report figures.')
        plt.rcParams['font.family']=selected
    plt.rcParams.update({'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,
        'font.size':11,'axes.titlesize':15,'axes.titleweight':'bold','axes.labelcolor':NAVY,
        'text.color':NAVY,'axes.edgecolor':'#C3CDD0','figure.facecolor':'white'})
    def save(fig,name,caption):
        fig.text(.04,.015,caption,fontsize=8,color='#65737B')
        fig.tight_layout(rect=[0,.06,1,1]);fig.savefig(ASSETS/name,dpi=165,bbox_inches='tight');plt.close(fig)
    top=s.head(10).iloc[::-1]
    f,a=plt.subplots(figsize=(10,5));a.barh(top.station_key,top.rent_count,color=TEAL);a.set_title('2026 年 6 月租借量前十名');a.set_xlabel('借車次數（次／月）')
    save(f,'top_stations.png','圖 1　全月 6,309,401 筆公開租借紀錄；來源：臺北市政府交通局。')
    f,a=plt.subplots(figsize=(10,4.6))
    a.plot(pd.to_datetime(d.date),d.rent_count/1000,color=TEAL,marker='o',lw=2)
    hol=d[d.is_holiday.eq(1)];a.scatter(pd.to_datetime(hol.date),hol.rent_count/1000,color=GOLD,s=55,zorder=3,label='官方放假日')
    a.set_title('每日租借量變化');a.set_ylabel('借車次數（千次／日）');a.tick_params(axis='x',rotation=25);a.legend(frameon=False)
    save(f,'daily_trend.png','圖 4　2026/06/01–06/30，n=30 天；日曆來源：行政院人事行政總處。')
    f,a=plt.subplots(figsize=(10,4.5))
    for kind,col in [('辦公日',TEAL),('放假日',GOLD)]:
        g=h[h.day_type.eq(kind)].sort_values('hour');a.plot(g.hour,g.mean_rentals_per_day,color=col,marker='o',label=f'{kind}（{int(g.n_days.iloc[0])} 天）')
    a.set_title('不同日別的每小時平均租借量');a.set_xlabel('借車時間（小時）');a.set_ylabel('次／小時／日');a.set_xticks(range(0,24,2));a.legend(frameon=False)
    save(f,'hourly_pattern.png','圖 5　時間為來源公開的整點時段，不能據此估計逐分鐘行為。')
    matched=s[s.matched_supply]
    f,a=plt.subplots(figsize=(9,4.5))
    groups=[matched[matched.bike_category.eq(k)].rentals_per_capacity_day for k in ['高','中']]
    a.boxplot(groups,tick_labels=[f'高見車（n={len(groups[0])}）',f'中見車（n={len(groups[1])}）'],showfliers=False,
        patch_artist=True,boxprops={'facecolor':'#B7DDDC'},medianprops={'color':TEAL,'linewidth':2})
    a.set_title('見車等級與每車柱租借強度');a.set_ylabel('借車次數／車柱／日')
    save(f,'supply_comparison.png','圖 3　僅納入 1,747 個配對站點；圖中隱藏離群點，檢定保留全部資料。')
    f,a=plt.subplots(figsize=(8,7))
    for feat in payload['geography']['features']:
        for poly in feat['geometry']['coordinates']:
            xy=np.asarray(poly[0]);a.fill(xy[:,0],xy[:,1],color='#F1F5F5',edgecolor='#B9C6CA',linewidth=.5)
    a.scatter(matched.longitude,matched.latitude,s=5,c='#4D9FA1',alpha=.35)
    med=matched[matched.bike_category.eq('中')];a.scatter(med.longitude,med.latitude,s=22,c=GOLD,label='中見車等級')
    a.set_aspect(1/np.cos(np.deg2rad(25)));a.set_title('站點分布與歷史見車等級');a.set_xlabel('經度（WGS84）');a.set_ylabel('緯度（WGS84）');a.legend(frameon=False)
    save(f,'station_map.png','圖 6　2026 年 6 月供需等級；區界：民政局 20220915 圖層，TWD97 轉 WGS84。')
    w=payload['welch'];b=payload['bootstrap'];f,a=plt.subplots(figsize=(9,3.5))
    for i,(name,lo,hi) in enumerate([('Welch t 區間',w['confidence_low'],w['confidence_high']),('7 天區塊重抽樣',b['confidence_low'],b['confidence_high'])]):
        a.errorbar(w['difference']/1000,i,xerr=[[(w['difference']-lo)/1000],[(hi-w['difference'])/1000]],fmt='o',color=[TEAL,GOLD][i],capsize=6)
    a.axvline(0,color='#B3BDC2',ls='--');a.set_yticks([0,1],['Welch t 區間','7 天區塊重抽樣']);a.set_xlabel('放假日減辦公日的平均差（千次／日）');a.set_title('平均差的 95% 區間都包含零')
    save(f,'uncertainty.png','圖 2　n=30 天，重抽樣 5,000 次；單月結果屬探索分析，不能解釋為因果。')
    (ROOT/"results/dashboard_payload.json").write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False),encoding="utf-8")
    print('Built offline G36/index.htm, local Plotly library, and six figures.')

if __name__=='__main__': main()
