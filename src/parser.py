# parser.py的作用：把“原始网页/原始接口数据”变成“你项目里统一的数据格式”,本质上是“翻译层 / 归一化层”
import re#主要负责：文本模式识别和文本清洗

from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag#主要负责：把 HTML 字符串变成可以查找节点的树状结构


BASE_SITE = "https://www.ycombinator.com"

#为什么这个函数很重要
# 因为 HTML 页面里的文本经常很脏：
# 有换行
# 有缩进
# 有多个空格
# 有隐藏布局空白
# 如果你不统一清洗，后面就很容易出现：
# 文本不好看
# 匹配失败
# 去重不准
# 导出数据很乱
# 所以这个函数的价值是：
# 把所有从 HTML 里拿出来的文字变干净
# 这是一个非常典型的“基础小工具函数”。
def clean_text(text: str) -> str:
    if not text:#如果传进去的是 None，可能就出错。所以先做一层保护，让函数更稳。这叫：防御式编程先把明显不合法的输入挡住。
        return ""
    return re.sub(r"\s+", " ", text).strip()#把连续的空白字符替换成一个空格,这里的 \s+ 表示：空格、换行、制表符、多个连续空白都算。strip() 的作用是：去掉字符串两端的空白


def is_company_profile_href(href: str) -> bool:#判断某个链接是不是“公司详情页链接”
    if not href:
        return False#如果链接为空，当然不是有效公司链接。这个是最基础的防守。

    if not href.startswith("/companies/"):#这一步是在做第一层筛选
        return False

    blocked_prefixes = [#这是第二层筛选。前面那一步只能保证它是 /companies/ 下的链接，但 /companies/ 下面也不全是公司详情页。
#所以这里列出你明确不想要的前缀：行业页、地区页、batch 页
        "/companies/industry/",
        "/companies/location/",
        "/companies/batch/",
    ]

    for prefix in blocked_prefixes:#如果这个链接属于我们明确排除的类型，就返回 False
        if href.startswith(prefix):
            return False

    return True


def get_company_cards(soup: BeautifulSoup) -> list[Tag]:#从整页 HTML 里找到每一个公司卡片对应的 <li> 标签
    cards = []#用来存最终找到的公司卡片。
    seen_profile_urls = set()#这是一个集合，用来去重。

    for li in soup.find_all("li"):#把页面里所有 <li> 标签都先找出来
        profile_link = li.find("a", href=True)#找这个 li 里的第一个 a
        if not profile_link:
            continue

        href = profile_link.get("href", "")#get("href", "") 的意思是：安全地拿 href 属性,如果没有，就给空字符串。这比直接 profile_link["href"] 更稳，因为不会轻易 KeyError。
        if not is_company_profile_href(href):
            continue

        if href in seen_profile_urls:
            continue

        seen_profile_urls.add(href)
        cards.append(li)

    return cards

#这个函数背后的设计逻辑
# 你可以这样理解它的设计思想：
# 输入:一张公司卡片 HTML
# 输出:这个卡片最核心的链接：公司详情页 URL
# 为什么单独封装因为：这个字段非常重要,后面很多地方都要依赖它,从卡片里提链接的逻辑是独立的,所以值得单独写成函数。
def extract_profile_url(card: Tag) -> str:#从单张公司卡片里提取公司详情页链接
    for a in card.find_all("a", href=True):#在这张卡片内部，找所有带 href 的 <a>
#为什么要这样做？因为一张公司卡片里通常不止一个链接。
# 可能有：卡片整体链接、logo 链接、公司名称链接、其他可能的链接，而这些链接里，往往会有多个都指向同一个公司详情页。
# 所以这里不假设“只有一个 a”，而是把所有 a 都扫一遍，找到第一个符合规则的公司详情链接，这是一种更稳的写法。
        href = a.get("href", "")#如果属性不存在，不会报错,而是给你默认值 ""
