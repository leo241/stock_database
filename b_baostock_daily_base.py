import time
import datetime
import chinese_calendar
import baostock as bs
import pandas as pd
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
        # ================================
        # 登录 Baostock
        # ================================
        lg = bs.login()
        if lg.error_code != '0':
            print(f"❌ 登录失败：{lg.error_msg}")
            raise SystemExit

        try:
            # 存储结果列表
            all_stocks = []

            # ==================================================
            # 1. 获取所有股票基础信息
            # ==================================================
            print("🔍 正在获取所有股票基础信息...")
            rs_basic = bs.query_stock_basic()
            basic_data = []
            while rs_basic.next():
                basic_data.append(rs_basic.get_row_data())

            df_basic = pd.DataFrame(basic_data, columns=rs_basic.fields)
            print(f"共获取 {len(df_basic)} 条股票记录")

            # 过滤只保留 A股（type == '1'）且正常上市或已退市的
            df_a = df_basic[df_basic['type'] == '1'].copy()

            # 排除B股、优先股等
            df_a = df_a[
                df_a['code'].str.startswith(('sh.6', 'sz.0', 'sz.3'))
            ]

            # ==================================================
            # 2. 获取所有股票行业信息（一次性获取全量）
            # ==================================================
            print("📊 正在获取所有股票行业分类...")
            rs_industry = bs.query_stock_industry()
            industry_data = []
            while rs_industry.next():
                industry_data.append(rs_industry.get_row_data())

            df_industry = pd.DataFrame(industry_data, columns=rs_industry.fields)
            print(f"共获取 {len(df_industry)} 条行业记录")

            # ==================================================
            # 3. 合并基础信息 + 行业信息
            # ==================================================
            # 先处理基础表
            df_a.rename(columns={
                'code': '证券代码',
                'code_name': '公司名称',
                'ipoDate': '上市日期',
                'outDate': '退市日期',
                'type': '股票类型'
            }, inplace=True)

            # 添加“是否ST”字段
            df_a['是否ST股'] = df_a['公司名称'].apply(lambda x: '是' if str(x).startswith(('ST', '*ST')) else '否')
            df_a['风险标识'] = df_a['公司名称'].apply(
                lambda x: 'ST' if str(x).startswith('ST') else ('*ST' if str(x).startswith('*ST') else '正常')
            )

            # 处理退市状态
            df_a['上市状态'] = df_a['退市日期'].apply(
                lambda x: '已退市' if pd.notna(x) and x != 'None' and x != '' else '上市中'
            )

            # 只保留需要的列
            df_base = df_a

            # 行业表重命名
            df_industry.rename(columns={
                'code': '证券代码',
                'industry': '所属行业(证监会)',
            }, inplace=True)

            df_industry_clean = df_industry

            # 合并
            result = pd.merge(df_base, df_industry_clean, on='证券代码', how='left')

            # 填充缺失行业为“未知”
            for col in ['所属行业(证监会)']:
                result[col] = result[col].fillna('未知')


            # ==================================================
            # 4. 格式化证券代码为标准格式：002177.SZ / 600000.SH
            # ==================================================
            def to_standard_code(bs_code):
                if bs_code.startswith('sh.'):
                    return f"{bs_code[3:]}.SH"
                elif bs_code.startswith('sz.'):
                    return f"{bs_code[3:]}.SZ"
                return bs_code


            result['股票代码'] = result['证券代码'].apply(to_standard_code)
            # result = result[[
            #     '股票代码', '公司名称', '上市日期', '上市状态',
            #     '是否ST股', '风险标识',
            #     '所属行业(证监会)', '所属行业(申万)', '所属行业(中证)'
            # ]]

            # 按股票代码排序
            result.sort_values('股票代码', inplace=True)
            result.reset_index(drop=True, inplace=True)

            # ==================================================
            # 5. 输出结果
            # ==================================================
            print(f"\n✅ 成功构建A股全量基本信息表，共 {len(result)} 只股票\n")
            # 录入本地数据库
            save_dir = f'D:/爬股票/workspace/baostock_st_database/baostock_base_{date_str}.xlsx'
            result.to_excel(save_dir, index=False)
            print(f'已录入本地数据：{save_dir}')

        finally:
            bs.logout()