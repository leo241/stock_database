'''股票日K数据增量更新 + 技术指标'''
import baostock as bs
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
import chinese_calendar
import warnings
from tqdm import tqdm

warnings.filterwarnings("ignore")


# ================================
# 辅助函数
# ================================
def is_today_stock_trading_day():
    today = datetime.today().date()
    date_str = today.strftime("%Y%m%d")
    is_trading = chinese_calendar.is_workday(today)
    return date_str, is_trading


def calc_rsi(close, window=14):
    diff = close.diff()
    gain = diff.where(diff > 0, 0)
    loss = -diff.where(diff < 0, 0)
    avg_gain = gain.rolling(window).mean()
    avg_loss = loss.rolling(window).mean()
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def max_drawdown(series):
    roll_max = series.expanding().max()
    drawdown = (series - roll_max) / roll_max
    return drawdown.min()


def sharpe_ratio(returns, rf_daily=0.02 / 252):
    returns = returns.dropna()
    if len(returns) < 2 or returns.std() == 0:
        return np.nan
    excess = returns - rf_daily
    return excess.mean() / excess.std() * np.sqrt(252)


# ================================
# 配置参数
# ================================
START_DATE_FULL = "2018-01-02"  # 首次全量起始日
OUTPUT_DIR = "D:/爬股票/workspace/baostock_daily_price_v2"

# 技术指标所需最大窗口：30（Sharpe/回撤）+ 14（收益率）+ 缓冲 → 取50
RECALC_WINDOW = 50

