import akshare as ak
import warnings
warnings.filterwarnings("ignore")

if __name__ == '__main__':
    df1 = ak.stock_info_a_code_name()  # 获取所有A股代码+名称映射表，每天更新覆盖
    # 录入本地数据库
    save_dir = f'D:/爬股票/workspace/akshare_big_env_database/akshare_code_name.xlsx'
    df1.to_excel(save_dir, index=False)
    print(f'已录入本地数据：{save_dir}')

    df9 = ak.macro_china_gdp() # 国内GDP，全量表，每天更新覆盖就行
    # 录入本地数据库
    save_dir = f'D:/爬股票/workspace/akshare_big_env_database/akshare_china_gdp.xlsx'
    df9.to_excel(save_dir, index=False)
    print(f'已录入本地数据：{save_dir}')

    df10 = ak.macro_china_cpi() # 居民消费价格指数，全量表，每天更新覆盖就行
    # 录入本地数据库
    save_dir = f'D:/爬股票/workspace/akshare_big_env_database/akshare_china_cpi.xlsx'
    df10.to_excel(save_dir, index=False)
    print(f'已录入本地数据：{save_dir}')

    df11 = ak.macro_china_pmi() # 制造业PMI，全量表，每天更新覆盖就行
    # 录入本地数据库
    save_dir = f'D:/爬股票/workspace/akshare_big_env_database/akshare_china_pmi.xlsx'
    df11.to_excel(save_dir, index=False)
    print(f'已录入本地数据：{save_dir}')

    df12 =ak.rate_interbank() # 银行拆借利率，全量表，每天更新覆盖就行，但是数值本身意义不明
    # 录入本地数据库
    save_dir = f'D:/爬股票/workspace/akshare_big_env_database/akshare_rate_interbank.xlsx'
    df12.to_excel(save_dir, index=False)
    print(f'已录入本地数据：{save_dir}')


