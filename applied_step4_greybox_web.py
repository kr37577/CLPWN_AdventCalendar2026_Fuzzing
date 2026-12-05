import random
import time
from pathlib import Path

from applied_step1_target import BASE_DIR, resolve_download_path
from applied_step2_oracle import is_path_traversal
from applied_step3_fuzzer_parts import INITIAL_SEEDS, mutate, run_with_coverage


# Web脆弱性（パストラバーサル）を検知するGreyboxファザー
def greybox_fuzz_web(max_trials: int = 100_000, verbose: bool = True) -> dict:
    # 初期シードをコピーしてコーパスを作成
    corpus = list(INITIAL_SEEDS)
    seen_lines: set[int] = set()
    start = time.perf_counter()

    # まず初期シードのカバレッジを登録しておく（ベースライン）
    for seed in corpus:
        covered, _, _ = run_with_coverage(resolve_download_path, seed)
        seen_lines.update(covered)

    for trial in range(1, max_trials + 1):
        # 1. コーパスからシードを選んで変異させる
        candidate = mutate(random.choice(corpus))

        # 2. カバレッジ計測しながらターゲット関数を実行し、戻り値も受け取る
        covered, error, result = run_with_coverage(resolve_download_path, candidate)

        # 3. 想定外の例外（クラッシュ）チェック
        if error is not None:
            elapsed = time.perf_counter() - start
            if verbose:
                print(f"[Crash!] {trial}回目 ({elapsed:.3f}秒) 入力={candidate!r} エラー={error}")
            return {
                "found": True,
                "kind": "crash",
                "trials": trial,
                "elapsed": elapsed,
                "input": candidate,
                "resolved": None,
            }

        # 4. セキュリティ・オラクル判定（例外が出なくても脆弱性なら検知！）
        if result is not None and is_path_traversal(result, BASE_DIR):
            elapsed = time.perf_counter() - start
            normalized = str(Path(result).resolve())
            if verbose:
                print(
                    f"[Vulnerability!] {trial}回目 ({elapsed:.3f}秒) "
                    f"入力={candidate!r} -> 解決後パス={normalized}"
                )
            return {
                "found": True,
                "kind": "path_traversal",
                "trials": trial,
                "elapsed": elapsed,
                "input": candidate,
                "resolved": normalized,
            }

        # 5. 新しい行を通過したらコーパスに追加
        new_lines = covered - seen_lines
        if new_lines:
            seen_lines.update(new_lines)
            corpus.append(candidate)
            if verbose:
                print(
                    f"[新カバレッジ] {trial:5}回目: 行={sorted(new_lines)} "
                    f"シード追加={candidate!r} (コーパス数={len(corpus)})"
                )

    elapsed = time.perf_counter() - start
    if verbose:
        print(f"[終了] {max_trials}回で脆弱性未発見 ({elapsed:.3f}秒)")
    return {
        "found": False,
        "kind": None,
        "trials": max_trials,
        "elapsed": elapsed,
        "input": None,
        "resolved": None,
    }


if __name__ == "__main__":
    print("=== 1. 詳細ログ付きで1回実行 ===")
    greybox_fuzz_web(max_trials=100_000, verbose=True)

    print("\n=== 2. 再現性テスト（上限 100,000回 × 5回実行） ===")
    runs = 5
    success = 0
    total_trials = 0
    total_elapsed = 0.0

    for i in range(1, runs + 1):
        res = greybox_fuzz_web(max_trials=100_000, verbose=False)
        if res["found"]:
            success += 1
            print(
                f"  Run {i}: 発見! 入力={res['input']!r:24} "
                f"-> {res['resolved']} "
                f"| 試行={res['trials']:6,}回 | 時間={res['elapsed']:.3f}秒"
            )
        else:
            print(f"  Run {i}: 未発見 | 試行={res['trials']:6,}回 | 時間={res['elapsed']:.3f}秒")
        total_trials += res["trials"]
        total_elapsed += res["elapsed"]

    print(
        f"  -> 成功率: {success}/{runs} | "
        f"平均試行回数: {total_trials / runs:,.1f}回 | "
        f"平均時間: {total_elapsed / runs:.3f}秒"
    )
