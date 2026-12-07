"""カルテ移行 (Tabキー移動方式)  Windows / Python 3.10+
  pip install pyautogui pyperclip
使い方:
  python migrate.py probe 20                 欄の順番を調べる(下記)
  python migrate.py extract patients.csv out.csv   PC-A(ウィーメックス)
  python migrate.py enter out.csv                  PC-B(クリアス)
中断: マウスを画面の左上隅へ動かすと即停止。再実行すると続きから再開。
エラーになった患者は errors_*.txt に記録して次へ進みます。
"""
import csv, sys, time, os
import pyautogui, pyperclip

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.6           # 古いPCは大きく(例 1.0)
FIELDS = ["患者ID", "基本情報", "病名", "処方", "診察記録"]

# ---- 実機に合わせて書き換える部分 -------------------------------------
# ("tab", 回数) ("shifttab", 回数) ("keys","ctrl+a") ("wait",秒)
# ("copy", 項目名)=ctrl+a→ctrl+c で項目に保存 / ("paste", 項目名)=貼り付け
# 下は例。probe で調べた順番に合わせて直す。
# 開始時はウィーメックスの「患者ID入力欄」にカーソルがある前提。
EXTRACT_STEPS = [
    ("paste", "患者ID"), ("keys", "enter"), ("wait", 3),
    ("tab", 2), ("copy", "基本情報"),
    ("tab", 1), ("copy", "病名"),
    ("tab", 1), ("copy", "処方"),
    ("tab", 1), ("copy", "診察記録"),
]
# 開始時はクリアスの「患者ID入力欄」にカーソルがある前提。
ENTER_STEPS = [
    ("paste", "患者ID"), ("keys", "enter"), ("wait", 3),
    ("tab", 2), ("paste", "基本情報"),
    ("tab", 1), ("paste", "病名"),
    ("tab", 1), ("paste", "処方"),
    ("tab", 1), ("paste", "診察記録"),
    ("keys", "ctrl+s"), ("wait", 2),
]
# 1人終わった後、次の患者のID欄に戻る操作(例: 画面を閉じる/Escなど)
RESET_STEPS = [("keys", "esc"), ("wait", 1)]
# ----------------------------------------------------------------------

def copy_field():
    for _ in range(3):                      # 空なら最大3回やり直す
        pyperclip.copy("")
        pyautogui.hotkey("ctrl", "a")
        pyautogui.hotkey("ctrl", "c")
        time.sleep(0.4)
        v = pyperclip.paste()
        if v: return v
        time.sleep(1)
    return ""                               # 本当に空欄の場合もある

def run(steps, row, strict):
    for s in steps:
        op = s[0]
        if op == "tab":
            pyautogui.press("tab", presses=s[1], interval=0.25)
        elif op == "shifttab":
            for _ in range(s[1]): pyautogui.hotkey("shift", "tab")
        elif op == "keys":
            pyautogui.hotkey(*s[1].split("+"))
        elif op == "wait":
            time.sleep(s[1])
        elif op == "copy":
            row[s[1]] = copy_field()
        elif op == "paste":
            pyperclip.copy(row.get(s[1], ""))   # 日本語はクリップボード経由
            pyautogui.hotkey("ctrl", "v")
    if strict and not row.get("基本情報"):
        raise RuntimeError("基本情報が空(画面が開かなかった可能性)")

def lines(path):
    return set(open(path, encoding="utf-8").read().split()) if os.path.exists(path) else set()

def log(path, text):
    with open(path, "a", encoding="utf-8") as f: f.write(text + "\n")

def probe(n):
    """今カーソルがある欄から Tab を1つずつ進め、各欄の中身を表示する。"""
    print("5秒後に開始。調べたい画面の最初の欄にカーソルを置いてください")
    time.sleep(5)
    for i in range(n):
        v = copy_field().replace("\n", " ")[:40]
        print(f"Tab {i}回目: {v!r}")
        pyautogui.press("tab"); time.sleep(0.4)

def main():
    mode = sys.argv[1]
    if mode == "probe":
        return probe(int(sys.argv[2]))
    src = sys.argv[2]
    prog, err = f"progress_{mode}.txt", f"errors_{mode}.txt"
    done = lines(prog)
    print("5秒後に開始。対象アプリの患者ID欄にカーソルを置いてください")
    time.sleep(5)
    if mode == "extract":
        ids = [r[0].strip() for r in csv.reader(open(src, encoding="utf-8-sig")) if r]
        dst = sys.argv[3]
        new = not os.path.exists(dst)
        with open(dst, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, FIELDS)
            if new: w.writeheader()
            for pid in ids:
                if pid in done: continue
                row = {"患者ID": pid}
                try:
                    run(EXTRACT_STEPS, row, True)
                    w.writerow(row); f.flush(); log(prog, pid); print("done", pid)
                except Exception as e:
                    log(err, f"{pid}\t{e}"); print("ERROR", pid, e)
                run(RESET_STEPS, row, False)
    else:
        for row in csv.DictReader(open(src, encoding="utf-8-sig")):
            pid = row["患者ID"]
            if pid in done: continue
            try:
                run(ENTER_STEPS, row, False); log(prog, pid); print("done", pid)
            except Exception as e:
                log(err, f"{pid}\t{e}"); print("ERROR", pid, e)
            run(RESET_STEPS, row, False)

if __name__ == "__main__":
    main()
