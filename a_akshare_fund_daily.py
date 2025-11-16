import time

import akshare as ak
import datetime
import chinese_calendar
import warnings
warnings.filterwarnings("ignore")

def is_today_stock_trading_day():
    """
    获取当天日期（格式 YYYYMMDD），并判断是否为 A 股交易日。

    Returns:
        tuple: (date_str: str, is_trading: bool)
    """
    today = datetime.date.today()
    date_str = today.strftime("%Y%m%d")

    # chinese_calendar.is_workday(date) 返回 True 表示是工作日（含调休上班的周末）
    # A股交易日 ≈ 工作日（因为节假日休市，调休日若为工作日则开市）
    is_trading = chinese_calendar.is_workday(today)

    return date_str, is_trading

if __name__ == '__main__':
    date_str, is_trading = is_today_stock_trading_day()
    print(f"日期: {date_str}, 是否为股票交易日: {is_trading}")
    if is_trading:
        df5 = ak.stock_market_fund_flow()  # 行业/个股主力资金流入流出，我没太搞懂是干啥的，应该有用，衡量上证和深证大盘的整体时长资金
        # 录入本地数据库
        save_dir = f'D:/爬股票/workspace/akshare_market_fund_database/akshare_market_fund_{date_str}.xlsx'
        df5.to_excel(save_dir, index=False)
        print(f'已录入本地数据：{save_dir}')

        time.sleep(5)


        df2 = ak.stock_sector_fund_flow_rank()  # 行业板块资金流排名,有用但很不稳定
        # 录入本地数据库
        save_dir = f'D:/爬股票/workspace/akshare_sector_fund_database/akshare_sector_fund_{date_str}.xlsx'
        df2.to_excel(save_dir, index=False)
        print(f'已录入本地数据：{save_dir}')