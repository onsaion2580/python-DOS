import requests
import time
import json
import warnings
import gc
from concurrent.futures import ThreadPoolExecutor, as_completed

warnings.filterwarnings("ignore")
requests.packages.urllib3.disable_warnings()

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36 Edg/154.0.0.0',
    'Connection': 'close',
}


def create_session():
    """每个线程单独创建session，不全局共享，关闭连接池缓存"""
    from requests.adapters import HTTPAdapter

    class NoPoolAdapter(HTTPAdapter):
        def init_poolmanager(self, connections, maxsize, block=False, **kwargs):
            # connections=0，关闭连接池缓存，用完直接销毁
            kwargs['socket_options'] = [(6, 1, 1)]  # TCP_NODELAY
            super().init_poolmanager(connections=0, maxsize=0, block=False,** kwargs)

    sess = requests.Session()
    sess.mount("http://", NoPoolAdapter())
    sess.mount("https://", NoPoolAdapter())
    return sess


def task(url, index):
    sess = create_session()
    resp = None
    try:
        # 使用with管理response，保证一定关闭
        with sess.get(
            url,
            headers=HEADERS,
            timeout=8,
            stream=True,
            verify=False,
            allow_redirects=True
        ) as resp:
            # 消费流，捕获读取chunk时异常
            for chunk in resp.iter_content(chunk_size=1024):
                pass
        print(f"成功运行{index}次", end="\r")
    except Exception:
        pass
    finally:
        # 兜底关闭
        if resp is not None:
            try:
                resp.close()
            except Exception:
                pass
        sess.close()
        # 释放局部对象，帮助垃圾回收
        del sess, resp
        gc.collect(generation=0)


def main():
    print("=====多线程工具=====")
    print("1.手动输入  2.云端获取")
    try:
        mode = int(input("\n 链接获取方法："))
    except Exception:
        return

    url, total = "", 0
    if mode == 1:
        url = input("输入链接：").strip()
        try:
            total = int(input("刷取次数："))
        except Exception:
            return
    elif mode == 2:
        # 临时session仅用于获取配置
        tmp_sess = create_session()
        try:
            res = tmp_sess.get("https://api.datao2233.top/index.json", headers=HEADERS, timeout=10)
            data = json.loads(res.text)
            url = data["urls"]
            total = int(data["nubl"])
        except Exception:
            print("获取失败")
            return
        finally:
            tmp_sess.close()

    thread_input = input("\n线程数(默认15)：").strip()
    MAX_THREADS = int(thread_input) if thread_input.isdigit() else 15

    # 分批大小：建议2~5倍线程数，防止队列堆积
    BATCH_SIZE = MAX_THREADS * 3
    print(f"\n 启动：线程={MAX_THREADS} 总次数={total}，分批大小{BATCH_SIZE}")
    print("脚本正常并发跑流中，多线程输出序号出错属于正常现象")

    start = time.time()
    completed = 0

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        # 分批提交，而不是一次性submit全部total个任务！
        while completed < total:
            batch_tasks = []
            remain = total - completed
            take = min(BATCH_SIZE, remain)
            for i in range(completed + 1, completed + take + 1):
                fut = executor.submit(task, url, i)
                batch_tasks.append(fut)
            # 等待这一批全部完成，才继续下一批，控制内存队列规模
            for _ in as_completed(batch_tasks):
                pass
            completed += take
            # 每一批结束做一次垃圾回收
            gc.collect()

    print(f"\n 完成！耗时：{round(time.time()-start,2)}s")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n 停止")
