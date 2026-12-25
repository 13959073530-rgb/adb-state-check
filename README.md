# ADB State Check

把一次 `adb devices -l` 输出转成中文排查建议或 JSON。适合在求助前生成不含设备序列号、IP 和型号的摘要。工具只读取输入，不调用 ADB，也不会修改设备。

## 用法

需要 Python 3.9 或更新版本，无第三方依赖。已有文本文件时可跳过 ADB 安装。

```sh
adb devices -l | python adb_state.py
python adb_state.py devices.txt --json
```

输入文件支持 UTF-8 和带 BOM 的 UTF-16。每次输入一份完整的设备列表，保留标题行。

```text
List of devices attached
demo123  unauthorized
```

输出示例

```text
#1  unauthorized  解锁手机，核对电脑指纹，确认是自己的电脑后再授权。
```

退出码 0 表示恰好一台设备且状态为 `device`，1 表示无设备、多设备或状态异常，2 表示输入错误。`ready` 只描述 ADB 连接，无法判断系统是否完成启动。请勿直接分享原始文件。

运行模拟测试用 `python -m unittest -v`。
