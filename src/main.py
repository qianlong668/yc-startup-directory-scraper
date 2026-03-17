#业务流程编排层
#这个文件做的事就是：
# 先初始化日志和会话
# 再抓首页 HTML 拿首屏数据和 csrf token
# 再请求 page=2 确认 JSON 分页信息
# 然后循环抓取剩余分页 JSON
# 最后汇总并导出 CSV，再打印运行总结
# 这就是它的完整业务逻辑。
import time

from client import build_session, extract_csrf_token, fetch_page_json, get_html
from config import BASE_URL, LOG_FILE, OUTPUT_FILE, REQUEST_SLEEP_SECONDS
from exporter import save_rows_to_csv
from logger import setup_logger
from parser import normalize_company_row, parse_directory_page


def main():
    logger = setup_logger()#创建并拿到一个日志对象

    session = build_session()#创建一个带默认 headers 的持续会话

    logger.info("Step 1: 抓取第 1 页 HTML...")
    html = get_html(session, BASE_URL)#输出html整页 HTML 文本字符串。作用 A：解析首批公司卡片
# 首页 HTML 本身就有一批可见公司。
# 作用 B：提取 csrf token
# 后续 JSON 请求需要它。
# 所以首页 HTML 不是“多余的一步”，而是：
# 既拿首屏数据，又拿后续请求凭证
    csrf_token = extract_csrf_token(html)#从首页 HTML 里提取出后续请求要用的 token
    logger.info("已提取 csrf-token")

    first_page_rows = parse_directory_page(html, source_page=BASE_URL)#首页解析出来的数据行列表
    logger.info(f"第 1 页 HTML 解析到 {len(first_page_rows)} 条")

    logger.info("Step 2: 请求 page=2 的 JSON，获取分页信息...")
    page2_data = fetch_page_json(session=session, page=2, csrf_token=csrf_token)
#为什么 page=2 这一步还肩负“获取分页信息”的任务？
# 因为你需要知道：整个目录一共有多少页，而这个信息并不在首页HTML里直接给你。但后续JSON里有：currentPage，totalPages，hasMore
# 所以程序通过先请求page = 2，顺带拿到：总页数total_pages，这样后面才知道要循环到哪里。
    total_pages = page2_data.get("totalPages", 2)
#优先拿 JSON 里的 totalPages
# 如果没拿到，就默认当成 2
# 为什么默认值是 2？
# 因为既然你已经成功拿到了 page=2，
# 那最保守也说明至少有两页。
# 这不是绝对完美的默认值，但算合理。
    logger.info(f"总页数: {total_pages}")

    all_rows = list(first_page_rows)#先把首页解析到的数据放进总结果列表里
#处理 page=2 的公司数据
    page2_companies = page2_data.get("companies", [])
    page2_rows = [#用列表推导式做标准化，他本质等价于：
# page2_rows = []
# for company in page2_companies:
#     row = normalize_company_row(
#         company,
#         source_page=f"{BASE_URL}?page=2",
#     )
#     page2_rows.append(row)
        normalize_company_row(
            company,
            source_page=f"{BASE_URL}?page=2",
        )
        for company in page2_companies
    ]
    all_rows.extend(page2_rows)
#这行和 append 不一样，append
# 是把整个对象当一个元素加进去。
# extend
# 是把一个列表里的多个元素，逐个加到当前列表里。
# 这里你要的是：
# 把 page2 的多条记录合并进总结果列表
# 所以用 extend 是对的。
# 如果误写成：
# all_rows.append(page2_rows)
# 那 all_rows 里会多嵌一层列表，结构就乱了
    logger.info(f"page=2 获取到 {len(page2_rows)} 条")
#为什么 page=2 不直接也放进这个循环里？
# 你当然可以改写成从 2 开始循环，但当前写法有一个好处：先把 page=2 单独拿出来确认总页数，然后再循环剩下的
# 这让流程更清晰：
# 第一步：首页
# 第二步：确认 JSON 分页信息
# 第三步：批量抓后续页，这比直接混在一个循环里更容易读懂。
    logger.info("Step 3: 抓取剩余 JSON 分页...")
    for page in range(3, total_pages + 1):#ython 的 range(a, b) 是：包含 a，不包含 b.所以如果你想抓到 total_pages 本身，就要写：range(3, total_pages + 1)，这个是 Python 循环里非常基础但很重要的细节。
        try:
            logger.info(f"正在抓取 page={page} ...")
            page_data = fetch_page_json(session=session, page=page, csrf_token=csrf_token)
            companies = page_data.get("companies", [])

            rows = [
                normalize_company_row(
                    company,
                    source_page=f"{BASE_URL}?page={page}",
                )
                for company in companies
            ]
            all_rows.extend(rows)
            logger.info(f"page={page} 获取到 {len(rows)} 条")

        except Exception as e:#每一页抓取都单独保护，某一页失败，不影响后面页继续抓，局部失败，不拖垮全局流程
            logger.error(f"page={page} 抓取失败: {e}")

        time.sleep(REQUEST_SLEEP_SECONDS)#它不在 try 里面，而是在外面。这意味着：不管这一页成功还是失败，都会暂停一下再继续
#输出运行总结
    logger.info("Step 4: 保存 CSV...")
    save_rows_to_csv(all_rows, OUTPUT_FILE)

    logger.info("===== Run Summary =====")
    logger.info(f"Total rows before dedupe: {len(all_rows)}")#为什么这里写的是 before dedupe
# 因为你后面真正去重是在 exporter.py 的保存阶段里做的。
# 所以这里记录的条数是：
# 去重前，主流程累积到的总条数
# 这个命名是准确的。
    logger.info(f"CSV file: {OUTPUT_FILE}")
    logger.info(f"Log file: {LOG_FILE}")

    if all_rows:
        logger.info("前 5 行预览：")
        for row in all_rows[:5]:
            logger.info(row)


if __name__ == "__main__":
    main()