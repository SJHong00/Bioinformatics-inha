import streamlit as st
import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt

# 페이지 설정
st.set_page_config(page_title="주식 포트폴리오 분석기", layout="wide")

st.title("📈 글로벌 주식 포트폴리오 수익률 분석기")
st.markdown("""
학생 여러분, 본인이 관심 있는 **KOSPI, KOSDAQ, NASDAQ** 종목을 입력하고 
투자 시뮬레이션을 진행해 보세요. 모든 결과는 **원화(KRW) 환산 기준**입니다.
""")

# 사이드바 입력창
with st.sidebar:
    st.header("🔍 투자 설정")
    tickers_input = st.text_input("종목 티커 (쉼표 구분)", "005930.KS, AAPL, TSLA, 068270.KS")
    shares_input = st.text_input("보유 주식 수 (순서대로)", "10, 5, 3, 2")
    
    start_date = st.date_input("투자 시작일", pd.to_datetime("2023-01-01"))
    end_date = st.date_input("투자 종료일", pd.to_datetime("today"))
    
    analyze_btn = st.button("🚀 분석 실행")

if analyze_btn:
    try:
        tickers = [t.strip() for t in tickers_input.split(',')]
        shares = [float(s.strip()) for s in shares_input.split(',')]
        
        if len(tickers) != len(shares):
            st.error("종목 개수와 주식 수의 개수가 일치하지 않습니다!")
        else:
            with st.spinner('데이터를 불러오는 중입니다...'):
                # 데이터 다운로드 (환율 포함)
                all_tickers = tickers + ['KRW=X']
                raw_data = yf.download(all_tickers, start=start_date, end=end_date, auto_adjust=True)['Close']
                
                fx_rates = raw_data['KRW=X']
                stock_data = raw_data.drop(columns=['KRW=X'])
                
                # 자산 가치 계산 (원화 환산)
                portfolio_val_df = pd.DataFrame(index=stock_data.index)
                for i, ticker in enumerate(tickers):
                    if '.KS' in ticker or '.KQ' in ticker:
                        portfolio_val_df[ticker] = stock_data[ticker] * shares[i]
                    else:
                        portfolio_val_df[ticker] = stock_data[ticker] * fx_rates * shares[i]
                
                portfolio_val_df = portfolio_val_df.ffill().dropna()
                total_portfolio_krw = portfolio_val_df.sum(axis=1)
                
                # 지표 계산
                initial_val = total_portfolio_krw.iloc[0]
                final_val = total_portfolio_krw.iloc[-1]
                total_return = (final_val / initial_val - 1) * 100
                
                # 결과 요약 레이아웃
                col1, col2, col3 = st.columns(3)
                col1.metric("시작 자산", f"₩{initial_val:,.0f}")
                col2.metric("최종 자산", f"₩{final_val:,.0f}")
                col3.metric("총 수익률", f"{total_return:.2f}%", delta=f"{total_return:.2f}%")
                
                # 그래프 섹션
                st.subheader("📊 수익률 변동 추이 (원화 환산)")
                
                # 누적 수익률 계산
                indiv_returns_pct = (portfolio_val_df / portfolio_val_df.iloc[0] - 1) * 100
                portfolio_pct = (total_portfolio_krw / initial_val - 1) * 100
                
                fig, ax = plt.subplots(figsize=(10, 5))
                for ticker in tickers:
                    ax.plot(indiv_returns_pct.index, indiv_returns_pct[ticker], label=ticker, alpha=0.5)
                ax.plot(portfolio_pct.index, portfolio_pct, label='PORTFOLIO', color='red', linewidth=3)
                ax.set_ylabel("Return (%)")
                ax.legend()
                ax.grid(True, alpha=0.3)
                st.pyplot(fig)
                
                # 데이터 표 확인
                with st.expander("상세 데이터 보기"):
                    st.write(portfolio_val_df.tail())

    except Exception as e:
        st.error(f"오류 발생: {e}\n종목 티커가 정확한지 확인해 주세요.")
