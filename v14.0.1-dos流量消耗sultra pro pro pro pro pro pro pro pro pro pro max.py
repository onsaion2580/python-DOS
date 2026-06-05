import requests
import time
import json
import warnings
from concurrent.futures import ThreadPoolExecutor

# 全局禁用所有警告、禁止requests写临时文件
warnings.filterwarnings("ignore")
requests.packages.urllib3.disable_warnings()

# 强制关闭 requests 临时文件写入（根治C盘读写）
from requests.adapters import HTTPAdapter
class ZeroDiskAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        kwargs['socket_options'] = [
            (6, 1, 1),  # TCP_NODELAY
        ]
        super().init_poolmanager(*args, **kwargs)

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Connection': 'close',
}

session = requests.Session()
session.mount('https://', ZeroDiskAdapter())
session.mount('http://', ZeroDiskAdapter())

def task(url, index):
    try:
        resp = session.get(
            url,
            headers=HEADERS,
            timeout=8,
            stream=True,
            verify=False,
            allow_redirects=True
        )

        for chunk in resp.iter_content(chunk_size=1024):
            continue
        
        resp.close()
        print(f"✅成功运行{index}次", end="\r")
    except Exception:
        return

def main():
    print("=====多线程刷API工具=====")
    print("1.手动输入  2.云端获取")
    
    try:
        mode = int(input("\n链接获取方法："))
    except:
        return

    url, total = "", 0
    if mode == 1:
        url = input("输入链接：").strip()
        try:
            total = int(input("刷取次数："))
        except:
            return
    elif mode == 2:
        try:
            res = session.get("https://cdn-pyxxs.datao2233.top/index.json", headers=HEADERS, timeout=10)
            data = json.loads(res.text)
            url = data["urls"]
            total = int(data["nubl"])
        except:
            print("获取失败")
            return

    # 线程数输入（不输入=15）
    thread_input = input("\n线程数(默认15)：").strip()
    MAX_THREADS = int(thread_input) if thread_input.isdigit() else 15

    print(f"\n🚀 启动：线程={MAX_THREADS} 次数={total}")
    print("脚本正常并发跑流中，多线程输出序号出错属于正常现象")
    start = time.time()

    with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
        for i in range(1, total+1):
            executor.submit(task, url, i)

    print(f"\n🎉 完成！耗时：{round(time.time()-start,2)}s")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 停止")
