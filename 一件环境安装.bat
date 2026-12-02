title 一键安装脚本
cd /d C:\Windows\System32
python.exe -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install requests -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install numpy scipy matplotlib -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install urllib3 -i https://pypi.tuna.tsinghua.edu.cn/simple
echo 安装完成！可根据提示信息检查安装是否出错(可直接关闭这个窗口)
timeout /t 9999 /nobreak >nul
