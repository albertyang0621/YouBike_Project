async ({presentation}) => {

const D={"top5":[{"station_key":"捷運公館站(2號出口)","rent_count":39298},{"station_key":"捷運中山國中站","rent_count":25569},{"station_key":"捷運科技大樓站","rent_count":25564},{"station_key":"捷運圓山站(1號出口)","rent_count":23027},{"station_key":"捷運東門站(5號出口)","rent_count":22621}],"daily":[{"date":"2026-06-01","rent_count":302016},{"date":"2026-06-02","rent_count":300992},{"date":"2026-06-03","rent_count":293230},{"date":"2026-06-04","rent_count":192710},{"date":"2026-06-05","rent_count":78462},{"date":"2026-06-06","rent_count":246620},{"date":"2026-06-07","rent_count":186101},{"date":"2026-06-08","rent_count":159582},{"date":"2026-06-09","rent_count":93533},{"date":"2026-06-10","rent_count":158106},{"date":"2026-06-11","rent_count":173428},{"date":"2026-06-12","rent_count":151776},{"date":"2026-06-13","rent_count":255095},{"date":"2026-06-14","rent_count":116328},{"date":"2026-06-15","rent_count":265238},{"date":"2026-06-16","rent_count":253570},{"date":"2026-06-17","rent_count":247314},{"date":"2026-06-18","rent_count":233562},{"date":"2026-06-19","rent_count":208792},{"date":"2026-06-20","rent_count":218789},{"date":"2026-06-21","rent_count":204744},{"date":"2026-06-22","rent_count":276128},{"date":"2026-06-23","rent_count":288271},{"date":"2026-06-24","rent_count":288271},{"date":"2026-06-25","rent_count":139187},{"date":"2026-06-26","rent_count":115623},{"date":"2026-06-27","rent_count":137094},{"date":"2026-06-28","rent_count":163682},{"date":"2026-06-29","rent_count":280079},{"date":"2026-06-30","rent_count":281078}],"office":[2027.4285714285716,881.8095238095239,553.2380952380952,470.7619047619048,639.4285714285714,2132.2380952380954,6520.619047619048,15523.57142857143,18002.47619047619,11930.285714285714,9122.761904761905,10717.190476190475,12716.857142857143,10664.952380952382,8531.619047619048,9226.238095238095,14022,20098.285714285717,20148.666666666668,13668.190476190475,10968.380952380952,9683.380952380952,6076.523809523809,3394.809523809524],"holiday":[2428.4444444444443,1219.6666666666667,863.1111111111111,702.3333333333334,788.1111111111111,2107.222222222222,4201.444444444444,6347.555555555556,8408.888888888889,10475,10248.111111111111,11202.777777777776,11932.666666666666,12705.444444444443,11880.111111111111,11107.111111111111,12511.555555555557,14006.222222222224,13642.333333333334,12418.111111111111,11624.666666666666,10524.333333333334,7457,4225],"volume10":["捷運公館站(2號出口)","捷運中山國中站","捷運科技大樓站","捷運圓山站(1號出口)","捷運東門站(5號出口)","捷運信義安和站(4號出口)","捷運芝山站(2號出口)_1","捷運永春站(2號出口)","捷運六張犁站","捷運南京三民站(1號出口)"],"intensity10":["捷運大安站(4號出口)","捷運科技大樓站","捷運大安森林公園站(5號出口)","捷運東門站(5號出口)","捷運南京復興站(7號出口)","捷運永春站(2號出口)","羅斯福路三段311號前","捷運公館站(1號出口)","捷運古亭站(3號出口)","和平復興路口西北側"]};
const ink="#142B3A", teal="#087F83", gold="#CA8A27", muted="#61717B", font="Noto Sans CJK TC";
const tx=(s,name,text,x,y,w,h,size=23,bold=false,color=ink)=>{
 const q=s.shapes.add({name,geometry:"textbox",position:{left:x,top:y,width:w,height:h},fill:"none",line:{style:"solid",fill:"none",width:0}});
 q.text=text;q.text.style={fontSize:size+"pt",bold,color,typeface:font};return q;
};
const notes=(cue,source)=>[{runs:[{run:"Notes",textStyle:{bold:true}}]},{bulletCharacter:"•",marginLeft:228600,indent:-114300,spaceAfter:0,runs:[cue]},{runs:[]},{runs:[]},{runs:[{run:"Sources",textStyle:{bold:true}}]},{bulletCharacter:"•",marginLeft:228600,indent:-114300,spaceAfter:0,runs:[source]}];
let idx=0;
const slide=(title,sub,source,cue)=>{
 const s=idx===0?presentation.slides.items[0]:presentation.slides.add({width:1280,height:720});s.size={width:1280,height:720};s.background.fill="#FFFFFF";
 if(idx>0){tx(s,"Title",title,64,40,1150,65,32,true);if(sub)tx(s,"Subtitle",sub,67,115,1138,60,18,false,muted);tx(s,"Source",source,67,666,1090,38,10,false,muted);tx(s,"Page number",String(idx+1),1188,666,45,30,10,false,muted);}
 s.speakerNotes.text=notes(cue,source);idx++;return s;
};
const chart=(s,type,categories,series,position,extra={})=>s.charts.add(type,{
 position,categories,series,lineOptions:{smooth:false},hasLegend:series.length>1,
 legend:{position:"bottom",textStyle:{typeface:font,fontSize:"16pt"}},
 xAxis:{textStyle:{typeface:font,fontSize:"14pt"},majorGridlines:null},
 yAxis:{textStyle:{typeface:font,fontSize:"14pt"},min:0,majorGridlines:{style:"solid",fill:"#E7EEEE",width:1}},
 chartFill:"#FFFFFF",plotAreaFill:"#FFFFFF",...extra});
let s=slide("","","課程研究草稿，數據來源見後續頁","介紹本研究要回答的是：哪些站點使用頻繁，以及歷史上可借車的狀況是否不同。");
s.background.fill=ink;tx(s,"Cover label","程式設計與統計軟體期末專題",70,85,1100,50,20,false,"#9BD5CE");
tx(s,"Title","YouBike 使用熱度\n與歷史供需分析",68,200,1136,190,42,true,"#FFFFFF");
tx(s,"Subtitle","臺北市公開資料統計分析",70,425,1100,60,25,false,"#D7E5E8");
tx(s,"Period","2026 年 6 月完整月份資料",70,510,1100,50,20,false,"#D7E5E8");
tx(s,"Draft note","研究草稿 v0.1　組別、署名與實際分工待學生確認",70,642,1130,42,13,false,"#B5CDD3");

s=slide("熱門站點也容易沒車嗎？","把成功租借的使用量，和歷史可借車等級分開觀察","來源：交通局租借紀錄、資訊局見車率統計","先讓觀眾理解成功交易不能代表所有借車需求，並說明本版控制在歷史分析。");
tx(s,"Panel heading","使用熱度",70,210,500,50,25,true,teal);
tx(s,"Body left","每站每月借車次數\n每車柱每天的借車強度\n同時比較兩種排名",70,285,510,235,25);
tx(s,"Panel heading","歷史供需",690,210,500,50,25,true,teal);
tx(s,"Body right","官方見車與見位等級\n以同月站點做分組比較\n研究觀察到的關聯",690,285,515,235,25);
tx(s,"Scope","範圍：歷史分析與可重現儀表板。短期庫存預測留待取得歷史快照後再研究。",70,565,1135,70,20,false,muted);

s=slide("五份官方資料，兩個獨立來源","同月份的租借與供需資料，接上官方日曆與區界","來源：臺北市交通局、資訊局、民政局及行政院人事行政總處","同一地方政府各局處保守視為一個來源，人事行政總處是第二個獨立來源。說明每份資料實際改變了什麼分析。");
const rows=[["租借紀錄","6,309,401 筆，計算時段與站點熱度"],["見車等級","1,752 站，分析借車供應狀況"],["見位等級","1,752 站，展示還車空位狀況"],["官方辦公日曆","2026 年版，按日期整合日別"],["行政區界","官方 TWD97 圖層，轉成 WGS84"]];
rows.forEach((r,i)=>{tx(s,"Dataset label "+i,r[0],75,208+i*78,250,48,23,true,teal);tx(s,"Dataset detail "+i,r[1],350,208+i*78,850,55,23)});

s=slide("租借筆數配對率為 99.77%","1,762 個租借站名中，1,747 個可配對供需表","來源：本案 quality_report.json、unmatched_stations.csv","原始時間全是整點，不可把同站同時多列直接去重。未配對站名保留於全市總量，供需比較排除。");
tx(s,"Coverage","99.77%",70,220,650,120,64,true,teal);
tx(s,"Coverage explanation","按成功租借筆數計算的配對率",76,360,650,65,23);
tx(s,"Audit explanation","未配對 14,775 筆\n來源站名含問號或特殊站點\n保留原始值並揭露",760,238,450,210,25);
tx(s,"Quality rules","唯一鍵合併檢查　　保留站名 _1／_2　　不猜測修補站名",75,520,1125,65,22,false,muted);

s=slide("公館二號出口站月租借量最高","前五名依完整月份成功借車次數排序，單位：次／月","來源：臺北市政府交通局，2026 年 6 月租借紀錄","排行榜顯示服務量，不能直接把第一名稱為最容易缺車。");
chart(s,"bar",[...D.top5].reverse().map(x=>x.station_key),[{name:"月租借量",values:[...D.top5].reverse().map(x=>x.rent_count),fill:teal}],{left:65,top:200,width:1145,height:405},{
 barOptions:{direction:"bar",grouping:"clustered",gapWidth:60},dataLabels:{showValue:true,position:"outEnd",numberFormatCode:"#,##0",textStyle:{typeface:font,fontSize:"16pt",color:ink}},
 xAxis:{textStyle:{typeface:font,fontSize:"17pt"}},yAxis:{textStyle:{typeface:font,fontSize:"16pt"},min:0,numberFormatCode:"#,##0"}});

s=slide("辦公日高峰落在早晚時段","各小時總量除以該日別天數：辦公日 21 天，放假日 9 天","來源：交通局租借紀錄與人事行政總處辦公日曆，2026 年 6 月","辦公日18時平均約20149次，8時約18002次。說明這是時段型態，不等同已確認每位使用者的通勤目的。");
chart(s,"line",Array.from({length:24},(_,i)=>String(i)),[{name:"辦公日",values:D.office,line:{style:"solid",fill:teal,width:3}},{name:"放假日",values:D.holiday,line:{style:"solid",fill:gold,width:3}}],{left:65,top:205,width:1145,height:410},{
 yAxis:{textStyle:{typeface:font,fontSize:"16pt"},min:0,title:"次／小時／日",majorGridlines:{style:"solid",fill:"#E7EEEE",width:1}}});

s=slide("每日租借量有明顯波動","日期是日別推論的分析單位，樣本數為 30 天","來源：交通局 2026 年 6 月租借紀錄，本案 daily_city.csv","6月5日的量很低，但本版沒有同期間天氣等資料，不能直接解釋原因。");
chart(s,"line",D.daily.map(x=>x.date.slice(8)),[{name:"每日借車量",values:D.daily.map(x=>x.rent_count),line:{style:"solid",fill:teal,width:3}}],{left:65,top:205,width:1145,height:405},{
 yAxis:{textStyle:{typeface:font,fontSize:"16pt"},min:0,title:"次／日",majorGridlines:{style:"solid",fill:"#E7EEEE",width:1}}});

s=slide("日別平均差的區間包含零","放假日減辦公日：平均約少 24,694 次／日","來源：R 實際輸出 welch_test.csv、block_bootstrap.csv","不要把p=0.285說成兩組相同，應同時解釋效果大小、區間與時間相依。");
chart(s,"bar",["辦公日（21 天）","放假日（9 天）"],[{name:"平均每日借車",values:[217721.714285714,193027.222222222],fill:teal,points:[{idx:1,fill:gold}]}],{left:65,top:210,width:680,height:380},{barOptions:{direction:"column",gapWidth:150},dataLabels:{showValue:true,position:"outEnd",numberFormatCode:"#,##0",textStyle:{typeface:font,fontSize:"18pt"}}});
tx(s,"p value","Welch p = 0.285",795,245,410,65,26,true,teal);
tx(s,"Confidence interval","95% 區間\n−71,348 至 21,959 次／日",795,335,410,115,22);
tx(s,"Sensitivity","7 天區塊重抽樣的區間也含零\n單月結果屬探索分析",795,485,415,95,20,false,muted);

s=slide("中見車組的租借強度中位數較高","成功配對站點：高見車 1,705 站，中見車 42 站","來源：資訊局見車率統計、交通局租借紀錄與 R station_test.csv","中位數用作描述。Mann–Whitney比較分布，不能在任意分布下都說是直接檢驗中位數。相關不代表因果。");
chart(s,"bar",["高見車等級","中見車等級"],[{name:"每車柱日均租借量中位數",values:[3.478205128205128,6.429444444444444],fill:teal,points:[{idx:1,fill:gold}]}],{left:65,top:215,width:680,height:375},{
 barOptions:{direction:"column",gapWidth:150},dataLabels:{showValue:true,position:"outEnd",numberFormatCode:"0.00",textStyle:{typeface:font,fontSize:"19pt"}},
 yAxis:{textStyle:{typeface:font,fontSize:"17pt"},min:0,title:"次／車柱／日"}});
tx(s,"Station inference","分組差異屬探索關聯",795,240,410,70,25,true,teal);
tx(s,"Station caveats","Mann–Whitney p 約 0.000004\n群組大小不平衡\n站點可能存在地理相依\n未證明高強度造成缺車",795,340,420,220,21);

s=slide("兩種排名前十名只有三站重疊","總量反映服務量，容量標準化反映每車柱使用強度","來源：R baseline_comparison.csv，同月配對站點 n=1,747","兩種排行都保留，避免把規模大的站點與容量小但使用密集的站點混為同一種問題。");
tx(s,"Panel heading","月租借量前十名",70,190,550,45,23,true,teal);
tx(s,"Panel heading","每車柱租借強度前十名",695,190,530,45,23,true,teal);
const common=D.volume10.filter(x=>D.intensity10.includes(x));
D.volume10.forEach((name,i)=>tx(s,"Volume rank "+i,(i+1)+". "+name,70,248+i*34,550,34,16,false,common.includes(name)?gold:ink));
D.intensity10.forEach((name,i)=>tx(s,"Intensity rank "+i,(i+1)+". "+name,695,248+i*34,540,34,16,false,common.includes(name)?gold:ink));
tx(s,"Rank comparison note","金色文字為共同站點。Spearman 相關約 0.809；前十名 Jaccard 約 0.176",70,610,1140,40,16,false,muted);

s=slide("用跨語言驗算與異常輸入檢查結果","AI 產生的程式須有可重現計算與失敗案例","來源：tests/test_core.py、docs/test_results.txt、docs/skill_runs/","說明11項核心測試與兩次技能執行是本次實際程式結果，學生人工審查和另一位同學驗收仍待進行。");
tx(s,"Panel heading","計算驗證",70,215,500,50,25,true,teal);
tx(s,"Core tests","11 項核心測試通過\nR 的主要檢定由 Python 獨立核對\n正常、空表、非法容量與重複鍵",70,295,550,200,23);
tx(s,"Panel heading","同一技能的兩次執行",695,215,510,50,25,true,teal);
tx(s,"Skill runs","官方正常檔：通過 1,752 站\n重複 ID 檔：拒絕進入合併\n輸出 JSON 與 exit code 皆保留",695,295,530,200,23);
tx(s,"Actual bug","真實修正：明確解析 Python 的 True／False 字串，修正 R 邏輯篩選錯誤後重跑",70,555,1130,65,20,false,muted);

s=slide("結論與交件前的確認","作品已有實際分析與操作入口，學生理解和貢獻需留下真實證據","來源：本案結果、課程指引 v1.1 第 9–16、20 頁","用自己的話總結限制，請每位成員負責一項實作與一項審查。不要把未發生的會議、試用或反思填成完成。");
tx(s,"Panel heading","本研究可以支持",70,205,520,50,25,true,teal);
tx(s,"Conclusions","使用熱度有不同定義\n日別平均差仍有不確定性\n供需等級與強度存在探索關聯",70,285,550,220,24);
tx(s,"Panel heading","交件前實際完成",695,205,510,50,25,true,teal);
tx(s,"Handoff","組員修改、審查與獨立重跑\nGitHub 固定版本及教師首頁套版\n本人影片講解與私密反思\n核對公開確認及引用授權",695,285,530,250,22);
tx(s,"Limitations","限制：單月、成功交易、整點時間、供需只有等級，無法直接估計未滿足需求",70,585,1140,55,19,false,muted);
return {slide_count:presentation.slides.items.length,chart_count:presentation.slides.items.reduce((n,s)=>n+s.charts.items.length,0)};

}
