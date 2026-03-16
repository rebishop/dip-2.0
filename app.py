import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import time

st.set_page_config(page_title="Discount Stock Scanner", layout="wide")
st.title("Discount Stock Scanner")

tickers = st.text_input("Enter tickers separated by commas",
                        "AAPL,MSFT,GOOGL,AMZN,META,NVDA,AMD,TSLA").split(",")
tickers=[t.strip().upper() for t in tickers if t.strip()]

run=st.button("Run Scanner")

def rsi(series,period=14):
    delta=series.diff()
    gain=delta.clip(lower=0)
    loss=-delta.clip(upper=0)
    avg_gain=gain.rolling(period).mean()
    avg_loss=loss.rolling(period).mean()
    rs=avg_gain/avg_loss
    return 100-(100/(1+rs))

if run:
    data=yf.download(tickers,period="1y",group_by="ticker",auto_adjust=True)
    rows=[]
    for t in tickers:
        try:
            close=data[t]["Close"]
            price=close.iloc[-1]
            high=close.max()
            drawdown=(high-price)/high
            r=rsi(close).iloc[-1]

            fast=yf.Tickers(t).tickers[t].fast_info
            mcap=fast.get("market_cap")

            rows.append({
                "Ticker":t,
                "Price":price,
                "% Off High":drawdown,
                "RSI":r,
                "Market Cap":mcap
            })
            time.sleep(0.15)
        except:
            pass

    df=pd.DataFrame(rows)
    df["Score"]=(df["% Off High"].rank(pct=True)*0.6+(1-df["RSI"].rank(pct=True))*0.4)*100
    df=df.sort_values("Score",ascending=False)

    st.subheader("Top Discounts")
    st.dataframe(df)
