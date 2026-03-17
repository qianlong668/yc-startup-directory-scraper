\# YC AI 创业公司目录全量采集项目



这是一个面向公开网站目录页的完整数据采集项目。



本项目从首页 HTML 分析开始，进一步结合浏览器 Network 面板分析、会话复现、CSRF 处理、分页 JSON 抓取、字段标准化、去重与 CSV 导出，最终完成对 Y Combinator AI 创业公司目录的全量采集。



最终成功获取 \*\*1461\*\* 条公司记录。



\---



\## 项目概述



Y Combinator 官网提供公开的创业公司目录，其中 AI 行业目录页包含大量创业公司信息。



但这个页面并不是一个简单的静态 HTML 页面：



\- 首页 HTML 只包含首批可见的公司卡片

\- 页面继续向下滚动时，会动态加载更多公司

\- 从前端表现看像“无限滚动”

\- 从后台数据组织看，后续数据实际是按分页 JSON 返回的



因此，如果只做最基础的 HTML 解析，只能拿到一部分数据，无法完成全量采集。



本项目通过“首页 HTML + 后续 JSON”的混合抓取方案，解决了这个问题。



\---



\## 项目成果



\- 成功抓取记录数：\*\*1461\*\*

\- 输出格式：\*\*CSV\*\*

\- 输出文件：`outputs/yc\_ai\_startups\_full.csv`



主要字段包括：



\- `id`

\- `slug`

\- `company\_name`

\- `yc\_batch`

\- `status`

\- `team\_size`

\- `location`

\- `city`

\- `country`

\- `year\_founded`

\- `one\_liner`

\- `long\_description`

\- `tags`

\- `website`

\- `small\_logo\_url`

\- `logo\_url`

\- `linkedin\_url`

\- `twitter\_url`

\- `github\_url`

\- `profile\_url`

\- `source\_page`



\---



\## 为什么这个项目有价值



这个项目不只是一个简单的“网页源码解析练习”。



它体现了更接近真实业务的数据采集能力，包括：



\- 判断首屏 HTML 是否为完整数据

\- 使用浏览器开发者工具定位真实数据来源

\- 区分无关请求与目标数据请求

\- 复现浏览器会话环境

\- 处理 cookie、CSRF token 与 XHR 请求头

\- 获取全量目录数据而不是仅抓首屏内容

\- 输出可直接使用的结构化结果



对于现代网站来说，很多页面并不会把完整数据直接静态写在 HTML 中，因此这类能力比单纯 BeautifulSoup 解析更有实际价值。



\---



\## 项目难点



\### 1. 首页 HTML 不包含全部数据

直接使用 `requests + BeautifulSoup` 请求首页，只能拿到首批可见公司卡片，不能直接覆盖整个目录。



\### 2. 页面表现为无限滚动

从用户角度看，页面会随着滚动不断加载更多公司，而不是点击“下一页”按钮。



\### 3. 浏览器请求和脚本请求返回结果不同

在浏览器开发者工具中，后续加载请求返回的是 JSON；但使用普通 `requests.get()` 请求同一 URL 时，可能只会返回 HTML。



\### 4. 需要处理前端请求上下文

为了稳定复现浏览器里的 JSON 请求，需要分析并处理：

\- session cookie

\- CSRF token

\- `X-Requested-With`

\- `Accept`

\- `Referer`



\---



\## 解决思路



\### 第一步：抓取首页 HTML

程序首先请求目录首页 HTML，完成两件事：



1\. 提取首批可见公司卡片

2\. 从页面中提取 CSRF token



\### 第二步：分析浏览器 Network 面板

通过浏览器开发者工具观察页面滚动时触发的请求，发现：



\- 页面前端是无限滚动

\- 但后台数据实际上是按分页 JSON 组织的



\### 第三步：复现浏览器会话

使用 `requests.Session()` 维持会话状态，并结合：



\- cookie

\- csrf token

\- `X-Requested-With: XMLHttpRequest`

\- `Accept: application/json`

\- `Referer`



成功获取第 2 页及之后页面的 JSON 数据。



\### 第四步：循环抓取后续分页

根据 JSON 返回结果中的分页字段：



\- `currentPage`

\- `totalPages`

\- `hasMore`



循环请求所有后续页面，直到抓取完整目录数据。



\### 第五步：字段标准化与导出

将首页 HTML 数据与后续 JSON 数据统一整理为结构化字段，并完成：



\- 文本清洗

\- 标签拼接

\- URL 补全

\- 去重

