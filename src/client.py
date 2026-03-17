import re
import requests

from config import BASE_URL, HEADERS, REQUEST_TIMEOUT


def build_session() -> requests.Session:#build_session：意思是：“创建并配置一个会话对象”.这一整个函数的作用就是：创建一个带基础请求头的会话对象
# 你可以把它理解成：“造一个简化版浏览器，并且先给它穿好衣服（默认 headers）
    #创建一个 Session 对象，这个对象后面会被保存到变量 session 里。你以后可以反复用它发请求
    session = requests.Session()#不用 Session每次请求都像一个“新的陌生人,用 Session一个持续存在的浏览器会话。它会帮你记住很多状态，比如cookies、默认请求头
    session.headers.update(HEADERS)#session.headers，这是 session 这个会话对象的默认请求头。
#你可以理解成：这是一份“以后每次请求默认都会带上的请求头”
#update 是字典很常见的方法。
# 它的作用是：用新的键值对去更新原来的字典
# 比如：
# a = {"x": 1}
# a.update({"y": 2})
# 结果就变成：{"x": 1, "y": 2}
    return session


def get_html(session: requests.Session, url: str) -> str:
    response = session.get(url, timeout=REQUEST_TIMEOUT)#用这个 session 发一个 GET 请求
    response.raise_for_status()#如果 HTTP 状态码是错误状态，就直接抛异常
    return response.text
#返回响应体里的文本内容如果这是 HTML 页面，那 response.text 一般就是：<!DOCTYPE html>...一整页 HTML 字符串这正是后面 BeautifulSoup 需要的输入。
# 所以这一步相当于：把网页源码拿回来，交给后面的 parser 解析


def extract_csrf_token(html: str) -> str:
    """
    从首页 HTML 中提取 csrf-token
很多网站会在 HTML 里放这种 meta 标签：
<meta name="csrf-token" content="某个很长的值">
这样前端 JS 就能从页面里读出来，再塞进请求头。
    """
    match = re.search(r'<meta name="csrf-token" content="([^"]+)"', html)
# re.search(...)它的作用是：在一个字符串里查找“第一个符合规则的位置”
# < meta name = "csrf-token"content = "([^"]+)"意思是：固定匹配前半段< meta name = "csrf-token"content = (""
# 然后：([ ^ ")]+)表示：匹配一段“不是双引号”的内容，且至少有一个字符.你可以把它理解成：从content = " 开始，一直抓到下一个 "之前也就是说，如果HTML里有：< meta name = "csrf-token"content = "abc123xyz" >那这一段正则就会抓出：abc123xyz
#     比如你完全可以写成：
#     soup = BeautifulSoup(html, "html.parser")
#     token = soup.find("meta", {"name": "csrf-token"})["content"]这也是可以的。
    if not match:
        raise ValueError("未能从 HTML 中提取 csrf-token")#为什么这里要主动报错？尽早报错，不要默默继续执行
    return match.group(1)
#正则表达式里，如果你写了括号：(...)那么括号里的内容就会被当成一个“分组”。
# 你这里写的是：([^"]+)它是第一组，所以可以用：match.group(1)来取它。
# group(0)：整个匹配到的完整文本

def fetch_page_json(session: requests.Session, page: int, csrf_token: str) -> dict:#fetch_page_json意思为：获取页面 JSON 数据
    params = {"page": page}

    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Referer": BASE_URL,
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRF-Token": csrf_token,
    }
#Accept: 这个字段告诉服务器，客户端希望返回的内容是 JSON 格式。
# 比如，Accept: application/json 表示“我只想要 JSON 格式的数据”。
# Content-Type: 这个字段告诉服务器，我们发送的数据格式是 JSON。
# 比如，Content-Type: application/json 表示“我要发送 JSON 数据”。
# Referer: 这个字段告诉服务器，我们请求的页面是从哪里来的。通常，服务器可以用它来判断这个请求是否合法，比如是不是从你的网站发出的请求。
# X-Requested-With: 这个字段通常是 AJAX 请求的标志，告诉服务器这个请求是通过 JavaScript 发起的。它通常被设置为 XMLHttpRequest。
# X-CSRF-Token: 这个是我们从首页获取到的 CSRF token，它是防止跨站请求伪造攻击的一个安全标识。每次我们发请求时，必须带上这个 token 才能通过服务器的验证。

    response = session.get(#让多次请求共享同一个会话状态
        BASE_URL,
        params=params,
        headers=headers,
        timeout=REQUEST_TIMEOUT,
    )

    print("请求URL:", response.url)
    print("状态码:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))
    print("前200个字符:")
    print(response.text[:200])

    response.raise_for_status()
    # 这一行代码会检查响应的状态码：
    # 如果状态码表示请求成功（比如
    # 200），代码继续执行。
    # 如果状态码表示请求失败（比如
    # 404
    # 或
    # 500），raise_for_status()
    # 会抛出异常，程序会停止并进入异常处理流程。

    content_type = response.headers.get("Content-Type", "")#response.headers.get("Content-Type", ""): 获取响应头中的 Content-Type 字段。这个字段告诉我们服务器返回的数据类型。
    if "json" not in content_type.lower():
        raise ValueError(
            f"page={page} 返回的不是 JSON。 "
            f"Content-Type={content_type}, 前200字符={response.text[:200]!r}"
        )

    return response.json()