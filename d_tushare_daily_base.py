import datetime
import chinese_calendar
import tushare as ts
# https://tushare.pro/
# https://tushare.pro/document/1?doc_id=108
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
        # 设置你的 token
        ts.set_token('de5387575ded29461568e2cd14f0e29893d79b0c77e7a2382cb87e2b')  # 替换成你自己的
        pro = ts.pro_api()
        #多个股票
        df_base = pro.stock_basic(exchange='', list_status='L') # 股票的基本面,每小时最多访问一次，获取行业板块信息
        # 录入本地数据库
        save_dir = f'D:/爬股票/workspace/tushare_base_database/tushare_base_{date_str}.xlsx'
        df_base.to_excel(save_dir, index=False)
        print(f'已录入本地数据：{save_dir}')