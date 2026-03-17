from pathlib import Path
import pandas as pd#在这里它的作用主要是：
# 把字典列表转成 DataFrame
# 去重
# 导出 CSV


def save_rows_to_csv(rows: list[dict], output_file: Path) -> None:#把“多行数据”保存成 CSV
    output_file.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(rows)
#把“字典列表”转换成“表格对象”
# 比如输入：
# [
#     {"company_name": "Scale AI", "location": "San Francisco"},
#     {"company_name": "Podium", "location": "Lehi"},
# ]
# 转换后，DataFrame 大概像这样：
# company_name	location
# Scale AI	San Francisco
# Podium	Lehi
# 所以你可以把：
# pd.DataFrame(rows)
# 理解成：
# “把 Python 里的记录列表，变成二维表格”
# 这一步非常适合导出 CSV。

    if not df.empty:
        if "id" in df.columns:#终极去重，df.columns 表示这个 DataFrame 的列名集合即使当前这张表的表头集合，意思就是：这个表格里有没有 id 这一列
            df = df.drop_duplicates(subset=["id", "profile_url"], keep="first")#drop_duplicates(...) 是删除重复行，用 id 和 profile_url 这两个字段，一起判断重复
# 也就是说，pandas 会把这两列看成一个组合键。只有当两行的：id 一样,profile_url 也一样,才会被认为是重复记录。
        else:
            df = df.drop_duplicates(subset=["profile_url"], keep="first")#如果没有 id 这一列，那就退一步，只按 profile_url 去重
#因为对你这个项目来说，profile_url 很像公司的公开唯一地址，比如：
# https://www.ycombinator.com/companies/scale-ai
# https://www.ycombinator.com/companies/podium
# 这个字段通常非常适合作为去重主键。
#keep="first"当发现重复记录时，保留第一条，删除后面的重复条
    df.to_csv(output_file, index=False, encoding="utf-8-sig")