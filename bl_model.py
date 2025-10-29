import pandas as pd
# ให้ pandas คำนวณความกว้างตัวอักษรแบบ East-Asian/ไทย เพื่อให้การพิมพ์ตารางในคอนโซล
# จัดระเบียบคอลัมน์ได้ถูกต้อง (ป้องกัน header/ตัวเลขเลื่อนตำแหน่งเมื่อมีอักษรไทย)
pd.set_option('display.unicode.east_asian_width', True)
from fetch_data import get_set50_data # (1. Import ฟังก์ชันเดิม)
import numpy as np
import datetime 

def calculate_inputs(daily_returns):
    """
    คำนวณ Inputs 2 อย่างที่จำเป็นสำหรับ Black-Litterman:
    1. Covariance Matrix (S)
    2. Annualized Returns (ใช้สำหรับคำนวณ Pi)
    """
    
    # 1. คำนวณ Covariance Matrix (S)
    S = daily_returns.cov() * 252
    
    print("\n--- (ผลลัพธ์) Covariance Matrix (S) ---")
    print(S.head()) 
    
    # 2. คำนวณ Annualized Returns (ผลตอบแทนเฉลี่ยต่อปี)
    mu = daily_returns.mean() * 252
    
    print("\n--- (ผลลัพธ์) Annualized Returns (mu) ---")
    print(mu)
    
    return S, mu

# --- (ฟังก์ชันใหม่ที่เพิ่มเข้ามา) ---
def calculate_betas(daily_returns, market_returns):
    """
    คำนวณค่า Beta ของหุ้นแต่ละตัวเทียบกับตลาด (Benchmark)
    สูตร: Beta = Cov(Ri, Rm) / Var(Rm)
    
    Args:
        daily_returns (pd.DataFrame): DataFrame ผลตอบแทนรายวันของหุ้น
        market_returns (pd.Series): Series ผลตอบแทนรายวันของตลาด
    """
    print("\n--- (ผลลัพธ์) Beta (เทียบกับ Benchmark) ---")
    
    # 1. คำนวณ Variance ของตลาด (Var(Rm))
    # .var() คือความแปรปรวน "รายวัน"
    market_var = market_returns.var()
    
    if market_var == 0:
        print("ไม่สามารถคำนวณ Beta ได้: Variance ของตลาดเป็น 0")
        return None
        
    # 2. รวมผลตอบแทนหุ้นและตลาดเข้าด้วยกัน
    combined_returns = daily_returns.join(market_returns.rename('Market'))
    
    # 3. คำนวณ Covariance Matrix ทั้งหมด
    combined_cov = combined_returns.cov()
    
    # 4. ดึงเฉพาะ Covariance ของหุ้นเทียบกับตลาด (Cov(Ri, Rm))
    # เราดึงคอลัมน์ (หรือแถว) 'Market' ออกมา
    cov_with_market = combined_cov.loc['Market']
    
    # 5. คำนวณ Beta = Cov(Ri, Rm) / Var(Rm)
    betas = cov_with_market / market_var
    
    # 6. ตัด Beta ของตลาดเทียบกับตัวเอง (ซึ่ง = 1) ทิ้งไป
    betas = betas.drop('Market')
    
    print(betas)
    return betas
# --- (สิ้นสุดฟังก์ชันใหม่) ---


