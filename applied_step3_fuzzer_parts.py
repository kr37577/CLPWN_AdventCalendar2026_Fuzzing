import random
import string
import sys
from typing import Any, Callable

from applied_step1_target import resolve_download_path

PRINTABLE_CHARS = string.printable[:95]

# ① 初期シード（正常な入力例からスタートする）
INITIAL_SEEDS = ["report.txt", "docs/readme.txt"]

# ② 簡易辞書（Webのパス操作でよく使われるトークン）
PATH_TOKENS = ["../", "..", "/", ".txt"]


# ③ 簡易辞書付きミューテーター（1〜3回の変異を重ねて適用）
# 既存の delete / insert / replace に加えて、辞書トークンを挿入する insert_token を追加
def mutate_once(s: str) -> str:
    op = random.choice(["delete", "insert", "replace", "insert_token"])

    if op == "delete" and s:
        pos = random.randint(0, len(s) - 1)
        return s[:pos] + s[pos + 1 :]
    if op == "replace" and s:
        pos = random.randint(0, len(s) - 1)
        return s[:pos] + random.choice(PRINTABLE_CHARS) + s[pos + 1 :]
    if op == "insert_token":
        pos = random.randint(0, len(s))
        token = random.choice(PATH_TOKENS)
        return s[:pos] + token + s[pos:]

    # 1文字挿入（空文字で delete / replace が選ばれた場合のフォールバックも兼ねる）
    pos = random.randint(0, len(s))
    return s[:pos] + random.choice(PRINTABLE_CHARS) + s[pos:]


# 1回の試行で変異を1〜3回重ねる（複数ステップ先の入力にも到達できるようにする）
def mutate(s: str) -> str:
    for _ in range(random.randint(1, 3)):
        s = mutate_once(s)
    return s


# ④ 戻り値も返すカバレッジ計測器
# 前回の (covered, error) に加えて、関数の戻り値 result も返すように拡張
def run_with_coverage(
    func: Callable[[str], Any], arg: str
) -> tuple[set[int], Exception | None, Any]:
    covered: set[int] = set()
    target_name = func.__name__

    def trace_lines(frame, event, _arg):
        if event == "line" and frame.f_code.co_name == target_name:
            covered.add(frame.f_lineno)
        return trace_lines

    error: Exception | None = None
    result: Any = None
    sys.settrace(trace_lines)
    try:
        result = func(arg)
    except Exception as e:
        error = e
    finally:
        sys.settrace(None)
    return covered, error, result


if __name__ == "__main__":
    print("--- 1. 簡易辞書付き mutate() の動作確認 ---")
    seed = INITIAL_SEEDS[0]
    for i in range(1, 8):
        print(f"  {i}回目: {seed!r} -> {mutate(seed)!r}")

    print("\n--- 2. 戻り値付き run_with_coverage() の動作確認 ---")
    for inp in ["", "image.png", "report.txt", "../secret.txt", "....//secret.txt"]:
        lines, err, res = run_with_coverage(resolve_download_path, inp)
        print(
            f"  入力={inp!r:18} -> 行={sorted(lines)} / 例外={err!r} / 戻り値={res!r}"
        )
