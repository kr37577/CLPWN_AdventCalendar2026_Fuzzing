import random
import string

# 変異に使う文字の候補（印字可能なASCII文字95種類）
PRINTABLE_CHARS = string.printable[:95]


# ① 1文字削除する
def delete_random_char(s: str) -> str:
    # 空文字列のときは削除できないのでそのまま返す（エッジケース対策）
    if not s:
        return s
    pos = random.randint(0, len(s) - 1)
    # pos番目の文字を除いて前後をつなぐ
    return s[:pos] + s[pos + 1 :]


# ② 1文字挿入する
def insert_random_char(s: str) -> str:
    # 先頭(0)〜末尾(len(s))のどこに挿入するか決める
    pos = random.randint(0, len(s))
    char = random.choice(PRINTABLE_CHARS)
    return s[:pos] + char + s[pos:]


# ③ 1文字置換する
def replace_random_char(s: str) -> str:
    # 空文字列のときは置換できないのでそのまま返す（エッジケース対策）
    if not s:
        return s
    pos = random.randint(0, len(s) - 1)
    char = random.choice(PRINTABLE_CHARS)
    return s[:pos] + char + s[pos + 1 :]


# 3つの変異からランダムに1つ選んで適用するラッパー関数
def mutate(s: str) -> str:
    mutators = [
        delete_random_char,
        insert_random_char,
        replace_random_char,
    ]
    chosen = random.choice(mutators)
    return chosen(s)


if __name__ == "__main__":
    print("--- 通常の文字列 'hello' に対する各変異 ---")
    print("削除:", repr(delete_random_char("hello")))
    print("挿入:", repr(insert_random_char("hello")))
    print("置換:", repr(replace_random_char("hello")))

    print("\n--- mutate() を5回試す ('clpw' から変異) ---")
    for i in range(1, 6):
        print(f"  {i}回目: 'clpw' -> {mutate('clpw')!r}")

    print("\n--- エッジケース確認（空文字 '' と 1文字 'a'） ---")
    for edge in ["", "a"]:
        # それぞれ100回呼んでもエラーが出ないことを確認
        results = [mutate(edge) for _ in range(100)]
        print(f"  入力={edge!r} -> 100回成功 (例: {results[:5]})")
