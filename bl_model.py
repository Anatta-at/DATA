import pandas as pd
from fetch_data import get_set50_data # <-- (1. Import ฟังก์ชันจากไฟล์เดิม)
import numpy as np # (เราจะใช้ numpy ในขั้นตอนถัดไป)

def calculate_inputs(daily_returns):
    """
    คำนวณ Inputs 2 อย่างที่จำเป็นสำหรับ Black-Litterman:
    1. Covariance Matrix (S)
    2. Annualized Returns (ใช้สำหรับคำนวณ Pi)
    """
    
    # 1. คำนวณ Covariance Matrix (S)
    #    เราใช้ .cov() และคูณ 252 (จำนวนวันเทรดใน 1 ปี)
    S = daily_returns.cov() * 252
    
    print("\n--- (ผลลัพธ์) Covariance Matrix (S) ---")
    print(S)
    
    # 2. คำนวณ Annualized Returns (ผลตอบแทนเฉลี่ยต่อปี)
    #    เราใช้ .mean() และคูณ 252
    mu = daily_returns.mean() * 252
    
    print("\n--- (ผลลัพธ์) Annualized Returns (mu) ---")
    print(mu)
    
    return S, mu

# --- (ส่วนหลัก) ---
if __name__ == "__main__":
    
    print("📈 เริ่มต้นการวิเคราะห์ สถานการณ์ A: พอร์ตเก๋า (5 ปี)")

    # --- (2. กำหนดสถานการณ์ A) ---
    # เราเลือกหุ้นที่มั่นใจว่ามีข้อมูลครบ 5 ปี
    # (ตัด TLI, OR, SCGP ฯลฯ ออกไป)
    scenario_A_stocks = [
        "AOT.BK", 
        "DELTA.BK", 
        "SCB.BK", 
        "PTT.BK", 
        "BDMS.BK",
        "CPALL.BK"
    ]
    
    START_DATE = "2020-01-01" # <-- (3. กำหนด START_DATE แบบตายตัว)
    END_DATE = "2024-12-31"   
    
    # --- (4. ดึงข้อมูล) ---
    print(f"กำลังดึงข้อมูล {len(scenario_A_stocks)} หุ้น...")
    price_data = get_set50_data(scenario_A_stocks, START_DATE, END_DATE)
    
    if price_data is not None and not price_data.empty:

        # --- (5. คำนวณผลตอบแทน) ---
        daily_returns = price_data.pct_change()
        daily_returns = daily_returns.dropna(axis=0, how='any') 
        
        print("\n--- ข้อมูลผลตอบแทนรายวัน (5 วันแรก) ---")
        print(daily_returns.head())
        print(f"\nขนาดของข้อมูลผลตอบแทน: {daily_returns.shape}")

        # --- (6. คำนวณ Inputs สำหรับ Black-Litterman) ---
        S, mu = calculate_inputs(daily_returns)
        
        # (ขั้นตอนต่อไป คือการคำนวณ Pi (Implied Returns) 
        #  และการสร้าง Views (Q, P) ... )

    else:
        print("ไม่สามารถดึงข้อมูลราคาได้")