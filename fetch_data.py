import yfinance as yf
import pandas as pd

def get_set50_data(tickers_list, start_date, end_date):
    """
    (v8) ดึงข้อมูลราคา (ที่ yfinance ปรับปรุงอัตโนมัติ)
    และกรองข้อมูลโดยใช้ bfill + ffill เพื่อจัดการ NaN วันแรก
    """
    
    print(f"กำลังพยายามดึงข้อมูล {len(tickers_list)} tickers...")
    print(f"จากวันที่: {start_date} ถึง {end_date}")
    print("(yfinance auto_adjust=True - ใช้ 'Close' ที่ปรับปรุงแล้ว)")
    
    try:
        raw_data = yf.download(tickers_list, 
                               start=start_date, 
                               end=end_date)
        
        if raw_data.empty:
            print("yf.download return DataFrame ว่างเปล่า")
            return None

        # 1. แยก 'Close' ออกมา
        data = None
        if len(tickers_list) > 1:
            if 'Close' in raw_data.columns:
                data = raw_data['Close']
            else:
                print("ไม่พบ 'Close' ใน Multi-index DataFrame")
                return None
        else:
            if 'Close' in raw_data.columns:
                data = raw_data[['Close']] 
                data.columns = tickers_list
            else:
                print("ไม่พบ 'Close' ใน Simple DataFrame")
                return None

        # --- (จุดที่ 2: ตรรกะการกรอง v8) ---
        data = data.dropna(axis=0, how='all') # ลบวันหยุด
        data = data.dropna(axis=1, how='all') # ลบหุ้นที่ Timeout
        
        # (จุดแก้ไข) เติมข้อมูลย้อนหลัง (bfill) ก่อน
        # เพื่อจัดการ NaN ของวัน IPO (แถวแรกสุด)
        data = data.bfill() 
        
        # แล้วค่อยเติมข้อมูลไปข้างหน้า (ffill)
        # เพื่อจัดการหุ้นที่ Delisted (ถ้ามี)
        data = data.ffill()                   
        
        # ลบหุ้นที่ยังมี NaN (ซึ่งไม่ควรมีแล้ว)
        data = data.dropna(axis=1)           
        # --- (สิ้นสุดตรรกะการกรอง v8) ---
        
        if data.empty:
            print("ไม่พบข้อมูลราคาเลยหลังจากการกรอง!")
            return None

        print(f"\nกรองข้อมูลสำเร็จ! เหลือ {data.shape[1]} หุ้นที่มีข้อมูลครบถ้วน")
        print(f"ได้ข้อมูลในช่วง {data.shape[0]} วันทำการ")
        return data

    except Exception as e:
        print(f"เกิดข้อผิดพลาดรุนแรงในการดึงข้อมูล: {e}")
        return None
if __name__ == "__main__":
    
    # 1. กำหนด "จักรวาล" ของหุ้นที่ผู้ใช้อาจเลือก (จำลอง)
    user_selected_stocks = ["AOT.BK", "DELTA.BK", "TLI.BK", "OR.BK"]
    
    print(f"ผู้ใช้เลือก: {user_selected_stocks}")

    # 2. กำหนด START_DATE แบบไดนามิก
    ipo_dates = {
        "TLI.BK": "2022-07-22", # วันที่ TLI เริ่มเทรดจริง
        "OR.BK": "2021-02-11",   # วันที่ OR เริ่มเทรดจริง
        "SCGP.BK": "2020-10-22"
    }

    dynamic_start_date = pd.to_datetime("2020-01-01") 

    for stock in user_selected_stocks:
        if stock in ipo_dates:
            ipo_date = pd.to_datetime(ipo_dates[stock])
            if ipo_date > dynamic_start_date:
                dynamic_start_date = ipo_date 
    
    START_DATE = dynamic_start_date.strftime('%Y-%m-%d')
    END_DATE = "2024-12-31"   
    
    print(f"START_DATE ที่ปรับแล้วคือ: {START_DATE}")

    # 3. เรียกฟังก์ชัน (v7)
    price_data = get_set50_data(user_selected_stocks, START_DATE, END_DATE)
    
    if price_data is not None and not price_data.empty:

        daily_returns = price_data.pct_change()
        daily_returns = daily_returns.dropna(axis=0, how='any') 
        
        print("\n--- ตัวอย่างผลตอบแทนรายวัน (5 วันแรก) ---")
        print(daily_returns.head())
        
        print(f"\nขนาดของข้อมูลผลตอบแทน: {daily_returns.shape}")

    else:
        print("ไม่สามารถดึงข้อมูลราคาได้")
        