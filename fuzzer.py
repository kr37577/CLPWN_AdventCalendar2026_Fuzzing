import random
import string
import sys
import time

PRINTABLE_CHARS = string.printable[:95]


# ① 検証用ターゲット関数
def target(s: str) -> None:
    if len(s) > 0 and s[0] == "c":
        if len(s) > 1 and s[1] == "l":
            if len(s) > 2 and s[2] == "p":
                if len(s) > 3 and s[3] == "w":
                    if len(s) > 4 and s[4] == "n":
                        raise ValueError("Crash found!")


# ② ミューテーター（削除・挿入・置換のいずれかをランダム適用）
def mutate(s: str) -> str:
    op = random.choice(["delete", "insert", "replace"])
    if op == "delete" and s:
        pos = random.randint(0, len(s) - 1)
        return s[:pos] + s[pos + 1 :]
    if op == "replace" and s:
        pos = random.randint(0, len(s) - 1)
        return s[:pos] + random.choice(PRINTABLE_CHARS) + s[pos + 1 :]
    # 挿入（空文字で delete/replace が選ばれた場合のフォールバックも兼ねる）
    pos = random.randint(0, len(s))
    return s[:pos] + random.choice(PRINTABLE_CHARS) + s[pos:]


# ③ カバレッジ計測器（sys.settrace でターゲット関数内の通過行番号を記録）
def run_with_coverage(func, arg: str) -> tuple[set[int], Exception | None]:
    covered: set[int] = set()
    target_name = func.__name__

    def trace_lines(frame, event, _arg):
        if event == "line" and frame.f_code.co_name == target_name:
            covered.add(frame.f_lineno)
        return trace_lines

    error = None
    sys.settrace(trace_lines)
    try:
        func(arg)
    except Exception as e:
        error = e
    finally:
        sys.settrace(None)
    return covered, error


# ④ Greyboxファジングループ（コーパス管理）
def greybox_fuzz(max_trials: int = 100_000) -> None:
    corpus = [""]
    seen_lines: set[int] = set()
    start = time.perf_counter()

    for trial in range(1, max_trials + 1):
        candidate = mutate(random.choice(corpus))
        covered, error = run_with_coverage(target, candidate)

        if error is not None:
            elapsed = time.perf_counter() - start
            print(f"[Crash!] {trial}回目 ({elapsed:.3f}秒) 入力={candidate!r} エラー={error}")
            return

        new_lines = covered - seen_lines
        if new_lines:
            seen_lines.update(new_lines)
            corpus.append(candidate)
            print(f"[新カバレッジ] {trial:5}回目: 行={sorted(new_lines)} シード追加={candidate!r}")

    print(f"[終了] {max_trials}回でクラッシュ未発見 ({time.perf_counter() - start:.3f}秒)")


if __name__ == "__main__":
    greybox_fuzz()
