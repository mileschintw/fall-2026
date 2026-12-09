"""DSA 期末練習 02：Hash table（separate chaining，課堂的 dict 風格）

跑法：python learn/dsa/exercises/02-hash.py
做法：跟 01 一樣。程式題換掉 `raise NotImplementedError`；紙上題填變數；解釋題寫完跟 Claude 說「改 02」。
linear probing 老師說不考（12/7 [01:06:13]），所以這裡只寫 chaining；open addressing 只留觀念題。
對照：衝刺頁「Hash table」、11/18、11/23 筆記、12/7 複習課 [00:41:02]–[01:11:04]。

hash table 的樣子（create_ht 已經寫好）：
    {'buckets': [[key, value] 的 list, ...],   # 每個 bucket 是一條 list，裡面放 [key, value]
     'size': 目前有幾個 key,
     'max_load': load factor 超過這個值就 resize}
"""

# ============================================================
# 程式題（只改這一段）
# ============================================================

def create_ht(m=5, max_load=1.0):
    """（寫好了）m 個空 bucket。注意每個 bucket 要是「不同的」空 list。"""
    return {'buckets': [[] for _ in range(m)], 'size': 0, 'max_load': max_load}


def bucket_index(ht, key):
    """（寫好了）key 該去哪個 bucket：hash(key) % bucket 數。"""
    return hash(key) % len(ht['buckets'])


def load_factor(ht):
    """α = key 的個數 / bucket 數。"""
    raise NotImplementedError


def ht_put(ht, key, value):
    """放進 (key, value)。
    key 已經在了：只換 value，size 不變。
    新的 key：在它的 bucket 後面 append [key, value]，size + 1；
    之後如果 load_factor(ht) > ht['max_load'] 就呼叫 ht_resize(ht)。"""
    raise NotImplementedError


def ht_get(ht, key):
    """回傳 key 的 value；找不到 raise KeyError(key)。"""
    raise NotImplementedError


def ht_contains(ht, key):
    """key 在不在表裡，True / False。"""
    raise NotImplementedError


def ht_delete(ht, key):
    """拿掉 key，回傳它的 value，size - 1；找不到 raise KeyError(key)。"""
    raise NotImplementedError


def ht_resize(ht):
    """bucket 數變成兩倍，每個 [key, value] 用「新的」bucket 數重算位置放進去。
    依序走舊的 bucket 0、1、2…，每個 bucket 裡由前到後。size 不變。"""
    raise NotImplementedError


# ============================================================
# 紙上題
# ============================================================

# H1. chaining，5 個 bucket，slot = key % 5，依序 insert 12, 7, 20, 3, 17, 25（不 resize）。
#     H1：每個 bucket 裡的 key（照放進去的順序），例如 [[...], [...], [...], [...], [...]]
#     H1_ALPHA：load factor（數字）
H1 = None
H1_ALPHA = None

# H2. 把 H1 的表 resize 成 10 個 bucket（照舊 bucket 0、1、2… 的順序重新放）。
#     H2：10 個 bucket 各有哪些 key；H2_LONGEST：最長的 chain 有幾個；H2_ALPHA：新的 load factor
H2 = None
H2_LONGEST = None
H2_ALPHA = None

# H3. 11/18 課堂：7 個 bucket，insert 42, 6, 15, 12, 84, 3。哪一對 key 撞在同一個 bucket？哪個 bucket？
#     H3 = (key1, key2, bucket)，key1 < key2
H3 = None

# H4. 11/23 課堂：5 個 bucket 放了 42, 84, 23, 11, 6, 14, 26, 68，α 是多少？resize 成 10 個之後 α 是多少？
H4_BEFORE = None
H4_AFTER = None

# H5. 下面的 hash function 各違反哪一個條件？填 "deterministic"、"fast" 或 "distributed"。
H5_CONSTANT_1 = None    # h(x) = 1
H5_RANDOM = None        # h(x) = random.random()

# H6. 課堂建議的 resize 門檻（12/7 [01:04:04]–[01:09:00]），填數字：
H6_OPEN_ADDRESSING = None   # open addressing 大約 α 到多少就 resize
H6_CHAINING = None          # chaining 大約 α 到多少就 resize

