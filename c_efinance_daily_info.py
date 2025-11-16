import efinance as ef #　股票数据爬取库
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
        # 获取实时行情数据
        # df = ef.stock.get_realtime_quotes()
        # 获取所有公司业绩数据
        df2 = ef.stock.get_all_company_performance()
        # 合并实时行情和业绩数据
        # df3 = df.merge(df2, on='股票代码', how='left')
        # 分批获取基础信息
        def get_base_info_batch(stock_codes): # 我现在怀疑这个函数的信息是不全的
            return ef.stock.get_base_info(stock_codes)
        # 排序
        df_final2 = df2.sort_values(['股票代码'])
        # 录入本地数据库
        save_dir = f'D:/爬股票/workspace/efinance_daily_database/efinance_company_{date_str}.xlsx'
        df_final2.to_excel(save_dir, index=False)
        print(f'已录入本地数据：{save_dir}')