\- CSV 导出



\---



\## 技术栈



\- Python

\- requests

\- requests.Session

\- BeautifulSoup4

\- pandas

\- logging

\- 浏览器开发者工具（Network / XHR / Headers 分析）



\---



\## 项目结构



```text

yc\_startup\_directory\_scraper/

├─ src/

│  ├─ config.py

│  ├─ client.py

│  ├─ parser.py

│  ├─ exporter.py

│  ├─ logger.py

│  └─ main.py

├─ outputs/

├─ logs/

├─ requirements.txt

└─ README\_CN.md

安装方式

pip install -r requirements.txt

requirements.txt 示例

requests

beautifulsoup4

pandas

运行方式



在项目根目录执行：



python src/main.py

日志输出示例

2026-03-15 15:45:19 | INFO | page=30 获取到 11 条

2026-03-15 15:45:19 | INFO | Step 4: 保存 CSV...

2026-03-15 15:45:19 | INFO | ===== Run Summary =====

2026-03-15 15:45:19 | INFO | Total rows before dedupe: 1461

2026-03-15 15:45:19 | INFO | CSV file: outputs\\yc\_ai\_startups\_full.csv

2026-03-15 15:45:19 | INFO | Log file: logs\\app.log

输出示例



示例记录如下：



{

&#x20;   "id": "",

&#x20;   "slug": "scale-ai",

&#x20;   "company\_name": "Scale AI",

&#x20;   "yc\_batch": "S2016",

&#x20;   "status": "Active",

&#x20;   "team\_size": "500 employees",

&#x20;   "location": "San Francisco, CA, USA",

&#x20;   "city": "",

&#x20;   "country": "",

&#x20;   "year\_founded": "",

&#x20;   "one\_liner": "",

&#x20;   "long\_description": "Scale accelerates the development of AI within organizations of any size...",

&#x20;   "tags": "artificial-intelligence|machine-learning",

&#x20;   "website": "",

&#x20;   "small\_logo\_url": "",

&#x20;   "logo\_url": "",

&#x20;   "linkedin\_url": "",

&#x20;   "twitter\_url": "",

&#x20;   "github\_url": "",

&#x20;   "profile\_url": "https://www.ycombinator.com/companies/scale-ai",

&#x20;   "source\_page": "https://www.ycombinator.com/companies/industry/ai"

}

{

&#x20;   "id": "",

&#x20;   "slug": "ontora",

&#x20;   "company\_name": "Ontora",

&#x20;   "yc\_batch": "P2026",

&#x20;   "status": "Active",

&#x20;   "team\_size": "3 employees",

&#x20;   "location": "San Francisco, CA, USA",

&#x20;   "city": "",

&#x20;   "country": "",

&#x20;   "year\_founded": "",

&#x20;   "one\_liner": "",

&#x20;   "long\_description": "Ontora unlocks real-time operational knowledge across the company...",

&#x20;   "tags": "ai|feedback|robotic-process-automation",

&#x20;   "website": "",

&#x20;   "small\_logo\_url": "",

&#x20;   "logo\_url": "",

&#x20;   "linkedin\_url": "",

&#x20;   "twitter\_url": "",

&#x20;   "github\_url": "",

&#x20;   "profile\_url": "https://www.ycombinator.com/companies/ontora",

&#x20;   "source\_page": "https://www.ycombinator.com/companies/industry/ai"

}

我在这个项目中学到了什么



通过这个项目，我不只是练习了 HTML 解析，还进一步掌握了：



如何判断一个页面的 HTML 是否包含完整数据



如何使用浏览器开发者工具定位真实数据源



如何区分脚本资源、监控请求与真正的数据请求



如何复现浏览器会话环境



如何处理 session、cookie 与 CSRF token



如何把抓取代码组织成可维护、可扩展的项目结构



作品集亮点



这个项目可以重点展示我具备以下能力：



不只会抓静态 HTML



会分析前端数据加载机制



会复现浏览器发起的真实请求



能获取全量公开目录数据，而不是只抓首屏内容



能输出结构化、可直接使用的交付结果



项目说明



本项目针对的是公开可访问的目录页，并采用了合理频率进行请求。



采集重点在于：



公开数据



结构化提取



控制请求频率



保持代码的可维护性与扩展性



后续可扩展方向



后续还可以继续增强：



增加失败页重试机制



增加分页进度统计



支持通过参数抓取其他 YC 行业目录



增加 JSON 导出



进一步统一首页 HTML 与后续 JSON 字段



增加字段完整性校验

