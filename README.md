# 迪士尼乐拍通下载器

[English](README_EN.md)

一款用于下载上海迪士尼乐园乐拍通已购照片的桌面应用程序。

## 功能特点

- 通过内置浏览器登录迪士尼乐拍通账号
- 自动获取所有已购买的照片
- 支持选择性下载指定乐拍通卡的照片
- 显示下载进度
- 支持中英文双语界面

## 系统要求

- Windows 10/11

## 下载与安装

### 推荐方式：下载可执行文件

1. 前往 [Releases 页面](https://github.com/yubingjiaocn/disney-photo-fetch/releases)
2. 下载最新版本的 `DisneyPhotoPass.exe`
3. 双击运行即可使用

### 开发者方式：从源码运行

如需从源码运行或参与开发：

1. 克隆或下载本仓库

2. 创建虚拟环境并安装依赖：
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

3. 运行程序：
```bash
python app/main.py
```
或双击 `run.bat`

### 自行打包

1. 确保已安装依赖（见上方步骤）

2. 运行打包脚本：
```bash
build.bat
```

3. 生成的可执行文件位于 `dist\DisneyPhotoPass.exe`

## 使用说明

1. 启动程序后，点击"登录迪士尼乐拍通"按钮
2. 在弹出的浏览器窗口中使用手机号和密码登录
3. 登录成功后，程序会自动获取您的乐拍通卡信息
4. 选择要下载的乐拍通卡（默认全选）
5. 点击"下载照片"按钮开始下载
6. 照片将保存到程序同目录下的 `downloads` 文件夹

## 项目结构

```
disney-photo-fetch/
├── app/
│   ├── main.py              # 主程序入口
│   ├── downloader.py        # 下载逻辑
│   ├── login_window.py      # 登录窗口
│   ├── login_subprocess.py  # 登录子进程
│   └── i18n.py              # 国际化支持
├── assets/
│   └── icon.ico             # 应用图标
├── requirements.txt         # Python 依赖
├── build.bat               # Windows 打包脚本
├── build.sh                # Linux/Mac 打包脚本
└── run.bat                 # Windows 运行脚本
```

## 技术栈

- [Flet](https://flet.dev/) - 跨平台 GUI 框架
- [PyWebView](https://pywebview.flowrl.com/) - 内嵌浏览器
- [httpx](https://www.python-httpx.org/) - HTTP 客户端

## 许可证

本项目采用 [MIT-0 许可证](LICENSE)。

## 隐私说明

本软件的所有数据均在您的本地设备上处理，直接与迪士尼服务器通信。任何数据都不会发送给开发者或第三方。详情请参阅 [隐私政策](PRIVACY_CN.md)。

## 免责声明

请参阅 [DISCLAIMER.md](DISCLAIMER.md)。

本软件与华特迪士尼公司或上海迪士尼度假区没有任何关联。"迪士尼"、"乐拍通"、"PhotoPass" 等是华特迪士尼公司的注册商标。本软件仅供个人下载已购买照片使用。
