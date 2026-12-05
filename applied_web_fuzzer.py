import os
import random
import string
import sys
import time
from pathlib import Path

BASE_DIR = "/var/www/public"
PRINTABLE_CHARS = string.printable[:95]
INITIAL_SEEDS = ["report.txt", "docs/readme.txt"]
PATH_TOKENS = ["../", "..", "/", ".txt"]


# 1. 検証用ターゲット関数（不完全なサニタイズを持つダウンロードパス解決）
def resolve_download_path(user_input: str) -> str | None:
    if not user_input or user_input.startswith("/"):
        return None
    if not user_input.endswith(".txt"):
        return None
    sanitized = user_input
    if "../" in sanitized:
        sanitized = sanitized.replace("../", "")
    return os.path.join(BASE_DIR, sanitized)


# 2. セキュリティ・オラクル（公開ディレクトリ外を指していれば脆弱性あり）
def is_path_traversal(resolved_path: str, base_dir: str = BASE_DIR) -> bool:
    base = Path(base_dir).resolve()
    target = Path(resolved_path).resolve()
    return not target.is_relative_to(base)


# 3. 簡易辞書付きミューテーター（1〜3回の変異を重ねて適用）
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
        return s[:pos] + random.choice(PATH_TOKENS) + s[pos:]
    pos = random.randint(0, len(s))
    return s[:pos] + random.choice(PRINTABLE_CHARS) + s[pos:]


def mutate(s: str) -> str:
    for _ in range(random.randint(1, 3)):
        s = mutate_once(s)
    return s


# 4. 戻り値も返すカバレッジ計測器
def run_with_coverage(func, arg: str) -> tuple[set[int], Exception | None, str | None]:
    covered: set[int] = set()
    target_name = func.__name__

    def trace_lines(frame, event, _arg):
        if event == "line" and frame.f_code.co_name == target_name:
            covered.add(frame.f_lineno)
        return trace_lines

    error = None
    result = None
    sys.settrace(trace_lines)
    try:
        result = func(arg)
    except Exception as e:
        error = e
    finally:
        sys.settrace(None)
    return covered, error, result


# 5. Web脆弱性検知用 Greybox ファザー
def greybox_fuzz(max_trials: int = 100_000) -> None:
    corpus = list(INITIAL_SEEDS)
    seen_lines: set[int] = set()
    start = time.perf_counter()

    for seed in corpus:
        covered, _, _ = run_with_coverage(resolve_download_path, seed)
        seen_lines.update(covered)

    for trial in range(1, max_trials + 1):
        candidate = mutate(random.choice(corpus))
        covered, error, result = run_with_coverage(resolve_download_path, candidate)

        if error is not None:
            elapsed = time.perf_counter() - start
            print(f"[Crash!] {trial}回目 ({elapsed:.3f}秒) 入力={candidate!r} エラー={error}")
            return

        if result is not None and is_path_traversal(result, BASE_DIR):
            elapsed = time.perf_counter() - start
            normalized = Path(result).resolve()
            print(
                f"[Vulnerability!] {trial}回目 ({elapsed:.3f}秒) "
                f"入力={candidate!r} -> 解決後パス={normalized}"
            )
            return

        new_lines = covered - seen_lines
        if new_lines:
            seen_lines.update(new_lines)
            corpus.append(candidate)
            print(f"[新カバレッジ] {trial:5}回目: 行={sorted(new_lines)} シード追加={candidate!r}")

    print(f"[終了] {max_trials}回で脆弱性未発見 ({time.perf_counter() - start:.3f}秒)")


if __name__ == "__main__":
    greybox_fuzz()
