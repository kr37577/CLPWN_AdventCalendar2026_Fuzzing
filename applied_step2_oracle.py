from pathlib import Path

from applied_step1_target import BASE_DIR, resolve_download_path


# セキュリティ・オラクル：
# 返されたパスが公開ディレクトリ(base_dir)の外を指していれば True（脆弱性あり）を返す
def is_path_traversal(resolved_path: str, base_dir: str = BASE_DIR) -> bool:
    # 1. ".." や余分な "/" を解釈して、実際の絶対パスに正規化する
    base = Path(base_dir).resolve()
    target = Path(resolved_path).resolve()

    # 2. target が base の配下に収まっているかを判定する（Python 3.9+）
    # 配下に「収まっていなければ」パストラバーサル発生！
    return not target.is_relative_to(base)


if __name__ == "__main__":
    test_inputs = [
        "report.txt",
        "docs/readme.txt",
        "../secret.txt",
        "....//secret.txt",
        "docs/../../secret.txt",
        "....//public_other/leak.txt",
    ]

    print(f"許可ディレクトリ: {Path(BASE_DIR).resolve()}\n")
    for inp in test_inputs:
        raw_path = resolve_download_path(inp)
        if raw_path is None:
            print(f"  入力={inp!r:28} -> 拒否 (None)")
            continue

        normalized = Path(raw_path).resolve()
        vulnerable = is_path_traversal(raw_path, BASE_DIR)
        mark = "[脆弱性あり!]" if vulnerable else "[安全]      "
        print(
            f"  {mark} 入力={inp!r:28} -> 正規化後={str(normalized)}"
        )
