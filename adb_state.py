"""Summarize saved adb devices output without exposing device identifiers."""
import argparse
import json
import sys
from pathlib import Path

HINTS = {
    "device": "ADB 已连接。若系统仍在启动，请等待开机完成。",
    "unauthorized": "解锁手机，核对电脑指纹，确认是自己的电脑后再授权。",
    "offline": "重新插拔数据线，或检查无线调试连接。",
    "no permissions": "检查当前用户的 USB 访问权限和 udev 规则。",
    "recovery": "设备处于恢复模式，可用命令取决于恢复环境。",
    "sideload": "设备处于旁加载模式，常规 shell 可能不可用。",
    "bootloader": "设备处于引导加载程序模式，请核对当前启动模式。",
    "rescue": "设备处于救援模式，请核对当前启动模式。",
    "unknown": "状态未识别，请在本地检查原始输出。",
}


def summarize(text):
    devices = []
    started = False
    for line in text.splitlines():
        line = line.strip().lstrip("\ufeff")
        if line == "List of devices attached":
            started = True
            continue
        if not started or not line or line.startswith(("*", "adb:", "error:")):
            continue
        parts = line.split(maxsplit=1)
        if len(parts) < 2:
            continue
        tail = parts[1]
        state = "no permissions" if tail.startswith("no permissions") else tail.split()[0]
        if state not in HINTS:
            state = "unknown"
        devices.append({"index": len(devices) + 1, "state": state, "hint": HINTS[state]})
    if not started:
        raise ValueError("缺少 adb devices 输出标题，请检查输入。")
    return {"devices": devices, "ready": len(devices) == 1 and devices[0]["state"] == "device"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", help="saved adb output (default stdin)")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        raw = Path(args.file).read_bytes() if args.file else sys.stdin.buffer.read()
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        result = summarize(raw.decode(encoding))
    except (OSError, ValueError) as exc:
        parser.error(str(exc) if type(exc) is ValueError else "无法读取输入，请使用 UTF-8 或带 BOM 的 UTF-16。")
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        if not result["devices"]:
            print("未检测到设备。请检查数据线和 USB 调试状态。")
        if len(result["devices"]) > 1:
            print("检测到多个设备。执行后续命令时请用 adb -s 指定目标。")
        for item in result["devices"]:
            print("#{index}  {state}  {hint}".format(**item))
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    sys.exit(main())
