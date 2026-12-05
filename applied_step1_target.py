import os

# 公開を許可するベースディレクトリ
BASE_DIR = "/var/www/public"


# 検証用のターゲット関数（WebアプリのファイルダウンロードAPIを想定）
# 段階的なバリデーションの奥に「1回だけの replace」という不完全なサニタイズがある
def resolve_download_path(user_input: str) -> str | None:
    # 1. 空文字や先頭が "/" の絶対パスは拒否する
    if not user_input or user_input.startswith("/"):
        return None

    # 2. 拡張子が ".txt" のファイルだけ許可する
    if not user_input.endswith(".txt"):
        return None

    # 3. 不完全なサニタイズ："../" が含まれていたら1回だけ空文字に置換する
    sanitized = user_input
    if "../" in sanitized:
        sanitized = sanitized.replace("../", "")

    # 4. ベースディレクトリと結合してパスを返す（例外は発生しない！）
    return os.path.join(BASE_DIR, sanitized)


if __name__ == "__main__":
    test_cases = [
        ("正常な入力", "report.txt"),
        ("サブディレクトリ", "docs/readme.txt"),
        ("空文字（拒否）", ""),
        ("絶対パス（拒否）", "/etc/passwd.txt"),
        ("許可外の拡張子（拒否）", "image.png"),
        ("単純な ../（除去される）", "../secret.txt"),
        ("二重の ....//（すり抜ける！）", "....//secret.txt"),
    ]

    print(f"BASE_DIR = {BASE_DIR}\n")
    for label, inp in test_cases:
        result = resolve_download_path(inp)
        print(f"  [{label}] 入力={inp!r:20} -> 戻り値={result!r}")