if __name__ == '__main__':
    date_str, is_trading = is_today_stock_trading_day()
    print(f"日期: {date_str}, 是否为股票交易日: {is_trading}")

    if not is_trading:
        print("📅 今日非交易日，跳过更新。")
        exit(0)

    lg = bs.login()
    if lg.error_code != '0':
        print(f"❌ 登录失败：{lg.error_msg}")
        raise SystemExit
    print("✅ 成功登录 Baostock")

    try:
        # 获取全量 A 股列表（同全量逻辑）
        print("📥 获取 A 股股票列表...")
        stock_basic_rs = bs.query_stock_basic()
        stock_list = []
        while stock_basic_rs.next():
            data = stock_basic_rs.get_row_data()
            code = data[0]
            name = data[1]
            out_date = data[3]
            if code.startswith(("sh.60", "sh.68", "sz.00", "sz.30")) and out_date == "":
                market_suffix = "SH" if code.startswith("sh.") else "SZ"
                clean_code = code[3:] + "." + market_suffix
                stock_list.append((clean_code, name))
        print(f"✅ 共 {len(stock_list)} 只有效 A 股")

        # 字段映射（同前）
        columns_cn = {
            'date': '交易日期', 'code': '证券代码', 'open': '开盘价', 'high': '最高价',
            'low': '最低价', 'close': '收盘价', 'preclose': '昨收盘价', 'volume': '成交量（手）',
            'amount': '成交额（元）', 'adjustflag': '复权状态', 'turn': '换手率（%）',
            'tradestatus': '交易状态', 'pctChg': '涨跌幅（%）', 'peTTM': '滚动市盈率',
            'pbMRQ': '市净率', 'psTTM': '滚动市销率', 'pcfNcfTTM': '滚动市现率', 'isST': '是否ST股'
        }
        numeric_cols = [
            '开盘价', '最高价', '最低价', '收盘价', '昨收盘价',
            '成交量（手）', '成交额（元）', '换手率（%）', '涨跌幅（%）',
            '滚动市盈率', '市净率', '滚动市销率', '滚动市现率'
        ]
        adjust_map = {'1': '不复权', '2': '前复权', '3': '后复权'}
        tradestatus_map = {'1': '正常交易', '0': '停牌'}
        isst_map = {'1': '是', '0': '否'}

        total = len(stock_list)
        for idx, (stock_code, stock_name) in tqdm(enumerate(stock_list, start=1)):
            try:
                market = "sz" if stock_code.endswith(".SZ") else "sh"
                bs_code = f"{market}.{stock_code[:6]}"
                safe_name = "".join(c if c not in r'\/:*?"<>|' else '_' for c in stock_name)
                filepath = os.path.join(OUTPUT_DIR, f"{stock_code}_{safe_name}.xlsx")

                # ———————— 1. 确定需要拉取的数据范围 ————————
                if os.path.exists(filepath):
                    # 增量模式：读取已有数据
                    df_old = pd.read_excel(filepath, dtype={'交易日期': str})
                    df_old['交易日期'] = pd.to_datetime(df_old['交易日期']).dt.strftime('%Y-%m-%d')
                    last_date = df_old['交易日期'].max()
                    start_fetch = (datetime.strptime(last_date, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
                    full_mode = False
                else:
                    # 首次全量
                    df_old = pd.DataFrame()
                    start_fetch = START_DATE_FULL
                    full_mode = True

                # ———————— 2. 拉取新数据 ————————
                print(f"[{idx}/{total}] 📥 {stock_code} ({stock_name}) | 从 {start_fetch} 开始获取")
                fields = ("date,code,open,high,low,close,preclose,volume,amount,adjustflag,"
                          "turn,tradestatus,pctChg,peTTM,pbMRQ,psTTM,pcfNcfTTM,isST")
                rs = bs.query_history_k_data_plus(
                    code=bs_code,
                    fields=fields,
                    start_date=start_fetch,
                    end_date=datetime.today().strftime("%Y-%m-%d"),
                    frequency="d",
                    adjustflag="3"
                )

                new_data = []
                while rs.next():
                    new_data.append(rs.get_row_data())
                if not new_data:
                    if not full_mode:
                        print(f"   ⏩ 无新数据")
                    continue

                df_new = pd.DataFrame(new_data, columns=rs.fields)
                df_new.rename(columns=columns_cn, inplace=True)
                for col in numeric_cols:
                    if col in df_new.columns:
                        df_new[col] = pd.to_numeric(df_new[col], errors='coerce')
                df_new['复权状态'] = df_new['复权状态'].map(adjust_map).fillna(df_new['复权状态'])
                df_new['交易状态'] = df_new['交易状态'].map(tradestatus_map).fillna('未知')
                df_new['是否ST股'] = df_new['是否ST股'].map(isst_map).fillna('否')
                df_new['交易日期'] = pd.to_datetime(df_new['交易日期']).dt.strftime('%Y-%m-%d')

                # ———————— 3. 合并数据 ————————
                if full_mode:
                    df = df_new.copy()
                else:
                    df = pd.concat([df_old, df_new], ignore_index=True)
                df.sort_values('交易日期', inplace=True)
                df.reset_index(drop=True, inplace=True)

                # ———————— 4. 重算技术指标（仅最后 RECALC_WINDOW 行） ————————
                n_total = len(df)
                recalc_start = max(0, n_total - RECALC_WINDOW)
                df_tail = df.iloc[recalc_start:].copy()

                close = df_tail['收盘价']

                # 收益率 T-1 到 T-14
                for i in range(1, 15):
                    df_tail[f'收益率_T-{i}'] = close.pct_change(periods=i)

                # RSI
                df_tail['RSI'] = calc_rsi(close, 14)

                # 布林带
                bb_window = 20
                df_tail['布林中轨'] = close.rolling(bb_window).mean()
                std = close.rolling(bb_window).std()
                df_tail['布林上轨'] = df_tail['布林中轨'] + 2 * std
                df_tail['布林下轨'] = df_tail['布林中轨'] - 2 * std

                # MACD
                ema12 = close.ewm(span=12, adjust=False).mean()
                ema26 = close.ewm(span=26, adjust=False).mean()
                dif = ema12 - ema26
                dea = dif.ewm(span=9, adjust=False).mean()
                df_tail['MACD_DIF'] = dif
                df_tail['MACD_DEA'] = dea
                df_tail['MACD_柱'] = (dif - dea) * 2

                # 金叉死叉（需前一日数据，所以不能只算最新一天）
                df_tail['金叉'] = np.where(
                    (df_tail['MACD_DIF'] > df_tail['MACD_DEA']) &
                    (df_tail['MACD_DIF'].shift(1) <= df_tail['MACD_DEA'].shift(1)),
                    df_tail['最低价'] * 0.995, np.nan
                )
                df_tail['死叉'] = np.where(
                    (df_tail['MACD_DIF'] < df_tail['MACD_DEA']) &
                    (df_tail['MACD_DIF'].shift(1) >= df_tail['MACD_DEA'].shift(1)),
                    df_tail['最高价'] * 1.005, np.nan
                )

                # 最大回撤 & Sharpe
                df_tail['最大回撤_30'] = df_tail['收盘价'].rolling(30).apply(max_drawdown, raw=False)
                df_tail['Sharpe_30'] = df_tail['收益率_T-1'].rolling(30).apply(sharpe_ratio, raw=False)

                # ———————— 5. 更新原 DataFrame ————————
                for col in df_tail.columns:
                    if col not in df.columns:
                        df[col] = np.nan
                    df.loc[recalc_start:, col] = df_tail[col].values

                # ———————— 6. 保存 ————————
                df.to_excel(filepath, index=False, engine='openpyxl')
                mode_desc = "（全量）" if full_mode else "（增量）"
                print(f"   ✅ 已保存 {len(df_new)} 条新数据 {mode_desc}")

            except Exception as e:
                print(f"   ❌ {stock_code} 处理失败：{e}")
                continue

        print(f"\n🎉 增量更新完成！共处理 {total} 只股票。")

    finally:
        bs.logout()
        print("🔒 已登出 Baostock")