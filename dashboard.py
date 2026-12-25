import streamlit as st
import tempfile, pathlib, csv, io
from openquant import *
st.title('AMFX OpenQuant | Research Dashboard')
f=st.file_uploader('ISO timestamp OHLC CSV',type='csv'); cost=st.number_input('Round-trip cost per price unit',min_value=0.0); risk=st.slider('Risk %',0.1,2.0,0.5)/100
cap=st.slider('Daily realized loss entry lock %',0.0,10.0,2.0)/100
extended=st.checkbox('Experimental OB / IDM proxies'); trailing=st.checkbox('Trailing only (no fixed TP)'); higher=st.selectbox('Higher timeframe minutes (0 disables)',[0,15,60,240,1440])
if f:
    try:
        with tempfile.TemporaryDirectory() as tmp:
            p=pathlib.Path(tmp)/'data.csv';p.write_bytes(f.getvalue());b=load_csv(p)
        kw=dict(cost=cost,risk=risk,daily_cap=cap,extended=extended,trailing=trailing,higher_minutes=higher)
        t=backtest(b,**kw);st.json(metrics(t));st.dataframe(t)
        if t:
            st.line_chart([x['equity'] for x in t]);st.dataframe(monte_carlo(t,risk=risk))
            buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=t[0].keys());w.writeheader();w.writerows(t);st.download_button('Export trades',buf.getvalue(),'trades.csv','text/csv')
        if st.button('Train / holdout optimization'):st.json(optimize(b,**kw))
    except (ValueError,KeyError,OSError) as e:st.error(str(e))
