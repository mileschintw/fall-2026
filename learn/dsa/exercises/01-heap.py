"""DSA 期末練習 01：Heap（min-heap，heap 就是一個 Python list）

跑法：python learn/dsa/exercises/01-heap.py
做法：
  1. 程式題：把每個 `raise NotImplementedError` 換成你的程式。建議先在紙上寫，再打進來跑。
  2. 紙上題：把答案填進 P1、P2 這些變數（None = 還沒做），不要跑程式算，要用手 trace。
  3. 解釋題：用中文寫在 EXPLAIN 的字串裡，寫完跟 Claude 說「改 01」。
全部 ✓ 就是可以上考場的程度。想重來：git checkout learn/dsa/exercises/01-heap.py
對照：衝刺頁「必背 code」、cheat sheet p3–p5、12/7 複習課 [01:14:03]–[01:39:01]。
"""
import heapq

# ============================================================
# 程式題（只改這一段）
# ============================================================

def bubble_up(a, i):
    """index i 的值往上走：比 parent 小就交換，直到 parent <= 它，或到了 root。
    原地修改 a，不回傳。parent 是 (i - 1) // 2。"""
    raise NotImplementedError


def bubble_down(a, i):
    """index i 的值往下走：跟「比較小的 child」交換，直到沒有 child 比它小。
    原地修改 a，不回傳。children 是 2i + 1、2i + 2，要先確認 index 在 list 範圍內。"""
    raise NotImplementedError


def heap_insert(a, x):
    """把 x 放進 heap a。O(log n)。"""
    raise NotImplementedError


def heap_remove_min(a):
    """拿掉並回傳最小值。heap 是空的就 raise IndexError。O(log n)。
    注意只剩一個元素的情況。"""
    raise NotImplementedError


def build_heap(a):
    """把任意 list a 原地變成 min-heap，O(n)。"""
    raise NotImplementedError


def is_min_heap(a):
    """a 是 min-heap 就回傳 None。
    不是的話，回傳第一個違規的 (parent_index, child_index)，child index 由小到大檢查。
    例：is_min_heap([2, 4, 3, 8, 5, 1]) == (2, 5)"""
    raise NotImplementedError


def top_k(values, k):
    """用一個「最多 k 個值的 min-heap」找出 values 的前 k 大，由小到大回傳。
    可以用 heapq（heappush、heapreplace）。O(n log k)。"""
    raise NotImplementedError


# ============================================================
# 紙上題：手 trace，把答案填進來（list 用 Python 的寫法）
# ============================================================

# P1. [2, 4, 3, 8, 5, 1] 不是 min-heap。哪一對 (parent_index, child_index) 違規？
P1 = None

# P2. 把 1 insert 到 [2, 4, 3, 8, 5, 6]。依序寫：append 之後的 list，然後每一次 swap 之後的 list。
#     格式：[[append 後], [第 1 次 swap 後], [第 2 次 swap 後], ...]
P2 = None

# P3. 從 [1, 4, 2, 8, 5, 6, 3] remove min。
#     P3_RETURN：回傳值。
#     P3：依序寫「最後一個移到 root 之後」的 list，然後每一次 swap 之後的 list。
P3_RETURN = None
P3 = None

# P4. 用 build heap 把 [9, 7, 5, 3, 1, 8] 變成 heap。
#     P4_START：從哪個 index 開始 bubble down？
#     P4：每個 index bubble down 完之後的 list，依序寫（從 P4_START 倒著到 0）。
P4_START = None
P4 = None

# P5. 用大小 3 的 min-heap 找 4, 9, 2, 7, 5, 8, 1 的前 3 大。
#     寫出處理完每一個值之後的 heap list（照 heapq 的規則：不滿 k 就 heappush，比 root 大就 heapreplace）。
P5 = None

# P6. 成本，填字串，例如 "O(log n)"。
P6_PEEK = None          # 看最小值
P6_INSERT = None
P6_REMOVE_MIN = None
P6_BUILD_HEAP = None
P6_HEAPSORT = None
P6_N_INSERTS = None     # 一個一個 insert n 個值建 heap（最壞）

