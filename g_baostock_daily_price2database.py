'''合并所有股票今日K线数据为一张总表'''
import os
import pandas as pd
from datetime import datetime
from tqdm import tqdm
import chinese_calendar

# ================================
# 配置路径
# ================================
OUTPUT_DIR = r"D:/爬股票/workspace/baostock_daily_price_v2"  # 原始股票文件目录
SAVE_DIR = r"D:/爬股票/workspace/baostock_daily_price_database_v2"
os.makedirs(SAVE_DIR, exist_ok=True)


def is_today_stock_trading_day():
    today = datetime.today().date()
    date_str = today.strftime("%Y-%m-%d")
    is_trading = chinese_calendar.is_workday(today)
    return date_str, is_trading


# 主程序
if __name__ == '__main__':
    from datetime import timedelta  # 补充导入

    try:
        target_date,is_trading = is_today_stock_trading_day()
        if is_trading:
            print(f"🔍 目标合并日期: {target_date}")

            all_rows = []
            files_processed = 0

            for filename in tqdm(os.listdir(OUTPUT_DIR)):
                if not filename.endswith(".xlsx"):
                    continue

                filepath = os.path.join(OUTPUT_DIR, filename)
                try:
                    # 读取单个股票文件
                    df = pd.read_excel(filepath, dtype={'交易日期': str})

                    # 确保“交易日期”列存在
                    if '交易日期' not in df.columns:
                        print(f"⚠️ 跳过 {filename}：缺少‘交易日期’列")
                        continue

                    # 查找目标日期的行
                    row_today = df[df['交易日期'] == target_date]
                    if not row_today.empty:
                        # 添加文件名信息（可选）
                        # row_today = row_today.copy()
                        # row_today['原始文件'] = filename
                        all_rows.append(row_today.iloc[0])  # 取第一行（通常只有一行）
                        files_processed += 1
                    else:
                        print(f'{filename}指定日期为空')

                except Exception as e:
                    print(f"❌ 读取 {filename} 失败: {e}")
                    continue

            if not all_rows:
                print("❗ 未找到任何股票在目标日期的数据。")
            else:
                # 合并所有行
                merged_df = pd.DataFrame(all_rows)
                merged_df.reset_index(drop=True, inplace=True)

                # 保存路径
                save_path = os.path.join(SAVE_DIR, f"baostock_price_{target_date}.xlsx")
                merged_df.to_excel(save_path, index=False, engine='openpyxl')
                print(f"✅ 成功合并 {len(all_rows)} 只股票的数据")
                print(f"📁 已保存至: {save_path}")

    except Exception as e:
        print(f"💥 合并过程出错: {e}")