#虽然这里已经写了 href=True，理论上已经筛掉了没有 href 的标签，但继续用 .get() 依然是一种稳妥习惯
        if is_company_profile_href(href):
            return urljoin(BASE_SITE, href)
#为什么一找到就 return:因为你只需要：
# 一张卡片对应的那个公司详情页链接,通常找到第一个合法的就够了。没必要继续往后扫。
# 这也是一种效率和明确性的体现：找到目标就返回,不做多余遍历
    return ""#如果一个都没找到,如果一个都没找到,说明这张卡片里没有合法的公司详情页链接。虽然正常情况下不太应该发生，但保底返回空字符串比直接崩掉更稳。


def extract_company_name(card: Tag) -> str:#从公司卡片里提取公司名称
    name_span = card.find("span", class_=lambda x: x and "text-2xl" in x)
#card.find("span", ...)
# 表示在这张卡片里找第一个 span 标签。
# class_=lambda x: x and "text-2xl" in x
# 意思是：
# 找 class 里包含 "text-2xl" 的 span
# 为什么这样找？
# 因为你观察页面结构后发现：
# 公司名通常就放在这个更大的字体元素里
# 也就是说，text-2xl 是你观察出来的一个“结构线索”。
    if name_span:#这一段为什么算“首选方案”,因为如果能找到这个 span，那公司名通常最干净、最准确。
# get_text(" ", strip=True)
# 这表示：把这个标签内部所有文字取出来、子标签之间用空格连接、两端去掉空白
# 比如里面有嵌套 <font>、<span> 也没关系，都会合并成纯文本。
# 再经过：clean_text(...)就会更干净。
        return clean_text(name_span.get_text(" ", strip=True))

    for a in card.find_all("a", href=True):#如果首选方案失败，就进入兜底方案，果没找到 text-2xl，那就去找公司详情页链接对应的 a 标签文本
# 为什么这样能兜底？
# 因为很多时候：公司名称本来就是可点击链接、所以写在 <a href="/companies/xxx">公司名</a> 里，那就算前面的 class 规则变了，这里还有机会拿到公司名。
# 为什么兜底方案不一定完美？
# 因为 a 标签里的文本有时候不只是公司名，可能还混进：
# batch
# status
# employees
# location
# 所以这个方案叫“兜底”，不是最佳方案。
# 但它仍然有价值，因为：
# 比完全取不到公司名要强
# 这就是一个真实项目里的常见取舍：
# 首选方案追求准确
# 兜底方案追求鲁棒
        href = a.get("href", "")
        if is_company_profile_href(href):
            text = clean_text(a.get_text(" ", strip=True))
            if text:
                return text

    return ""#最后兜底返回空字符串,这个函数很有代表性，因为它体现了：
# 网页解析常常不是“唯一规则”，而是“优先规则 + 兜底规则”这在真实网站里特别常见。


def extract_batch(card: Tag) -> str:#从整张公司卡片的文本里识别 YC 批次
#为什么这个函数不直接找某个标签？
# 因为 batch 在页面上通常是：
# 一小块 pill
# 一个短文本
# 不一定有特别稳定的标签结构
# 但它的文本格式非常稳定：
# 一个字母 + 四位年份
# 所以这里选择的策略不是“按 DOM 结构找”，而是：
# 先拿整张卡片文本，再用正则搜
# 这其实很聪明。
    text = clean_text(card.get_text(" ", strip=True))#取整个卡片的所有文字、合并成一个字符串、清洗空白
    match = re.search(r"\b([WSP]\d{4})\b", text, flags=re.IGNORECASE)
#\b表示单词边界防止匹配到奇怪的中间片段。
# [WSP]表示首字母只能是：W、S、P这是你根据 YC batch 格式观察出来的规则。
# \d{4}表示后面跟 4 位数字。
# 所以整体就是匹配：W2026、S2016、P2026
# 4. flags=re.IGNORECASE表示大小写不敏感。
# 因为接口或页面文本里可能是：w2026、W2026你都想识别。
    return match.group(1).upper() if match else ""#如果找到了：取第一组,转成大写,这样最后输出统一格式。如果没找到，就返回空字符串
