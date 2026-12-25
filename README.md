# ADB State Check

把一次 `adb devices -l` 输出转成中文排查建议或 JSON。适合在求助前生成不含设备序列号、IP 和型号的摘要。工具只读取输入，不调用 ADB，也不会修改设备。

## 用法

需要 Python 3.9 或更新版本，无第三方依赖。已有文本文件时可跳过 ADB 安装。

```sh
adb devices -l | python adb_state.py
python adb_state.py devices.txt --json
```

输入文件支持 UTF-8 和带 BOM 的 UTF-16。每次检测请保留标题行。

## 排查反复断连

把多次输出依次保存在同一文件，运行 `python adb_state.py devices.txt --history`。每行 `List of devices attached` 开始一次新检测，空列表也会保留。设备序号在每次检测中重新计算，无法跨次识别同一台设备。

默认只显示最后一次结果。加上 `--history --json` 后按时间顺序输出数组。两种模式的退出码都取决于最后一次检测。

## 单次检测示例

```text
List of devices attached
demo123  unauthorized
```

输出示例

```text
#1  unauthorized  解锁手机，核对电脑指纹，确认是自己的电脑后再授权。
```

退出码 0 表示恰好一台设备且状态为 `device`，1 表示无设备、多设备或状态异常，2 表示输入错误。`ready` 只描述 ADB 连接，无法判断系统是否完成启动。请勿直接分享原始文件。

## 区分服务故障和设备断开

如果日志包含标准错误输出，工具会识别常见的 ADB 服务启动和连接失败信息。只包含标准输出的管道无法看到这些错误。可以在 PowerShell 中运行以下命令。

```powershell
adb devices -l 2>&1 | python adb_state.py --json
```

检测到明确的失败信息后，本次结果会舍弃可能过时的设备列表，返回 `{"devices": [], "ready": false, "error": "adb_command_failed"}`。原始错误中的路径和网络地址不会写入摘要。最后一次检测失败时退出码为 2，正常空列表仍为 1。下一行设备列表标题会开始新检测。

运行模拟测试用 `python -m unittest -v`。