# ============================================================
# 解釋題：用中文寫，寫完跟 Claude 說「改 01」
# ============================================================
EXPLAIN = {
    "build heap 為什麼是 O(n)，不是 O(n log n)？一兩句話。": "",
    "build heap 為什麼要從尾巴往回做 bubble down？從 index 0 往後做 bubble down 會怎樣？": "",
    "bubble down 為什麼要跟比較小的 child 換？跟比較大的換會怎樣？": "",
    "priority queue 和 heap 是同一個東西嗎？": "",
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


class _Todo(Exception):
    pass


def _eq(got, want, what=""):
    assert got == want, f"{what}\n      你的：{got}\n      正確：{want}"


def _ans(v):
    if v is None:
        raise _Todo
    return v


def _bigo(s):
    s = str(s).lower().replace(" ", "").replace("²", "^2").replace("logn", "log(n)").replace("lgn", "log(n)")
    return s.replace("log(n)", "logn")


def _valid(a):
    for c in range(1, len(a)):
        if a[(c - 1) // 2] > a[c]:
            return False
    return True


def _t_insert_seq():
    a = []
    for x in [5, 3, 8, 1]:
        heap_insert(a, x)
    _eq(a, [1, 3, 8, 5], "依序 insert 5, 3, 8, 1（cheat sheet p7）")


def _t_insert_cs():
    a = [2, 4, 3, 8, 5, 6]
    heap_insert(a, 1)
    _eq(a, [1, 4, 2, 8, 5, 6, 3], "[2, 4, 3, 8, 5, 6] insert 1")


def _t_insert_no_swap():
    a = [2, 5, 3, 9, 6, 8, 4, 12, 10]
    heap_insert(a, 7)
    _eq(a, [2, 5, 3, 9, 6, 8, 4, 12, 10, 7], "insert 7：parent 6 ≤ 7，一次都不用換（11/16 講義）")


def _t_bubble_up_root():
    a = [1]
    bubble_up(a, 0)
    _eq(a, [1], "bubble_up 在 root：不能去找 index -1（Python 會讀到最後一個）")


def _t_remove_cs():
    a = [1, 4, 2, 8, 5, 6, 3]
    r = heap_remove_min(a)
    _eq(r, 1, "回傳值")
    _eq(a, [2, 4, 3, 8, 5, 6], "remove 後的 heap")


def _t_remove_one():
    a = [7]
    _eq(heap_remove_min(a), 7, "只剩一個元素時的回傳值")
    _eq(a, [], "只剩一個元素：remove 後 list 要是空的")


def _t_remove_empty():
    try:
        heap_remove_min([])
    except IndexError:
        return
    raise AssertionError("空 heap 要 raise IndexError")


def _t_off_by_one():
    a = [6, 8, 7, 9]
    heap_remove_min(a)
    _eq(a, [7, 8, 9], "[6, 8, 7, 9] remove min：9 到 root 後要跟 right child 7 換。"
        "如果你寫成 right < len(a) - 1，最後一個 child 永遠比不到（11/18 heapsort 的 bug）")


def _t_only_left():
    a = [5, 3]
    bubble_down(a, 0)
    _eq(a, [3, 5], "只有 left child 的 bubble_down")


def _t_build():
    a = [9, 7, 5, 3, 1, 8]
    build_heap(a)
    _eq(a, [1, 3, 5, 9, 7, 8], "build [9, 7, 5, 3, 1, 8]（cheat sheet Q4）")
    b = [9, 4, 7, 1, 8, 2, 6, 3, 5]
    build_heap(b)
    _eq(b, [1, 3, 2, 4, 8, 7, 6, 9, 5], "build [9, 4, 7, 1, 8, 2, 6, 3, 5]（11/16 講義）")
    for c in ([], [4]):
        d = list(c)
        build_heap(d)
        _eq(d, c, f"build {c}")


def _t_heapsort():
    rnd = random.Random(590)
    for _ in range(300):
        vals = [rnd.randint(0, 30) for _ in range(rnd.randint(0, 25))]
        a = list(vals)
        build_heap(a)
        assert _valid(a), f"build_heap({vals}) 得到 {a}，不是 min-heap"
        out = [heap_remove_min(a) for _ in range(len(vals))]
        assert out == sorted(vals), f"heapsort {vals}\n      你的：{out}\n      正確：{sorted(vals)}"
        h = []
        for v in vals:
            heap_insert(h, v)
            assert _valid(h), f"insert {v} 之後 {h} 不是 min-heap"


def _t_is_heap():
    _eq(is_min_heap([2, 4, 3, 8, 5, 1]), (2, 5), "[2, 4, 3, 8, 5, 1]")
    _eq(is_min_heap([1, 3, 2, 6, 4, 5]), None, "[1, 3, 2, 6, 4, 5] 是 heap")
    _eq(is_min_heap([1, 4, 2, 3, 5]), (1, 3), "[1, 4, 2, 3, 5]（Class 11 CYK）")
    _eq(is_min_heap([10, 20, 15, 30, 25, 12]), (2, 5), "[10, 20, 15, 30, 25, 12]（Class 11 CYK）")
    _eq(is_min_heap([]), None, "空的 list")


def _t_top_k():
    _eq(top_k([4, 9, 2, 7, 5, 8, 1], 3), [7, 8, 9], "cheat sheet Q5")
    _eq(top_k([3, 1], 5), [1, 3], "k 比資料多")
    _eq(top_k([5, 5, 1, 5], 2), [5, 5], "有重複值")


def _p(name, got, want):
    _check(name, lambda: _eq(_ans(got), want, name))


if __name__ == "__main__":
    print("程式題")
    _check("heap_insert：依序 insert", _t_insert_seq)
    _check("heap_insert：bubble up 到 root", _t_insert_cs)
    _check("heap_insert：不用換的情況", _t_insert_no_swap)
    _check("bubble_up：在 root 呼叫", _t_bubble_up_root)
    _check("heap_remove_min：cheat sheet Q3", _t_remove_cs)
    _check("heap_remove_min：只剩一個元素", _t_remove_one)
    _check("heap_remove_min：空 heap", _t_remove_empty)
    _check("bubble_down：最後一個 child（off-by-one）", _t_off_by_one)
    _check("bubble_down：只有 left child", _t_only_left)
    _check("build_heap", _t_build)
    _check("隨機 300 組：build + remove = 排序", _t_heapsort)
    _check("is_min_heap", _t_is_heap)
    _check("top_k", _t_top_k)
    print("紙上題")
    _p("P1 違規的 (parent, child)", P1, (2, 5))
    _p("P2 insert 1 的每一步", P2, [[2, 4, 3, 8, 5, 6, 1], [2, 4, 1, 8, 5, 6, 3], [1, 4, 2, 8, 5, 6, 3]])
    _p("P3 remove min 的回傳值", P3_RETURN, 1)
    _p("P3 remove min 的每一步", P3, [[3, 4, 2, 8, 5, 6], [2, 4, 3, 8, 5, 6]])
    _p("P4 從哪個 index 開始", P4_START, 2)
    _p("P4 build heap 的每一步", P4, [[9, 7, 5, 3, 1, 8], [9, 1, 5, 3, 7, 8], [1, 3, 5, 9, 7, 8]])
    _p("P5 top 3 每一步的 heap", P5, [[4], [4, 9], [2, 9, 4], [4, 9, 7], [5, 9, 7], [7, 9, 8], [7, 9, 8]])
    for name, got, want in [("P6 peek", P6_PEEK, "O(1)"), ("P6 insert", P6_INSERT, "O(log n)"),
                            ("P6 remove min", P6_REMOVE_MIN, "O(log n)"), ("P6 build heap", P6_BUILD_HEAP, "O(n)"),
                            ("P6 heapsort", P6_HEAPSORT, "O(n log n)"), ("P6 n 次 insert", P6_N_INSERTS, "O(n log n)")]:
        _check(name, lambda g=got, w=want, n=name: _eq(_bigo(_ans(g)), _bigo(w), f"{n}（正確：{w}）"))
    done = sum(1 for v in EXPLAIN.values() if v.strip())
    print(f"解釋題：寫了 {done} / {len(EXPLAIN)} 題" + ("，跟 Claude 說「改 01」" if done else ""))
    print(f"\n✓ {_R['ok']}　✗ {_R['bad']}　還沒做 {_R['todo']}")