# \b 在正则表达式里表示：
# 单词边界。
# 它不是“删除字符”，也不是“空格”，而是一个位置。
# 意思是：
# 这个位置的一边是“单词字符”，另一边不是“单词字符”。
# 一、先别急着背定义，先看效果
# 比如字符串：
# text = "cat scatter category cat."
# 如果你用正则：
# r"cat"
# 它会匹配到很多地方：
# cat
# scatter 里面的 cat
# category 里面的 cat
# 最后的 cat
# 因为它只是找连续的 "cat"
# 但如果你用：
# r"\bcat\b"
# 它只会匹配完整单词 cat，不会匹配：
# scatter 里的 cat
# category 开头的 cat
# 因为 \b 要求 cat 左右两边都得是“边界”。


def extract_description(card: Tag) -> str:#从卡片中提取公司简介 / 描述文本
    desc_div = card.find("div", class_=lambda x: x and "text-gray-600" in x)
    if desc_div:
        return clean_text(desc_div.get_text(" ", strip=True))
    return ""
#为什么这里又是按 class 找？
# 因为描述区通常在页面结构里会有比较稳定的视觉样式，比如：
# 灰色文字
# 单独一段说明
# 所以这里利用你观察到的类名线索：
# text-gray-600
# 这是不是绝对稳定？
# 不是绝对的，但在当前这个页面里足够有效。
# 这类写法的本质是：
# 根据当前页面的前端样式规律去取字段
# 这是 HTML 解析里很常见的做法。
# 代码逻辑很简单
# 找 class 包含 text-gray-600 的 div
# 如果找到了，提纯文本
# 清洗空白
# 返回
# 找不到就返回空字符串


def extract_tags(card: Tag) -> str:#从多个 pill 里筛出真正的业务标签,找到候选 pill → 清洗 → 排除无效内容 → 再加入结果
    tags = []#为什么不用 set？
# 因为最后你可能希望：
# 尽量保留页面原始顺序
# list 能保序，set 不能。
# 所以这里做的是：
# 用 list 保存顺序
# 用 if text not in tags 防重复
# 这是一个常见的小取舍。

    for el in card.find_all(class_=lambda x: x and "yc-tw-Pill" in str(x)):#找所有 class 里包含 yc-tw-Pill 的元素
#for el in card.find_all(class_=lambda x: x and "yc-tw-Pill" in str(x)):
# 整体意思是：
# 在 card 里面，找到所有 class 符合条件的标签。
# 这里的条件不是简单写死成：
# class_="yc-tw-Pill"
# 而是写成了一个函数条件：
# lambda x: x and "yc-tw-Pill" in str(x)
# 意思就是：
# 把每个标签的 class 值拿来检查一下，只要满足这个函数返回 True，就把这个标签找出来。
# 二、lambda 是什么
# lambda 可以理解成：
# 临时写一个很短的小函数。
# 比如普通函数你会这样写：
# def add_one(x):
#     return x + 1
# 而用 lambda 可以写成：
# lambda x: x + 1
# 这两个意思差不多。
# x and "yc-tw-Pill" in str(x)
# 它的意思是：
# 先确认 x 有值，再去判断里面有没有 "yc-tw-Pill"。
# 1）为什么要先写 x
# 因为有些标签可能根本没有 class。
# 这时 x 可能就是：
# None
# 如果你直接去判断：
# "yc-tw-Pill" in str(x)
# 虽然有时也能跑，但逻辑不够干净。
# 写成：
# x and "yc-tw-Pill" in str(x)
# 相当于说：
# 如果 x 是空的，就直接返回空/False
# 如果 x 不是空的，if 再继续判断后面
        text = clean_text(el.get_text(" ", strip=True))#先取文本并清洗,空文本直接跳过
        if not text:
            continue

        text = text.replace("Y Combinator Logo", "")#去掉无关文字,这个是很典型的“脏文本清洗”
        text = clean_text(text)

        if re.fullmatch(r"[WSP]\d{4}", text, flags=re.IGNORECASE):#排除 batch,如果这个 pill 实际上只是 batch，比如 W2026，那它不是业务标签，跳过
            continue

        if text and text not in tags:#去重后加入,两个判断：text 非空,之前没加过才加入。
            tags.append(text)

    return "|".join(tags)#为什么不用直接返回 list？因为你这个项目最终导出 CSV，CSV 里存字符串更方便。所以你把多个 tag 拼成：ai|fintech|b2b,这是一种很常见的导出格式