# H7. 成本，填字串。
H7_GET_AVG = None       # chaining 的 get，平均（用 O(1) 的說法）
H7_GET_WORST = None     # 全部 key 擠在同一個 bucket 的 get
H7_RESIZE = None        # 一次 resize
H7_PUT_AMORTIZED = None # put 攤平之後

# ============================================================
# 解釋題：寫完跟 Claude 說「改 02」
# ============================================================
EXPLAIN = {
    "hash table 為什麼平均是 O(1)？它跟 array 的關係是什麼？": "",
    "resize 為什麼不能把舊的 bucket 直接複製過去，每個 key 都要重算？": "",
    "為什麼 list 不能當 dict 的 key，tuple 可以？": "",
    "open addressing 刪除時為什麼要放 tombstone，不能直接清空那一格？": "",
    "chaining 和 open addressing 的 load factor 上限有什麼不同？為什麼？": "",
}


# ============================================================
# 測試（不用改）
# ============================================================
import random
import sys
import traceback

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

_R = {"ok": 0, "bad": 0, "todo": 0}


class _Todo(Exception):
    pass


def _check(name, fn):
    try:
        fn()
        print(f"  ✓ {name}")
        _R["ok"] += 1
    except NotImplementedError:
        print(f"  · {name}：還沒寫")
        _R["todo"] += 1
    except _Todo:
        print(f"  · {name}：還沒填")
        _R["todo"] += 1
    except AssertionError as e:
        print(f"  ✗ {name}\n      {e}")
        _R["bad"] += 1
    except Exception as e:
        line = traceback.extract_tb(e.__traceback__)[-1]
        print(f"  ✗ {name}\n      {type(e).__name__}: {e}（第 {line.lineno} 行：{line.line}）")
        _R["bad"] += 1


def _eq(got, want, what=""):
    assert got == want, f"{what}\n      你的：{got}\n      正確：{want}"


def _ans(v):
    if v is None:
        raise _Todo
    return v


def _bigo(s):
    return str(s).lower().replace(" ", "")


def _keys(ht):
    return [[p[0] for p in b] for b in ht['buckets']]


def _t_q7():
    ht = create_ht(5, max_load=100)
    for k in [12, 7, 20, 3, 17, 25]:
        ht_put(ht, k, str(k))
    _eq(_keys(ht), [[20, 25], [], [12, 7, 17], [3], []], "cheat sheet Q7 的 buckets")
    _eq(ht['size'], 6, "size")
    _eq(round(load_factor(ht), 2), 1.2, "load factor")


def _t_resize():
    ht = create_ht(5, max_load=100)
    for k in [12, 7, 20, 3, 17, 25]:
        ht_put(ht, k, str(k))
    ht_resize(ht)
    _eq(_keys(ht), [[20], [], [12], [3], [], [25], [], [7, 17], [], []], "resize 成 10 個 bucket 之後（cheat sheet Q8）")
    _eq(ht['size'], 6, "resize 後 size 不變")
    _eq(ht_get(ht, 17), "17", "resize 後還找得到 17")


def _t_replace():
    ht = create_ht()
    ht_put(ht, "apple", 1)
    ht_put(ht, "apple", 2)
    _eq(ht_get(ht, "apple"), 2, "同一個 key put 兩次，value 要換掉")
    _eq(ht['size'], 1, "同一個 key put 兩次，size 還是 1")


def _t_missing():
    ht = create_ht()
    ht_put(ht, 3, "c")
    try:
        ht_get(ht, 8)
    except KeyError:
        pass
    else:
        raise AssertionError("ht_get 找不到要 raise KeyError")
    _eq(ht_contains(ht, 3), True, "contains 3")
    _eq(ht_contains(ht, 8), False, "contains 8（8 % 5 = 3，跟 3 同一個 bucket，但 key 不一樣）")


def _t_delete():
    ht = create_ht(5, max_load=100)
    for k in [42, 84, 23, 11, 6]:
        ht_put(ht, k, k * 10)
    _eq(ht_delete(ht, 11), 110, "delete 回傳 value")
    _eq(ht['size'], 4, "delete 後 size")
    _eq(ht_contains(ht, 11), False, "delete 後 11 不在了")
    _eq(ht_get(ht, 6), 60, "同 bucket 的 6 還在")
    try:
        ht_delete(ht, 11)
    except KeyError:
        return
    raise AssertionError("刪不存在的 key 要 raise KeyError")


