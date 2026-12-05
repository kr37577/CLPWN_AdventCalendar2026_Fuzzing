import sys
from typing import Callable

from step1_blackbox import target


# ターゲット関数を実行し、「通過した行番号の集合」と「発生した例外（なければNone）」を返す
def run_with_coverage(
    func: Callable[[str], None], arg: str
) -> tuple[set[int], Exception | None]:
    covered_lines: set[int] = set()
    target_name = func.__name__

    # Pythonが1行実行するたびに自動で呼ばれるコールバック関数
    def trace_lines(frame, event, _arg):
        # 対象関数の中で「行が実行された瞬間("line")」だけ記録する
        if event == "line" and frame.f_code.co_name == target_name:
            covered_lines.add(frame.f_lineno)
        # 次の行も続けて監視するために、自分自身を返すのが sys.settrace のルール
        return trace_lines

    error: Exception | None = None
    # トレース開始
    sys.settrace(trace_lines)
    try:
        func(arg)
    except Exception as e:
        error = e
    finally:
        # 例外が起きても必ずトレースを解除する（解除しないと後続処理が遅くなる）
        sys.settrace(None)

    return covered_lines, error


if __name__ == "__main__":
    # 1文字ずつ正解に近づけたとき、通過する行番号が増えていくことを確認する
    test_inputs = ["", "x", "c", "cl", "clp", "clpw", "clpwn"]

    print(f"対象関数: {target.__name__} (step1_blackbox.py)")
    for s in test_inputs:
        lines, err = run_with_coverage(target, s)
        print(f"  入力={s!r:7} -> 通過した行={sorted(lines)} / 例外={err!r}")