def extract_meta_line(card: Tag) -> str:#从公司卡片里找出那一行“元信息混合文本”也就是类似这种：
# Scale AI • S2016 • Active • 500 employees • San Francisco, CA, USA或者某种差不多的混合文本这行文字里面通常同时混着：公司名
# batch
# status
# employees
# location所以这个函数不是直接提最终字段，而是先把这一整条“混合信息字符串”抓出来。
     for a in card.find_all("a", href=True):#这里还是在这张卡片里找所有带链接的 a 标签。为什么要从 a 标签里找这条 meta line？因为这个页面结构里，你观察到：
# 这条混合信息很可能就包在一个公司详情链接的 a 标签里,也就是说，整块可点击区域里，文字被放在这个 a 里面。
        href = a.get("href", "")#这里逻辑还是一样：
# 不是所有 a 都要,只要指向公司详情页的那个 a,因为只有那个 a 里最可能包含公司本身的关键信息
        if is_company_profile_href(href):
            text = clean_text(a.get_text(" ", strip=True))#把这个 a 标签里面的所有可见文本全部取出来并清理空白。
            if text and len(text) < 300:#这个很关键，这是一种：
# 经验型过滤,为什么这么写？因为这个 a 标签内部有时可能不仅仅是一条 meta 信息，
# 它还可能把：公司名,meta line,描述,tags全都一起带出来。那样的话，这段文本就会非常长。
# 但是作者这里真正想拿的是：那条“简短的元信息行”它通常不会太长。
# 所以加了：len(text) < 300
# 意思是：如果这个文本太长，那我怀疑它不是我想要的 meta line,这个不是绝对规则，但在实战里很有用。
                return text
     return ""


def is_status_text(text: str) -> bool:#判断一段文本是不是公司状态.这是一种很好的写法，因为：
# 1）语义更清楚
# 你一眼就知道这句在干什么。
# 2）规则集中
# 以后如果状态类型要加：
# stealth
# shutdown
# 其他状态
# 只改这里就行。
# 3）更容易测试和复用
# 这个函数单独看就很明确。
    return text.lower() in {"active", "inactive", "acquired", "public"}#text.lower()意思是把文本转成小写。这样就不会受大小写影响。
# in {...} 意思是：看这个小写后的文本是否属于允许状态集合
# 当前你这里允许的状态有：active,inactive,acquired,public
# 这本质上是：枚举式识别,也就是明确列出你认定的合法状态。这个比模糊匹配更稳，因为状态这类字段一般取值范围比较有限。左边这个值，是否在右边这个容器里面。


def is_employees_text(text: str) -> bool:#判断一段文本是不是“员工数量相关文本”
    text_lower = text.lower()
    return "employee" in text_lower or "employees" in text_lower#这里没用正则表达式，直接判断这叫用足够简单、但能工作的规则，不是所有场景都要一上来上最复杂的正则


