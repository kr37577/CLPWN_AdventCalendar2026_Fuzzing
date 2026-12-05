import random
import string
import time


# ① 検証用のターゲット関数
# "clpwn" で始まる文字列が渡されたときだけクラッシュ（例外発生）する
def target(s: str) -> None:
    if len(s) > 0 and s[0] == "c":
        if len(s) > 1 and s[1] == "l":
            if len(s) > 2 and s[2] == "p":
                if len(s) > 3 and s[3] == "w":
                    if len(s) > 4 and s[4] == "n":
                        raise ValueError("Crash found!")


# ランダムな文字列を1つ作る関数
def generate_random_string(max_length: int = 10) -> str:
    # 0文字〜max_length文字の長さをランダムに決める
    length = random.randint(0, max_length)
    # 印字可能なASCII文字（英数字・記号など95種類）からランダムに選ぶ
    chars = string.printable[:95]
    return "".join(random.choice(chars) for _ in range(length))


# ② Blackboxファザー（中身を見ずに完全ランダムな入力を投げ続ける）
def blackbox_fuzz(max_trials: int = 100_000) -> None:
    start_time = time.perf_counter()

    for trial in range(1, max_trials + 1):
        s = generate_random_string()
        try:
            target(s)
        except ValueError as e:
            elapsed = time.perf_counter() - start_time
            print(f"[Crash!] {trial}回目 ({elapsed:.3f}秒) 入力={s!r} エラー={e}")
            return

    elapsed = time.perf_counter() - start_time
    print(f"[終了] {max_trials}回試しましたがクラッシュは見つかりませんでした ({elapsed:.3f}秒)")


if __name__ == "__main__":
    blackbox_fuzz(max_trials=100_000)
