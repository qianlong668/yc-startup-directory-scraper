import logging

from config import LOG_DIR, LOG_FILE


def setup_logger() -> logging.Logger:#返回值类型提示
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("yc_directory_logger")#获取 logger 对象,从 logging 系统里取一个“名字叫这个的日志器”,如果这个名字的 logger 已经存在，就拿已有的,如果不存在，就创建一个新的
    logger.setLevel(logging.INFO)#把这个 logger 的最低记录级别设为 INFO

    if logger.handlers:#logger.handlers 表示：
# 当前这个 logger 身上已经挂了哪些输出通道
# 后面你会看到你给它加了两个 handler：
# file_handler
# stream_handler
# 所以这里的 handlers 可以理解成：
# logger 的“输出设备列表”,如果这个 logger 已经配置过输出通道了，那就直接返回，不要再重复配置
        return logger

    formatter = logging.Formatter(#创建日志格式器,决定日志长什么样的模板
        fmt="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",#这是在控制时间字段怎么显示
    )

    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")#创建一个“把日志写进文件”的输出通道
    # 什么是Handler？
    # 这是日志系统的另一个核心概念。
    # 你可以这样记：
    # Logger负责“接收日志消息”
    # Formatter负责“决定日志长什么样”
    # Handler负责“把日志送到哪里去”
    # 所以Handler本质上是：日志输出通道
    # logging.FileHandler(...)的意思是：创建一个把日志写进文件的handler
    # 也就是说，后面凡是logger收到的日志，只要满足条件，就会被这个handler写进LOG_FILE。
    file_handler.setLevel(logging.INFO)#这个文件输出通道也只处理 INFO 级别及以上的日志
    # 注意这里你已经在logger上设过一次INFO了，为什么handler上还要再设一次？
    # 因为日志系统通常有两层过滤：
    # 第一层：logger自己的等级
    # 第二层：handler自己的等级,只有两层都放行，这条日志才会真正输出到那个handler。你现在两边都设成INFO，是最直观的写法。
    file_handler.setFormatter(formatter)#让文件日志也使用刚才定义的统一格式模板
#创建一个“把日志打印到控制台”的输出通道
    stream_handler = logging.StreamHandler()#logging.StreamHandler() 通常会把日志输出到：控制台
    stream_handler.setLevel(logging.INFO)
    stream_handler.setFormatter(formatter)
#把文件输出通道和控制台输出通道都装到logger上
    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

    return logger