def extract_status_employees_location(card: Tag) -> tuple[str, str, str]:#先拿到混合文本，再逐步剥离无关部分，最后拆字段。这个函数真正厉害的地方在哪。
# 它最值得你学的不是某一行语法，而是：混合文本拆解思路流程是：先拿整条混合文本，去掉确定无关的内容，按分隔符拆段，用规则识别status，用规则识别employees，剩余内容用排除法当location，这非常像真实工作，不是课本式“页面结构永远完美”。
    meta_line = extract_meta_line(card)

    status = ""
    employees = ""
    location = ""#快速失败 / 早返回

    if not meta_line:
        return status, employees, location

    company_name = extract_company_name(card)
    batch = extract_batch(card)

    working = meta_line#建一个可修改副本，working 这个变量名很妙，意思是：当前正在处理中的文本版本，也就是“工作副本”。这是很常见的写法。

    if company_name and company_name in working:
        working = working.replace(company_name, "", 1)#如果这条混合信息里包含公司名，就把它删掉一次，只替换一次，这样更安全，避免某些极端情况下公司名在别处又被误删。

    working = working.replace("Y Combinator Logo", "")

    if batch and batch in working:
        working = working.replace(batch, "", 1)

    working = working.replace("•", "|")#因为原始页面里各段信息通常是用：•来分隔的。
    parts = [clean_text(p) for p in working.split("|") if clean_text(p)]#working.split("|"),把字符串按 | 切开，变成列表
#if clean_text(p)只保留非空片段。这样就把空白垃圾段过滤掉了。

    for part in parts:#如果还没识别到 status，并且这一段像状态，就把它记为 status,为什么加 not status？因为你只想记第一个匹配到的状态，不想后面覆盖掉。
        if not status and is_status_text(part):
            status = part
            continue

        if not employees and is_employees_text(part):#如果这一段像员工数量文本，就记下来。,如果这一段像员工数量文本，就记下来。
            employees = part
            continue

        if (#排除法
            not location
            and part != status
            and part != employees
            and "Y Combinator Logo" not in part
        ):
            location = part

    return status, employees, location


def parse_company_card(card: Tag, source_page: str) -> dict:#把一张 HTML 公司卡片，组装成你项目统一的一条字典记录
    company_name = extract_company_name(card)
    yc_batch = extract_batch(card)
    status, employees, location = extract_status_employees_location(card)
    short_description = extract_description(card)
    tags = extract_tags(card)
    profile_url = extract_profile_url(card)

    return {
        "id": "",
        "slug": profile_url.rstrip("/").split("/")[-1] if profile_url else "",#if profile_url else ""，如果没有 profile_url，就直接给空字符串。
# profile_url.rstrip("/")把末尾的 / 去掉。为什么？因为如果链接是：https: // www.ycombinator.com / companies / scale - ai /那直接split("/")[-1]会得到空字符串。所以先去掉末尾斜杠更稳。.split("/")[-1]按 / 切开，取最后一段。
# 比如：https: // www.ycombinator.com / companies / scale - ai
# 最后一段就是：scale - ai,这就是slug。
        "company_name": company_name,
        "yc_batch": yc_batch,
        "status": status,
        "team_size": employees,
        "location": location,
        "city": "",
        "country": "",
        "year_founded": "",
        "one_liner": "",
        "long_description": short_description,#因为首页 HTML 能拿到的描述，其实更像短描述，
# 但为了让首页 HTML 和后续 JSON 最终输出字段统一：JSON 那边用的是 long_description,首页 HTML 这边就先把短描述塞到 long_description,这是一种：为了统一 schema 而做的兼容映射
        "tags": tags,
        "website": "",
        "small_logo_url": "",
        "logo_url": "",
        "linkedin_url": "",
        "twitter_url": "",
        "github_url": "",
        "profile_url": profile_url,
        "source_page": source_page,
    }


def parse_directory_page(html: str, source_page: str) -> list[dict]:#把整页 HTML 解析成多条公司记录
    soup = BeautifulSoup(html, "html.parser")#这一步就是把原始字符串变成 HTML 树，后面才能查找节点。
    cards = get_company_cards(soup)

    rows = []
    seen_urls = set()

    for card in cards:#遍历每张卡片并解析
        row = parse_company_card(card, source_page=source_page)
        profile_url = row.get("profile_url", "")

        if not profile_url:#因为没有公司详情链接的记录，价值很低，也不稳定。所以这里直接过滤掉。
            continue

        if profile_url in seen_urls:#再做一次去重
            continue

        seen_urls.add(profile_url)
        rows.append(row)

    return rows
