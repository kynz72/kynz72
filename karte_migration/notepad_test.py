"""メモ帳で、クリップボード経由の日本語貼り付けが動くか確認する。"""
import subprocess, time
import pyautogui, pyperclip

subprocess.Popen(["notepad.exe"])
time.sleep(3)
pyperclip.copy("テスト患者 山田太郎\n病名: 高血圧症\n処方: アムロジピン5mg")
pyautogui.hotkey("ctrl", "v")
time.sleep(1)
pyautogui.hotkey("ctrl", "a")
pyautogui.hotkey("ctrl", "c")
print("clipboard:", pyperclip.paste())
