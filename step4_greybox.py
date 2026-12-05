import random
import time

from step1_blackbox import target
from step2_mutator import mutate
from step3_coverage import run_with_coverage


# Greyboxファザー（カバレッジを見ながら入力を進化させる）
def greybox_fuzz(max_trials: int = 100_000, verbose: bool = True) -> dict:
    # コーパス（有望な入力＝シードを溜めておくリスト）
    corpus: list[str] = [""]
    # これまでに見つけた（通過した）行番号の集合
    seen_lines: set[int] = set()

    start_time = time.perf_counter()

    for trial in range(1, max_trials + 1):
        # 1. コーパスからランダムに1つシードを選び、少し変異させる
        seed = random.choice(corpus)
        candidate = mutate(seed)

        # 2. カバレッジを計測しながらターゲット関数を実行する
        covered, error = run_with_coverage(target, candidate)

        # 3. クラッシュ（例外）が見つかったら終了！
        if error is not None:
            elapsed = time.perf_counter() - start_time
            if verbose:
                print(
                    f"[Crash!] {trial}回目 ({elapsed:.3f}秒) "
                    f"入力={candidate!r} エラー={error}"
                )
            return {
                "found": True,
                "trials": trial,
                "elapsed": elapsed,
                "input": candidate,
                "corpus": corpus,
            }

        # 4. まだ通ったことのない新しい行を通過したら、コーパスに追加する
        new_lines = covered - seen_lines
        if new_lines:
            seen_lines.update(new_lines)
            corpus.append(candidate)
            if verbose:
                print(
                    f"[新カバレッジ] {trial:5}回目: 新しい行={sorted(new_lines)} "
                    f"追加シード={candidate!r} (コーパス数={len(corpus)})"
                )

    elapsed = time.perf_counter() - start_time
    if verbose:
        print(f"[終了] {max_trials}回試しましたがクラッシュは見つかりませんでした ({elapsed:.3f}秒)")
    return {
        "found": False,
        "trials": max_trials,
        "elapsed": elapsed,
        "input": None,
        "corpus": corpus,
    }


if __name__ == "__main__":
    result = greybox_fuzz(max_trials=100_000)
    print("\n最終的なコーパス（進化の履歴）:", result["corpus"])