# --- (ส่วนหลัก) ---
if __name__ == "__main__":
    
    print("📊 เริ่มต้นการวิเคราะห์ สถานการณ์ B: SET50 (2 ปีล่าสุด)")

    # --- (2. กำหนดสถานการณ์ B: หุ้น SET50 ทั้งหมด) ---
    set50_stocks = [
        "ADVANC.BK", "AOT.BK", "AWC.BK", "BANPU.BK", "BBL.BK", 
        "BCP.BK", "BDMS.BK", "BEM.BK", "BH.BK", "BJC.BK", 
        "BTS.BK", "CBG.BK", "CCET.BK", "COM7.BK", "CPALL.BK", 
        "CPF.BK", "CPN.BK", "CRC.BK", "DELTA.BK", "EGCO.BK", 
        "GPSC.BK", "GULF.BK", "HMPRO.BK", "IVL.BK", "KBANK.BK", 
        "KKP.BK", "KTB.BK", "KTC.BK", "LH.BK", "MINT.BK", 
        "MTC.BK", "OR.BK", "OSP.BK", "PTT.BK", "PTTEP.BK", 
        "PTTGC.BK", "RATCH.BK", "SCB.BK", "SCC.BK", "SCGP.BK", 
        "TCAP.BK", "TIDLOR.BK", "TISCO.BK", "TLI.BK", "TOP.BK", 
        "TRUE.BK", "TTB.BK", "TU.BK", "VGI.BK", "WHA.BK"
    ]
    
    # --- (จุดแก้ไข A: เพิ่ม Benchmark Ticker) ---
    BENCHMARK_TICKER = "^SET.BK" # Ticker สำหรับ SET Index
    # สร้าง List ใหม่ที่รวม Benchmark เข้าไปด้วย
    analysis_tickers = [BENCHMARK_TICKER] + set50_stocks
    
    # --- (3. กำหนด START_DATE และ END_DATE แบบไดนามิก 2 ปี) ---
    END_DATE_DT = datetime.date.today()
    START_DATE_DT = END_DATE_DT - datetime.timedelta(days=365 * 2)
    
    END_DATE = END_DATE_DT.strftime('%Y-%m-%d')
    START_DATE = START_DATE_DT.strftime('%Y-%m-%d')
    
    print(f"\nกำหนดช่วงเวลา 2 ปี: {START_DATE} ถึง {END_DATE}")
    
    # --- (4. ดึงข้อมูล) ---
    print(f"กำลังดึงข้อมูล {len(analysis_tickers)} tickers (รวม Benchmark)...")
    # ใช้ list ใหม่ (analysis_tickers) ในการดึงข้อมูล
    price_data = get_set50_data(analysis_tickers, START_DATE, END_DATE)
    
    if price_data is not None and not price_data.empty:

        # --- (จุดแก้ไข B: ตรวจสอบและแยก Benchmark) ---
        if BENCHMARK_TICKER not in price_data.columns:
            print(f"!!! ไม่พบข้อมูล Benchmark ({BENCHMARK_TICKER}), จะข้ามการคำนวณ Beta")
            stock_prices = price_data
            market_prices = None
        else:
            print("แยกข้อมูล Benchmark และ หุ้น")
            market_prices = price_data[BENCHMARK_TICKER] # ดึงคอลัมน์ SET Index
            stock_prices = price_data.drop(columns=[BENCHMARK_TICKER]) # เอาคอลัมน์ SET ออก

        # --- (5. คำนวณผลตอบแทน) ---
        
        # 5.1 ผลตอบแทนหุ้น (สำหรับ Black-Litterman และ Beta)
        daily_returns = stock_prices.pct_change().dropna(axis=0, how='any') 
        
        # ไม่แสดงตัวอย่าง 5 วันแรกตามคำขอ
        print(f"\nขนาดของข้อมูลผลตอบแทน: {daily_returns.shape}")

        # 5.2 ผลตอบแทนตลาด (สำหรับ Beta)
        if market_prices is not None:
            market_returns = market_prices.pct_change().dropna(axis=0, how='any')
            
            # --- (จุดแก้ไข C: เรียกใช้ฟังก์ชันคำนวณ Beta) ---
            
            # จัดการให้แน่ใจว่าวันท
            # ี่ของข้อมูลหุ้นและตลาดตรงกัน (join='inner')
            # Align on the index (rows / dates) so stock and market returns share the same dates
            aligned_stock_returns, aligned_market_returns = daily_returns.align(
                market_returns, join='inner', axis=0
            )
            
            print(f"กำลังคำนวณ Beta (เทียบกับ {BENCHMARK_TICKER})...")
            betas = calculate_betas(aligned_stock_returns, aligned_market_returns)

            # บันทึกผล Beta ลงไฟล์ CSV เพื่อใช้งานต่อ
            if betas is not None:
                try:
                    out_path = 'betas.csv'
                    # Save betas as a proper DataFrame with an index label to avoid
                    # an extra empty column when opened in Excel/Sheets.
                    betas.to_frame(name='Beta').to_csv(out_path, index_label='Ticker')
                    print(f"บันทึกค่า Beta ไปที่: {out_path}")

                    # ไม่พิมพ์ Top/Bottom lists ตามคำขอ (เก็บไฟล์ไว้แต่ไม่แสดงรายการ)
                except Exception as e:
                    print(f"ไม่สามารถบันทึกค่า Beta ลงไฟล์ได้: {e}")
        
        # --- (6. คำนวณ Inputs สำหรับ Black-Litterman) ---
        # ส่วนนี้ไม่เปลี่ยนแปลง ใช้ daily_returns ของ "หุ้น" เท่านั้น
        S, mu = calculate_inputs(daily_returns)

        # --- (7. สร้างสรุป Top 10 ตาม Beta พร้อม S, mu) ---
        # ตรวจสอบว่ามีตัวแปร betas (ถูกคำนวณเมื่อมี market data)
        if 'betas' in locals() and betas is not None:
            try:
                top10 = betas.sort_values(ascending=False).head(10)

                rows = []
                for ticker in top10.index:
                    beta_val = float(top10.loc[ticker])
                    mu_val = float(mu[ticker]) if ticker in mu.index else float('nan')
                    var_val = float(S.loc[ticker, ticker]) if (ticker in S.index and ticker in S.columns) else float('nan')
                    sigma = float(np.sqrt(var_val)) if pd.notna(var_val) else float('nan')
                    rows.append({
                        'Ticker': ticker,
                        'Beta': beta_val,
                        'Mu': mu_val,
                        'Variance': var_val,
                        'Sigma': sigma
                    })

                summary_df = pd.DataFrame(rows).set_index('Ticker')

                out_summary = 'summary_top10.csv'
                summary_df.to_csv(out_summary, index_label='Ticker')
                print(f"\nบันทึกสรุป Top 10 (Beta) ไปที่: {out_summary}")
                # พิมพ์แบบ fixed-width เพื่อไม่ให้คอลัมน์เลื่อนเมื่อมีอักษรไทย
                print(summary_df.to_string())

                # --- สร้าง Top 10 สำหรับ Mu, Variance, Sigma ในรูปแบบเดียวกัน ---
                try:
                    # 1) Top 10 by Mu (annualized returns)
                    mu_series = mu.dropna()
                    top10_mu = mu_series.sort_values(ascending=False).head(10)
                    rows_mu = []
                    for ticker in top10_mu.index:
                        mu_val = float(top10_mu.loc[ticker])
                        var_val = float(S.loc[ticker, ticker]) if (ticker in S.index and ticker in S.columns) else float('nan')
                        sigma_val = float(np.sqrt(var_val)) if pd.notna(var_val) else float('nan')
                        rows_mu.append({'Ticker': ticker, 'Mu': mu_val, 'Variance': var_val, 'Sigma': sigma_val})
                    df_mu = pd.DataFrame(rows_mu).set_index('Ticker')
                    out_mu = 'summary_top10_mu.csv'
                    df_mu.to_csv(out_mu, index_label='Ticker')
                    print(f"บันทึกสรุป Top 10 (Mu) ไปที่: {out_mu}")

                    # 2) Top 10 by Variance (S diagonal)
                    # Extract diagonal safely
                    diag = pd.Series({t: S.loc[t, t] for t in S.index if t in S.columns})
                    diag = diag.dropna()
                    top10_var = diag.sort_values(ascending=False).head(10)
                    rows_var = []
                    for ticker in top10_var.index:
                        var_val = float(top10_var.loc[ticker])
                        mu_val = float(mu[ticker]) if ticker in mu.index else float('nan')
                        sigma_val = float(np.sqrt(var_val)) if pd.notna(var_val) else float('nan')
                        rows_var.append({'Ticker': ticker, 'Variance': var_val, 'Mu': mu_val, 'Sigma': sigma_val})
                    df_var = pd.DataFrame(rows_var).set_index('Ticker')
                    out_var = 'summary_top10_variance.csv'
                    df_var.to_csv(out_var, index_label='Ticker')
                    print(f"บันทึกสรุป Top 10 (Variance) ไปที่: {out_var}")

                    # 3) Top 10 by Sigma (std)
                    sigma_series = diag.apply(lambda x: np.sqrt(x) if pd.notna(x) and x >= 0 else np.nan)
                    sigma_series = sigma_series.dropna()
                    top10_sigma = sigma_series.sort_values(ascending=False).head(10)
                    rows_sigma = []
                    for ticker in top10_sigma.index:
                        sigma_val = float(top10_sigma.loc[ticker])
                        var_val = float(diag.loc[ticker]) if ticker in diag.index else float('nan')
                        mu_val = float(mu[ticker]) if ticker in mu.index else float('nan')
                        rows_sigma.append({'Ticker': ticker, 'Sigma': sigma_val, 'Variance': var_val, 'Mu': mu_val})
                    df_sigma = pd.DataFrame(rows_sigma).set_index('Ticker')
                    out_sigma = 'summary_top10_sigma.csv'
                    df_sigma.to_csv(out_sigma, index_label='Ticker')
                    print(f"บันทึกสรุป Top 10 (Sigma) ไปที่: {out_sigma}")

                except Exception as e:
                    print(f"ไม่สามารถสร้าง Top10 สำหรับ Mu/Variance/Sigma ได้: {e}")
            except Exception as e:
                print(f"ไม่สามารถสร้างสรุป Top10 ได้: {e}")
        else:
            print("ไม่มีค่า Beta ให้สรุป (market data อาจหายไป)")

    else:
        print("ไม่สามารถดึงข้อมูลราคาได้")