# parse_directory_page() 会做这些事：
# BeautifulSoup(html, ...)
# 找公司卡片
# 每张卡片提字段
# 去重
# 返回一个列表
# 最终 first_page_rows 会像这样：
# [
#     {...公司1...},
#     {...公司2...},
#     {...公司3...},
# ]
# 这个变量名也起得很好：
# first_page
# rows
# 一看就知道是：
# 首页解析出来的数据行列表


def normalize_company_row(company: dict, source_page: str) -> dict:#把后续分页 JSON 里的单个公司对象，转换成和首页 HTML 一样的统一格式.
#     company: dict这里输入的不是HTML
#     节点了，而是：JSON里的单个公司字典
#     比如接口里的一项可能长这样：
#     {
#         "id": 31166,
#         "slug": "unisson",
#         "name": "Unisson",
#         "batch_name": "w2026",
#         "ycdc_status": "Active",
#         "team_size": 2,
#         ...
#     }
# 而你的目标是把它变成项目统一的字段名。
    return {
        "id": company.get("id"),
        "slug": company.get("slug", ""),
        "company_name": company.get("name", ""),
        "yc_batch": (company.get("batch_name") or "").upper(),
        "status": company.get("ycdc_status", ""),
        "team_size": company.get("team_size"),
        "location": company.get("location", ""),
        "city": company.get("city", ""),
        "country": company.get("country", ""),
        "year_founded": company.get("year_founded"),
        "one_liner": company.get("one_liner", ""),
        "long_description": company.get("long_description", ""),
        "tags": "|".join(company.get("tags", [])),
        "website": company.get("website", ""),
        "small_logo_url": company.get("small_logo_url", ""),
        "logo_url": company.get("logo_url", ""),
        "linkedin_url": company.get("linkedin_url", ""),
        "twitter_url": company.get("twitter_url", ""),
        "github_url": company.get("github_url", ""),
        "profile_url": urljoin(BASE_SITE, company.get("ycdc_company_url", "")),
        "source_page": source_page,
    }
# 这是“字段映射”函数
#
# 比如：
#
# JSON 原字段
# company.get("name", "")
# 项目目标字段
# "company_name": ...
#
# 也就是说：
#
# 网站接口字段名 ≠ 你项目输出字段名
#
# 所以这里要做一次映射翻译。
#
# 4. 举几个典型字段讲
# company_name
# "company_name": company.get("name", ""),
#
# 接口里叫 name，你项目里统一叫 company_name。
#
# 这就是标准化。
#
# yc_batch
# "yc_batch": (company.get("batch_name") or "").upper(),
#
# 接口里可能是：
#
# w2026
#
# s2025
#
# 你这里统一转成：
#
# W2026
#
# S2025
#
# 这叫：
#
# 值标准化
#
# 不仅字段名统一，字段值格式也统一。
#
# status
# "status": company.get("ycdc_status", ""),
#
# 接口字段叫 ycdc_status，项目里统一输出为 status。
#
# tags
# "tags": "|".join(company.get("tags", [])),
#
# 接口里的 tags 是列表，例如：
#
# ["ai", "fintech", "b2b"]
#
# 你导出 CSV 时更方便的是字符串，所以拼成：
#
# ai|fintech|b2b
#
# 这和首页 HTML 分支里 extract_tags() 返回的格式就一致了。
#
# 这就是：
#
# 跨来源格式统一
# profile_url
# "profile_url": urljoin(BASE_SITE, company.get("ycdc_company_url", "")),
#
# 接口里给你的可能是：
#
# /companies/unisson
#
# 你要补成完整链接。
#
# 和 HTML 分支保持一致。
#
# 5. source_page
# "source_page": source_page,
#
# 这个字段很有用。
#
# 它表示：
#
# 这条数据是从哪一页拿到的
#
# 后面你做：
#
# 调试
#
# 回溯
#
# 质量检查
#
# 都会有帮助。