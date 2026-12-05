import time

from step1_blackbox import generate_random_string, target
from step4_greybox import greybox_fuzz


# 比較用に結果dictを返すBlackboxファザー
def run_blackbox(max_trials: int = 100_000) -> dict:
    start_time = time.perf_counter()
    for trial in range(1, max_trials + 1):
        s = generate_random_string()
        try:
            target(s)
        except ValueError:
            return {
                "found": True,
                "trials": trial,
                "elapsed": time.perf_counter() - start_time,
                "input": s,
            }
    return {
        "found": False,
        "trials": max_trials,
        "elapsed": time.perf_counter() - start_time,
        "input": None,
    }


def benchmark(name: str, runner, runs: int = 5, max_trials: int = 100_000) -> None:
    print(f"=== {name} ({runs}回実行 / 上限 {max_trials:,}回) ===")
    success_count = 0
    total_trials = 0
    total_elapsed = 0.0

    for i in range(1, runs + 1):
        res = runner(max_trials)
        status = f"発見! 入力={res['input']!r}" if res["found"] else "未発見"
        print(
            f"  Run {i}: {status:24} | 試行={res['trials']:7,}回 | 時間={res['elapsed']:.3f}秒"
        )
        if res["found"]:
            success_count += 1
        total_trials += res["trials"]
        total_elapsed += res["elapsed"]

    avg_trials = total_trials / runs
    avg_elapsed = total_elapsed / runs
    print(
        f"  -> 成功率: {success_count}/{runs} | "
        f"平均試行回数: {avg_trials:,.1f}回 | 平均時間: {avg_elapsed:.3f}秒\n"
    )


if __name__ == "__main__":
    MAX_TRIALS = 100_000
    RUNS = 5

    benchmark("Blackbox (完全ランダム)", run_blackbox, runs=RUNS, max_trials=MAX_TRIALS)
    benchmark(
        "Greybox (カバレッジ誘導)",
        lambda n: greybox_fuzz(max_trials=n, verbose=False),
        runs=RUNS,
        max_trials=MAX_TRIALS,
    )
