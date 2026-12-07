"""カルテ移行 たたき台 (Windows / Python 3.10+)
  pip install pyautogui pyperclip
使い方:
  PC-A(ウィーメックス): python migrate.py extract patients.csv out.csv
  PC-B(クリアス)      : python migrate.py enter out.csv
中断: マウスを画面の左上隅に動かすと即停止(pyautogui FAILSAFE)。
再実行すると progress_*.txt を見て続きから再開します。
"""
import csv, sys, time, os
import pyautogui, pyperclip

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3          # 操作間の待ち(画面が遅ければ増やす)

FIELDS = ["患者ID", "基本情報", "病名", "処方", "診察記録"]

# ---- ここを実機に合わせて書き換える ---------------------------------
# 手順は ("click",x,y) ("keys","ctrl+a") ("copy",項目名) ("paste",項目名)
# ("wait",秒) の並び。座標は calibrate で測る。下は例で、そのままでは動かない。
EXTRACT_STEPS = [
    ("click", 100, 100),          # 患者ID入力欄
    ("paste", "患者ID"),
    ("keys", "enter"),
    ("wait", 2),
    ("click", 300, 200), ("keys", "ctrl+a"), ("copy", "基本情報"),
    ("click", 300, 400), ("keys", "ctrl+a"), ("copy", "病名"),
    ("click", 300, 600), ("keys", "ctrl+a"), ("copy", "処方"),
    ("click", 700, 400), ("keys", "ctrl+a"), ("copy", "診察記録"),
]
ENTER_STEPS = [
    ("click", 100, 100), ("paste", "患者ID"), ("keys", "enter"), ("wait", 2),
    ("click", 300, 200), ("paste", "基本情報"),
    ("click", 300, 400), ("paste", "病名"),
    ("click", 300, 600), ("paste", "処方"),
    ("click", 700, 400), ("paste", "診察記録"),
    ("keys", "ctrl+s"), ("wait", 1),     # 保存キーはクリアスに合わせる
]
# ----------------------------------------------------------------------

def run(steps, row):
    for s in steps:
        op = s[0]
        if op == "click":
            pyautogui.click(s[1], s[2])
        elif op == "keys":
            pyautogui.hotkey(*s[1].split("+"))
        elif op == "wait":
            time.sleep(s[1])
        elif op == "copy":
            pyperclip.copy("")
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.3)
            row[s[1]] = pyperclip.paste()
        elif op == "paste":
            pyperclip.copy(row.get(s[1], ""))   # 日本語はクリップボード経由
            pyautogui.hotkey("ctrl", "v")

def done_set(path):
    return set(open(path, encoding="utf-8").read().split()) if os.path.exists(path) else set()

def main():
    mode = sys.argv[1]
    if mode == "calibrate":                    # マウス位置を表示。Ctrl+Cで終了
        while True:
            print(pyautogui.position(), end="\r"); time.sleep(0.2)
    src, dst = sys.argv[2], (sys.argv[3] if mode == "extract" else None)
    prog = f"progress_{mode}.txt"
    done = done_set(prog)
    time.sleep(5)                               # 開始前にアプリ画面を前面に出す猶予
    if mode == "extract":
        ids = [r[0] for r in csv.reader(open(src, encoding="utf-8-sig")) if r]
        new = not os.path.exists(dst)
        with open(dst, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, FIELDS)
            if new: w.writeheader()
            for pid in ids:
                if pid in done: continue
                row = {"患者ID": pid}
                run(EXTRACT_STEPS, row)
                w.writerow(row); f.flush()
                open(prog, "a", encoding="utf-8").write(pid + "\n")
                print("done", pid)
    else:
        for row in csv.DictReader(open(src, encoding="utf-8-sig")):
            if row["患者ID"] in done: continue
            run(ENTER_STEPS, row)
            open(prog, "a", encoding="utf-8").write(row["患者ID"] + "\n")
            print("done", row["患者ID"])

if __name__ == "__main__":
    main()
