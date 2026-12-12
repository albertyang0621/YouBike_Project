"""Optional server dashboard: streamlit run app.py. Offline HTML is GXX/index.htm."""
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title="YouBike 熱度與供需",page_icon="🚲",layout="wide")

@st.cache_data
def load():
    p=ROOT/"data/processed"
    return (pd.read_csv(p/"station_summary.csv"),pd.read_csv(p/"daily_city.csv"),
            pd.read_csv(p/"hourly_city.csv"),json.loads((ROOT/"results/dashboard_payload.json").read_text()))

s,d,h,payload=load()
s=s[s.matched_supply.eq(True)].copy()
st.title("YouBike 使用熱度與供需分析")
st.caption("2026 年 6 月固定歷史資料。Python 整理資料，R 進行統計分析。")
metrics=st.columns(3)
metrics[0].metric("整月借車紀錄",f"{payload['quality']['valid_rental_rows']:,}")
metrics[1].metric("配對供需站點",f"{len(s):,}")
metrics[2].metric("租借筆數配對率",f"{payload['quality']['matched_rental_share']:.2%}")
district=st.sidebar.selectbox("行政區",["全部"]+sorted(s.district.dropna().unique()))
category=st.sidebar.selectbox("見車等級",["全部","高","中","低"])
query=st.sidebar.text_input("搜尋站名")
metric=st.sidebar.selectbox("排名指標",["月租借量","每車柱租借強度"])
selected=s.copy()
if district!="全部": selected=selected[selected.district.eq(district)]
if category!="全部": selected=selected[selected.bike_category.eq(category)]
if query: selected=selected[selected.station_key.str.contains(query,regex=False,na=False)]
col="rent_count" if metric=="月租借量" else "rentals_per_capacity_day"
selected=selected.sort_values(col,ascending=False)
st.sidebar.caption("站點篩選影響站點頁。全市時段與統計結果使用完整資料。")
overview,explore,evidence=st.tabs(["城市概況","站點探索","統計證據"])
with overview:
    fig=go.Figure(go.Scatter(x=d.date,y=d.rent_count,mode="lines+markers",name="每日借車",line_color="#087f83"))
    holiday=d[d.is_holiday.eq(1)]
    fig.add_trace(go.Scatter(x=holiday.date,y=holiday.rent_count,mode="markers",name="官方放假日",marker_color="#ca8a27",marker_size=9))
    fig.update_layout(title="每日租借量",yaxis_title="次／日",template="plotly_white")
    st.plotly_chart(fig,width="stretch")
    fig=go.Figure()
    for kind,color in [("辦公日","#087f83"),("放假日","#ca8a27")]:
        a=h[h.day_type.eq(kind)].sort_values("hour")
        fig.add_trace(go.Scatter(x=a.hour,y=a.mean_rentals_per_day,name=kind,line_color=color))
    fig.update_layout(title="各時段日平均租借量",xaxis_title="整點時段",yaxis_title="次／小時／日",template="plotly_white")
    st.plotly_chart(fig,width="stretch")
with explore:
    st.write(f"目前符合條件：{len(selected):,} 站")
    if selected.empty:
        st.warning("目前沒有符合條件的站點，請調整篩選。")
    else:
        fig=go.Figure()
        for f in payload["geography"]["features"]:
            for poly in f["geometry"]["coordinates"]:
                ring=poly[0]
                fig.add_trace(go.Scatter(x=[p[0] for p in ring],y=[p[1] for p in ring],mode="lines",fill="toself",fillcolor="#f1f5f4",line={"color":"#b9cbcf","width":.7},showlegend=False,hoverinfo="skip"))
        for cat,color in [("高","#087f83"),("中","#ca8a27"),("低","#b14646")]:
            a=selected[selected.bike_category.eq(cat)]
            if a.empty: continue
            fig.add_trace(go.Scatter(x=a.longitude,y=a.latitude,mode="markers",name=cat+"見車",text=a.station_key,marker={"color":color,"size":7,"opacity":.7},hovertemplate="%{text}<extra></extra>"))
        fig.update_layout(title="站點與歷史見車等級",template="plotly_white",height=600,xaxis={"visible":False},yaxis={"visible":False,"scaleanchor":"x","scaleratio":1.103})
        st.plotly_chart(fig,width="stretch")
        a=selected.head(10).iloc[::-1]
        fig=go.Figure(go.Bar(x=a[col],y=a.station_key,orientation="h",marker_color="#087f83"))
        fig.update_layout(title=metric+"前十名",xaxis_title="次／月" if col=="rent_count" else "次／車柱／日",template="plotly_white",height=450)
        st.plotly_chart(fig,width="stretch")
        st.dataframe(selected[["station_key","district","rent_count","capacity","rentals_per_capacity_day","bike_category","dock_category"]],hide_index=True,width="stretch")
        st.download_button("下載目前篩選資料",selected.to_csv(index=False).encode("utf-8-sig"),"filtered_stations.csv","text/csv")
with evidence:
    w=payload["welch"];bs=payload["bootstrap"];t=payload["station_test"]
    st.subheader("放假日與辦公日的日平均差")
    st.write(f"放假日減辦公日：{w['difference']:,.0f} 次／日，Welch p={w['p_value']:.3f}。")
    st.write(f"95% 區間：[{w['confidence_low']:,.0f}, {w['confidence_high']:,.0f}] 次／日。")
    st.write(f"7 天區塊重抽樣區間：[{bs['confidence_low']:,.0f}, {bs['confidence_high']:,.0f}] 次／日。")
    st.info("兩個區間均包含零。單月資料不足以支持穩定平均差異，不能把不顯著解釋成兩組完全相同。")
    st.subheader("見車等級與租借強度")
    st.write(f"高見車組 {int(t['n_high'])} 站，中見車組 {int(t['n_medium'])} 站；每車柱日租借量中位數分別為 {t['median_high']:.2f}、{t['median_medium']:.2f} 次。")
    st.write(f"Mann–Whitney p={t['p_value']:.3g}，rank-biserial={t['rank_biserial']:.3f}（高見車減中見車方向）。")
    st.caption("此為站點層級探索性關聯。資料僅含成功借車，無法直接估計未滿足需求或未來缺車機率。")
st.caption("官方資料：臺北市政府交通局、資訊局、民政局與行政院人事行政總處。來源與授權詳見 data/source_manifest.json。")
