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
        df_all = pro.daily(trade_date=f'{date_str}') # 搭建自己的本地K线数据库
        # 定义中英文列名映射
        columns_cn = {
            'ts_code': '股票代码',
            'trade_date': '交易日期',
            'open': '开盘价',
            'high': '最高价',
            'low': '最低价',
            'close': '收盘价',
            'pre_close': '昨收价',
            'change': '涨跌额',
            'pct_chg': '涨跌幅（%）',
            'vol': '成交量（手）',
            'amount': '成交额（千元）'
        }
        # 重命名列
        df = df_all.rename(columns=columns_cn)
        # 录入本地数据库
        save_dir = f'D:/爬股票/workspace/tushare_price_database/tushare_price_{date_str}.xlsx'
        df.to_excel(save_dir, index=False)
        print(f'已录入本地数据：{save_dir}')