# 一、先说这段代码整体在干什么
#
# 你可以先把它理解成：
#
# “准备一个记事员，让程序以后发生什么事，都可以记录下来。”
#
# 这个“记事员”就是 logger。
#
# 它会做两件事：
#
# 把日志打印到屏幕上
#
# 把日志写到文件里
#
# 比如以后你写：
#
# logger.info("开始抓取页面")
# logger.error("请求失败")
#
# 你就能：
#
# 在终端看到这些信息
#
# 在日志文件里也保存一份
#
# 二、第一行是什么意思
# import logging
#
# 这表示：
#
# 导入 Python 自带的 logging 模块。
#
# logging 是 Python 标准库里专门管“日志”的模块。
#
# 日志不是普通 print()，它更专业一些，可以分级别，比如：
#
# debug
#
# info
#
# warning
#
# error
#
# critical
#
# 三、第二行是什么意思
# from config import LOG_DIR, LOG_FILE
#
# 意思是：
#
# 从 config.py 里导入 LOG_DIR 和 LOG_FILE 这两个变量。
#
# 一般它们可能长这样：
#
# from pathlib import Path
#
# BASE_DIR = Path(__file__).resolve().parent.parent
# LOG_DIR = BASE_DIR / "logs"
# LOG_FILE = LOG_DIR / "app.log"
#
# 也就是说：
#
# LOG_DIR 是日志文件夹路径
#
# LOG_FILE 是日志文件路径
#
# 比如：
#
# LOG_DIR = Path("logs")
# LOG_FILE = Path("logs/app.log")
# 四、函数定义这一行是什么意思
# def setup_logger() -> logging.Logger:
#
# 拆开看。
#
# 1）def
#
# 表示定义函数。
#
# 2）setup_logger
#
# 函数名。
#
# 这个名字意思是：
#
# setup = 设置、配置
#
# logger = 日志记录器
#
# 合起来就是：
#
# “配置日志记录器”
#
# 3）()
#
# 这个函数没有参数。
#
# 也就是说调用时你直接写：
#
# logger = setup_logger()
#
# 就行了，不需要额外传东西。
#
# 4）-> logging.Logger
#
# 这是返回值类型提示。
#
# 意思是：
#
# 这个函数最后会返回一个 logging.Logger 对象。
#
# 也就是返回一个 logger。
#
# 五、这一句是什么意思
# LOG_DIR.mkdir(parents=True, exist_ok=True)
#
# 这句很重要。
#
# 1）LOG_DIR
#
# 这是日志目录，比如：
#
# Path("logs")
# 2）.mkdir()
#
# 这是 Path 对象的方法，意思是：
#
# 创建文件夹。
#
# 比如：
#
# Path("logs").mkdir()
#
# 就是创建 logs 文件夹。
#
# 3）parents=True
#
# 意思是：
#
# 如果上级目录不存在，也一起创建。
#
# 比如你要创建：
#
# logs/app/system
#
# 如果 logs 和 app 都还没有，parents=True 会帮你一路建出来。
#
# 4）exist_ok=True
#
# 意思是：
#
# 如果文件夹已经存在，不要报错。
#
# 正常情况下，如果目录已经有了，再 mkdir() 可能会报错。
# 加上这个参数后，就会变成：
#
# 没有就创建
#
# 已经有了就算了
#
# 5）这一整句翻译成人话
# LOG_DIR.mkdir(parents=True, exist_ok=True)
#
# 就是：
#
# 确保日志目录存在，如果没有就创建，有了就直接用。
#
# 六、这一句是什么意思
# logger = logging.getLogger("yc_directory_logger")
#
# 这句是核心之一。
#
# 1）logging.getLogger(...)
#
# 意思是：
#
# 获取一个 logger 对象。
#
# 如果这个名字的 logger 已经存在，就拿现成的。
# 如果还没有，就新建一个。
#
# 2）"yc_directory_logger"
#
# 这是 logger 的名字。
#
# 也就是说你现在拿到的是一个叫：
#
# "yc_directory_logger"
#
# 的日志记录器。
#
# 这个名字主要是为了区分不同 logger。
#
# 比如有的项目里可能有：
#
# "app"
#
# "crawler"
#
# "db"
#
# "api"
#
# 你这里名字叫：
#
# "yc_directory_logger"
#
# 说明这个 logger 可能是给 YC Directory 这个项目用的。
#
# 3）这一句翻译成人话
# logger = logging.getLogger("yc_directory_logger")
#
# 就是：
#
# 拿一个名字叫 yc_directory_logger 的日志记录器来用。
#
# 七、这一句是什么意思
# logger.setLevel(logging.INFO)
#
# 这句是在设置 logger 的日志级别。
#
# 1）日志级别是什么
#
# 日志不是所有内容都一股脑输出，它有等级。
#
# 常见等级从低到高大概是：
#
# DEBUG
#
# INFO
#
# WARNING
#
# ERROR
#
# CRITICAL
#
# 你可以理解成：
#
# DEBUG：非常细的调试信息
#
# INFO：正常运行信息
#
# WARNING：警告
#
# ERROR：错误
#
# CRITICAL：严重错误
#
# 2）logging.INFO
#
# 表示：
#
# 只记录 INFO 及以上级别的日志。
#
# 也就是：
#
# info 会记录
#
# warning 会记录
#
# error 会记录
#
# critical 会记录
#
# debug 不会记录
#
# 3）这一句翻译成人话
# logger.setLevel(logging.INFO)
#
# 就是：
#
# 这个 logger 以后至少记录 INFO 级别的内容。
#
# 八、这一段是什么意思
# if logger.handlers:
#     return logger
#
# 这段非常重要，很多新手容易忽略。
#
# 1）logger.handlers 是什么
#
# 一个 logger 可以挂很多“处理器”，也就是 handlers。
#
# 比如：
#
# 一个 handler 负责写文件
#
# 一个 handler 负责输出到控制台
#
# 所以：
#
# logger.handlers
#
# 就是这个 logger 当前已经挂了哪些处理器。
#
# 2）if logger.handlers:
#
# 意思是：
#
# 如果这个 logger 已经有 handler 了……
#
# 也就是说，它已经配置过了。
#
# 3）为什么要这样判断
#
# 因为如果你每次调用 setup_logger() 都重新加 handler，就会出问题。
#
# 比如第一次调用：
#
# 加一个 file_handler
#
# 加一个 stream_handler
#
# 第二次再调用：
#
# 又加一个 file_handler
#
# 又加一个 stream_handler
#
# 这样以后你写一条日志，就会重复输出两遍、三遍。
#
# 5）这一整段翻译成人话
# if logger.handlers:
#     return logger
#
# 就是：
#
# 如果这个 logger 之前已经配置好了，就直接返回，不要重复添加处理器。
#
# 九、这一段是什么意思
# formatter = logging.Formatter(
#     fmt="%(asctime)s | %(levelname)s | %(message)s",
#     datefmt="%Y-%m-%d %H:%M:%S",
# )
#
# 这个是在设置日志的显示格式。
#
# 1）logging.Formatter(...)
#
# 就是创建一个“格式器”。
#
# 它的作用是：
#
# 决定日志最终长什么样。
#
# 2）fmt="%(asctime)s | %(levelname)s | %(message)s"
#
# 这里定义了日志格式。
#
# 里面这几个东西的意思是：
#
# %(asctime)s：时间
#
# %(levelname)s：日志级别名字
#
# %(message)s：你写的日志内容
#
# 所以日志最终会长得像这样：
#
# 2026-03-15 14:30:22 | INFO | 开始抓取页面
# 3）datefmt="%Y-%m-%d %H:%M:%S"
#
# 这是时间格式。
#
# 意思是时间显示成这种样子：
#
# 2026-03-15 14:30:22
#
# 分别是：
#
# %Y：四位年份
#
# %m：月份
#
# %d：日期
#
# %H：小时
#
# %M：分钟
#
# %S：秒
#
# 4）这一段翻译成人话
# formatter = logging.Formatter(
#     fmt="%(asctime)s | %(levelname)s | %(message)s",
#     datefmt="%Y-%m-%d %H:%M:%S",
# )
#
# 就是：
#
# 定义以后日志长什么样：时间 | 级别 | 内容。
#
# 十、这一段是什么意思
# file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
# file_handler.setLevel(logging.INFO)
# file_handler.setFormatter(formatter)
#
# 这是“文件处理器”。
#
# 1）logging.FileHandler(...)
#
# 意思是：
#
# 创建一个处理器，专门把日志写入文件。
#
# 这里文件路径是：
#
# LOG_FILE
#
# 编码是：
#
# utf-8
#
# 所以日志会写进指定文件里，而且支持中文。
#
# 2）file_handler.setLevel(logging.INFO)
#
# 表示这个文件处理器也只处理 INFO 及以上级别的日志。
#
# 3）file_handler.setFormatter(formatter)
#
# 表示给这个文件处理器套上前面定义好的格式器。
#
# 所以写进文件的日志就会是这种格式：
#
# 2026-03-15 14:30:22 | INFO | 开始抓取页面
# 4）这一整段翻译成人话
#
# 就是：
#
# 创建一个“写文件用”的日志处理器，设置它只记录 INFO 以上日志，并且按指定格式写入。
#
# 十一、这一段是什么意思
# stream_handler = logging.StreamHandler()
# stream_handler.setLevel(logging.INFO)
# stream_handler.setFormatter(formatter)
#
# 这是“控制台处理器”。
#
# 1）logging.StreamHandler()
#
# 意思是：
#
# 创建一个处理器，把日志输出到终端/控制台。
#
# 通常你运行程序时，在 PyCharm 的 Run 窗口里看到的日志，就是它干的。
#
# 2）stream_handler.setLevel(logging.INFO)
#
# 也是设置级别为 INFO 以上。
#
# 3）stream_handler.setFormatter(formatter)
#
# 也是套上同样的日志格式。
#
# 4）这一整段翻译成人话
#
# 就是：
#
# 创建一个“打印到屏幕”的日志处理器，也按同样的格式输出。
#
# 十二、这一段是什么意思
# logger.addHandler(file_handler)
# logger.addHandler(stream_handler)
#
# 这两句是把前面创建好的 handler 挂到 logger 上。
#
# 1）logger.addHandler(file_handler)
#
# 表示：
#
# 以后 logger 记录日志时，同时写进文件。
#
# 2）logger.addHandler(stream_handler)
#
# 表示：
#
# 以后 logger 记录日志时，同时打印到终端。
#
# 3）所以最后效果是什么
#
# 当你以后写：
#
# logger.info("开始抓取")
#
# 会同时发生两件事：
#
# 终端里看到
# 2026-03-15 14:30:22 | INFO | 开始抓取
# 日志文件里也写入
# 2026-03-15 14:30:22 | INFO | 开始抓取
# 十三、最后这一句是什么意思
# return logger
#
# 意思是：
#
# 把配置好的 logger 返回出去。
#
# 这样外面就可以这样用：
#
# logger = setup_logger()
# logger.info("程序开始")
# logger.error("请求失败")
# 十四、把整个函数翻译成大白话
#
# 我给你整段翻译一下：
#
# def setup_logger() -> logging.Logger:
#
# 定义一个函数，专门配置并返回一个 logger。
#
# LOG_DIR.mkdir(parents=True, exist_ok=True)
#
# 先确保日志目录存在。
#
# logger = logging.getLogger("yc_directory_logger")
#
# 拿到一个名字叫 yc_directory_logger 的日志记录器。
#
# logger.setLevel(logging.INFO)
#
# 设置 logger 只记录 INFO 级别及以上的日志。
#
# if logger.handlers:
#     return logger
#
# 如果这个 logger 之前已经配置过 handler，就直接返回，避免重复添加。
#
# formatter = logging.Formatter(...)
#
# 定义日志长什么样，格式是：时间 | 级别 | 内容。
#
# file_handler = logging.FileHandler(...)
#
# 创建一个把日志写入文件的处理器。
#
# stream_handler = logging.StreamHandler()
#
# 创建一个把日志打印到终端的处理器。
#
# logger.addHandler(file_handler)
# logger.addHandler(stream_handler)
#
# 把这两个处理器都挂到 logger 上。
#
# return logger
#
# 最后把配置好的 logger 返回。
#
# 十五、你可以把 logger、handler、formatter 这样理解
#
# 这是最适合新手的理解方式。
#
# 1）logger
#
# 像“总管”。
#
# 负责接收你写的日志命令。
#
# 比如：
#
# logger.info("开始运行")
# 2）handler
#
# 像“执行员”。
#
# 负责决定日志发到哪里去：
#
# 发到文件
#
# 发到屏幕
#
# 发到别的地方
#
# 3）formatter
#
# 像“排版员”。
#
# 负责决定日志长什么样。
#
# 合起来就是：
#
# logger：我要记一条日志
#
# handler：把日志送到哪里
#
# formatter：日志显示成什么格式