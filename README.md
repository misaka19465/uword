# Uword 自动答题脚本

## 注意

仅在我自己的手机上完成测试(1080x2340)，要用请自行修代码中的参考点。虽然写了简陋的分辨率自适应，但测试都没有成功。欢迎PR更新。我已经不再使用，不会再做修改。
只支持简单模式（一个单词对应一个问题）。

---------

本项目是一个用于自动完成外研U词（uword）微信小程序中单词题目的 Python 脚本，支持多平台（Android、Xorg、Windows）自动化操作。

## 功能简介

- 自动识别题目和选项，自动作答
- 支持多种题型（选择题、单词拼接题等）
- 支持 OCR 文字识别
- 支持 AI 辅助答题与答案缓存，提升答题准确率
- 支持多平台控制（ADB、Xorg、Windows）

## 依赖环境

- Python 3.7+
- 依赖包见 `requirements.txt`
- 需要配置好对应平台的控制环境（如 adb、Xorg、Windows 控制器）

## 安装依赖

Linux，使用GPU加速

阅读[paddlepaddle文档](https://www.paddlepaddle.org.cn/documentation/docs/zh/install/index_cn.html)，安装paddlepaddle-gpu，然后运行：

```bash
pip install -r requirements-gpu.txt
```

注意：必须先安装paddlepaddle-gpu

Linux, 不使用GPU加速（不推荐）

```bash
pip install -r requirements.txt
```

Windows

```cmd
pip install -r requirements-win.txt
```

## 使用方法

1. 启动微信小程序并进入 U词答题界面。
2. 运行脚本：

   ```bash
   python main.py -t android  # 或 xorg/windows
   ```

   可选参数：
   - `-c, --count` 指定单词数量（默认自动识别）
   - `-k, --key` 指定 AI Key
   - `--base-url` 指定 AI API 地址
   - `--model` 指定 AI 模型名

3. 按提示操作，脚本会自动识别题目、选项并作答。

## 主要文件说明

- `main.py`         主程序入口，自动化流程控制
- `ocr_utils.py`    OCR 识别工具
- `ai_utils.py`     AI 辅助答题工具
- `question_helper.py`  题目与选项解析
- `answer_cache.py` 答案缓存
- `adb_controller.py`/`xorg_controller.py`/`windows_controller.py`  各平台控制器

## 协议

本项目采用 GPLv3 开源协议。

---

如有问题或建议，欢迎 issue 或 PR。