def _t_auto_resize():
    ht = create_ht(5, max_load=1.0)
    for k in range(5):
        ht_put(ht, k, k)
    _eq(len(ht['buckets']), 5, "5 個 key、5 個 bucket：α = 1 還沒超過 1，不 resize")
    ht_put(ht, 5, 5)
    _eq(len(ht['buckets']), 10, "第 6 個 key：α = 1.2 > 1，要自動 resize 成 10")


def _t_many():
    rnd = random.Random(590)
    ht = create_ht(3, max_load=3)
    ref = {}
    for i in range(2000):
        k = rnd.choice([rnd.randint(0, 500), f"k{rnd.randint(0, 300)}", (rnd.randint(0, 9), rnd.randint(0, 9))])
        if rnd.random() < 0.2 and ref:
            d = rnd.choice(list(ref))
            _eq(ht_delete(ht, d), ref.pop(d), f"delete {d!r}")
        else:
            ht_put(ht, k, i)
            ref[k] = i
        assert load_factor(ht) <= 3, f"α = {load_factor(ht)} 超過 max_load 3，resize 沒有被觸發"
    _eq(ht['size'], len(ref), "隨機操作後的 size")
    for k, v in ref.items():
        _eq(ht_get(ht, k), v, f"get {k!r}")


def _t_unhashable():
    ht = create_ht()
    try:
        ht_put(ht, [1, 2], "x")
    except TypeError:
        return
    raise AssertionError("list 當 key 應該 TypeError（hash([1, 2]) 本身就會丟）")


def _p(name, got, want):
    _check(name, lambda: _eq(_ans(got), want, name))


def _pn(name, got, want):
    _check(name, lambda: _eq(round(float(_ans(got)), 2), want, name))


if __name__ == "__main__":
    print("程式題")
    _check("put + load factor：cheat sheet Q7", _t_q7)
    _check("resize：cheat sheet Q8", _t_resize)
    _check("同一個 key 再 put：取代", _t_replace)
    _check("get 找不到：KeyError；contains", _t_missing)
    _check("delete", _t_delete)
    _check("α 超過 max_load 自動 resize", _t_auto_resize)
    _check("隨機 2000 次 put / delete / get", _t_many)
    _check("list 不能當 key", _t_unhashable)
    print("紙上題")
    _p("H1 buckets", H1, [[20, 25], [], [12, 7, 17], [3], []])
    _pn("H1 α", H1_ALPHA, 1.2)
    _p("H2 resize 後的 buckets", H2, [[20], [], [12], [3], [], [25], [], [7, 17], [], []])
    _p("H2 最長 chain", H2_LONGEST, 2)
    _pn("H2 α", H2_ALPHA, 0.6)
    _p("H3 撞在一起的兩個 key 和 bucket", H3, (42, 84, 0))
    _pn("H4 resize 前 α", H4_BEFORE, 1.6)
    _pn("H4 resize 後 α", H4_AFTER, 0.8)
    _p("H5 h(x) = 1", H5_CONSTANT_1, "distributed")
    _p("H5 h(x) = random", H5_RANDOM, "deterministic")
    _pn("H6 open addressing 門檻", H6_OPEN_ADDRESSING, 0.75)
    _pn("H6 chaining 門檻", H6_CHAINING, 3)
    for name, got, want in [("H7 get 平均", H7_GET_AVG, "O(1)"), ("H7 get 最壞", H7_GET_WORST, "O(n)"),
                            ("H7 一次 resize", H7_RESIZE, "O(n)"), ("H7 put 攤平", H7_PUT_AMORTIZED, "O(1)")]:
        _check(name, lambda g=got, w=want, n=name: _eq(_bigo(_ans(g)), _bigo(w), f"{n}（正確：{w}）"))
    done = sum(1 for v in EXPLAIN.values() if v.strip())
    print(f"解釋題：寫了 {done} / {len(EXPLAIN)} 題" + ("，跟 Claude 說「改 02」" if done else ""))
    print(f"\n✓ {_R['ok']}　✗ {_R['bad']}　還沒做 {_R['todo']}")
