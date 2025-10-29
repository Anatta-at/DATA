import yfinance as yf
import pandas as pd
import time

def get_set50_data(tickers_list, start_date, end_date):
    """
    ดึงข้อมูลราคาปิดที่ปรับปรุงแล้ว (Adjusted Close) จาก yfinance
    และกรองข้อมูลโดยใช้ bfill + ffill เพื่อจัดการข้อมูล NaN
    """
    
    print(f"กำลังพยายามดึงข้อมูล {len(tickers_list)} tickers...")
    print(f"จากวันที่: {start_date} ถึง {end_date}")
    print("(yfinance auto_adjust=True - ใช้ 'Close' ที่ปรับปรุงแล้ว)")
    
    try:
        # Retry loop: เพื่อจัดการข้อผิดพลาดชั่วคราว (เช่น 'database is locked')
        # โดยจะพยายามดาวน์โหลดใหม่ 3 ครั้ง
        raw_data = None
        max_attempts = 3
        for attempt in range(1, max_attempts + 1):
            try:
                raw_data = yf.download(
                    tickers_list,
                    start=start_date,
                    end=end_date,
                    threads=False, # ปิด multi-threading เพื่อลดโอกาสเกิดข้อผิดพลาด
                )
                break # หากสำเร็จ ให้ออกจาก loop
            except Exception as e:
                print(f"yf.download ล้มเหลว (ครั้งที่ {attempt}/{max_attempts}): {e}")
                if attempt < max_attempts:
                    sleep_time = 1 * attempt
                    print(f"รอ {sleep_time} วินาที แล้วลองใหม่...")
                    time.sleep(sleep_time)
                else:
                    raise # หากล้มเหลว 3 ครั้ง ให้ส่ง error
        
        if raw_data.empty:
            print("yf.download return DataFrame ว่างเปล่า")
            return None

        # 1. แยกคอลัมน์ 'Close' ออกมา
        data = None
        if len(tickers_list) > 1:
            # กรณีดึงหลาย Tickers (Multi-index DataFrame)
            if 'Close' in raw_data.columns:
                data = raw_data['Close']
            else:
                print("ไม่พบ 'Close' ใน Multi-index DataFrame")
                return None
        else:
            # กรณีดึง Ticker เดียว (Simple DataFrame)
            if 'Close' in raw_data.columns:
                data = raw_data[['Close']] 
                data.columns = tickers_list # ตั้งชื่อคอลัมน์ให้ถูกต้อง
            else:
                print("ไม่พบ 'Close' ใน Simple DataFrame")
                return None

        # --- ตรรกะการกรองข้อมูล (v8 Logic) ---
        data = data.dropna(axis=0, how='all') # ลบแถว (วัน) ที่เป็น NaN ทั้งหมด (เช่น วันหยุด)
        data = data.dropna(axis=1, how='all') # ลบคอลัมน์ (หุ้น) ที่เป็น NaN ทั้งหมด (เช่น ดึงข้อมูลล้มเหลว)
        
        # เติมข้อมูลย้อนหลัง (bfill) ก่อน
        # เพื่อจัดการ NaN ของวัน IPO (เติมราคาวันแรกย้อนหลังไป)
        data = data.bfill() 
        
        # แล้วค่อยเติมข้อมูลไปข้างหน้า (ffill)
        # เพื่ออุดช่องว่างระหว่างวัน หรือจัดการหุ้นที่ Delisted
        data = data.ffill()               
        
        # ลบหุ้นที่ยังมี NaN (ซึ่งไม่ควรมีแล้ว)
        data = data.dropna(axis=1)         
        # --- สิ้นสุดตรรกะการกรอง ---
        
        if data.empty:
            print("ไม่พบข้อมูลราคาเลยหลังจากการกรอง!")
            return None

        print(f"\nกรองข้อมูลสำเร็จ! เหลือ {data.shape[1]} หุ้นที่มีข้อมูลครบถ้วน")
        print(f"ได้ข้อมูลในช่วง {data.shape[0]} วันทำการ")
        return data

    except Exception as e:
        print(f"เกิดข้อผิดพลาดรุนแรงในการดึงข้อมูล: {e}")
        return None