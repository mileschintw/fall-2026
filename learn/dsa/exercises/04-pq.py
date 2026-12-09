"""DSA 期末練習 04：A6 的 updatable priority queue（position dict）

跑法：python learn/dsa/exercises/04-pq.py
做法：跟 01 一樣。程式題換掉 `raise NotImplementedError`；紙上題填變數；解釋題寫完跟 Claude 說「改 04」。
期末比較可能考「trace + 說明 position dict」，程式不一定要背到一字不差；先做紙上題和解釋題，
有時間再寫程式。寫程式時先做完 01（這裡的 sift 就是 01 的 bubble，只是比較用 entry_less，交換用 _swap）。
對照：衝刺頁「A6 PQ」、dsa/hw/a6/README.md、cheat sheet p7。

pq 的樣子（create_pq 已經寫好）：
    {'heap': [[priority, order, item], ...],   # min-heap，用 entry_less 比
     'position': {item: 它在 heap 的 index},
     'counter': 已經 insert 過幾次（新 entry 的 order 用它，然後 + 1）}
"""

PRIORITY, ORDER, ITEM = 0, 1, 2

# ============================================================
# 程式題（只改這一段）
# ============================================================

def create_pq():
    """（寫好了）"""
    return {'heap': [], 'position': {}, 'counter': 0}


def entry_less(a, b):
    """（寫好了）a 比 b 先出來？先比 priority，再比 order（先來先服務）。"""
    return (a[PRIORITY], a[ORDER]) < (b[PRIORITY], b[ORDER])


def _swap(pq, i, j):
    """交換 heap[i] 和 heap[j]，而且兩個 item 的 position 都要更新。"""
    raise NotImplementedError


def _sift_up(pq, i):
    """index i 的 entry 往上走，回傳它最後停在哪個 index。所有交換都用 _swap。"""
    raise NotImplementedError


def _sift_down(pq, i):
    """index i 的 entry 往下走（跟比較先出來的 child 換），回傳它最後停在哪個 index。"""
    raise NotImplementedError


def pq_insert(pq, item, priority):
    """加入 item。已經在了就 raise ValueError。記得 position 和 counter。"""
    raise NotImplementedError


def pq_remove_min(pq):
    """拿掉最先出來的，回傳 (item, priority)。空的 raise IndexError。記得刪 position。"""
    raise NotImplementedError


def pq_change_priority(pq, item, new_priority):
    """改 item 的 priority（order 不變），再把它移到對的位置。不在就 raise KeyError。O(log n)。"""
    raise NotImplementedError


# ============================================================
# 紙上題
# ============================================================
# 空的 pq，依序 pq_insert：a 5、b 3、c 8、d 1（order 依序是 0、1、2、3）

# Q1. 四次 insert 之後的 heap（每個 entry 寫 [priority, order, item]）和 position。
Q1_HEAP = None
Q1_POSITION = None

# Q2. 接著 pq_change_priority(pq, 'a', 0)。heap 和 position？
Q2_HEAP = None
Q2_POSITION = None

# Q3. 接著 pq_remove_min(pq)。回傳什麼？heap 和 position？
Q3_RETURN = None
Q3_HEAP = None
Q3_POSITION = None

# Q4. 成本，填字串。
Q4_CHANGE_WITH_POSITION = None      # 有 position dict 的 change_priority
Q4_CHANGE_WITHOUT_POSITION = None   # 沒有 position dict（要先找到 item）
Q4_CONTAINS = None                  # pq_contains（item in position）

# ============================================================
# 解釋題：寫完跟 Claude 說「改 04」
# ============================================================
EXPLAIN = {
    "position dict 存的是什麼？為什麼有了它 change_priority 才會是 O(log n)？": "",
    "如果某一次 swap 忘了更新 position，之後會出什麼錯？": "",
    "change_priority 之後為什麼 sift up 和 sift down 都呼叫？會不會兩個都移動它？": "",
    "remove 中間某個 item 時，換進來的 entry 為什麼可能要往上走？": "",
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


def _valid(pq, after):
    h, pos = pq['heap'], pq['position']
    for i in range(1, len(h)):
        assert not entry_less(h[i], h[(i - 1) // 2]), f"{after}：heap[{i}] = {h[i]} 比 parent {h[(i - 1) // 2]} 先，heap 順序壞了"
    want = {e[ITEM]: i for i, e in enumerate(h)}
    assert pos == want, f"{after}：position 跟 heap 對不起來\n      position：{pos}\n      應該是：  {want}"


def _sample():
    pq = create_pq()
    for it, p in [("a", 5), ("b", 3), ("c", 8), ("d", 1)]:
        pq_insert(pq, it, p)
    return pq


def _t_insert():
    pq = _sample()
    _eq(pq['heap'], [[1, 3, "d"], [3, 1, "b"], [8, 2, "c"], [5, 0, "a"]], "四次 insert 後的 heap")
    _eq(pq['position'], {"d": 0, "b": 1, "c": 2, "a": 3}, "四次 insert 後的 position")
    _eq(pq['counter'], 4, "counter")


def _t_change():
    pq = _sample()
    pq_change_priority(pq, "a", 0)
    _eq(pq['heap'], [[0, 0, "a"], [1, 3, "d"], [8, 2, "c"], [3, 1, "b"]], "change_priority(a, 0) 往上")
    _valid(pq, "change_priority(a, 0)")
    pq_change_priority(pq, "a", 9)
    _valid(pq, "change_priority(a, 9) 往下")
    _eq(pq['heap'][0][ITEM], "d", "a 變 9 之後最先出來的是 d")


def _t_remove():
    pq = _sample()
    pq_change_priority(pq, "a", 0)
    _eq(pq_remove_min(pq), ("a", 0), "remove_min 回傳")
    _eq(pq['heap'], [[1, 3, "d"], [3, 1, "b"], [8, 2, "c"]], "remove_min 之後的 heap")
    _valid(pq, "remove_min")


def _t_analysis():
    pq = create_pq()
    for it, p in [("p", 6), ("q", 2), ("r", 9), ("s", 4), ("t", 7), ("u", 1)]:
        pq_insert(pq, it, p)
    _eq(pq['position'], {"u": 0, "s": 1, "q": 2, "p": 3, "t": 4, "r": 5}, "A6 ANALYSIS §6 第 1 步的 position")
    pq_change_priority(pq, "s", 8)
    _eq(pq['position'], {"u": 0, "p": 1, "q": 2, "s": 3, "t": 4, "r": 5}, "§6 第 2 步：position 存的是 index，不是 priority")
    _eq(pq_remove_min(pq), ("u", 1), "§6 第 3 步回傳")
    _eq(pq['heap'], [[2, 1, "q"], [6, 0, "p"], [9, 2, "r"], [8, 3, "s"], [7, 4, "t"]], "§6 第 3 步的 heap")


def _t_ties():
    pq = create_pq()
    for it in ["x", "y", "z"]:
        pq_insert(pq, it, 2)
    _eq([pq_remove_min(pq)[0] for _ in range(3)], ["x", "y", "z"], "同 priority 先來先出")


def _t_errors():
    pq = _sample()
    for fn, exc, what in [(lambda: pq_insert(pq, "a", 1), ValueError, "重複 insert 要 ValueError"),
                          (lambda: pq_change_priority(pq, "zz", 1), KeyError, "改不存在的要 KeyError"),
                          (lambda: pq_remove_min(create_pq()), IndexError, "空的 remove_min 要 IndexError")]:
        try:
            fn()
        except exc:
            continue
        raise AssertionError(what)


def _t_random():
    rnd = random.Random(590)
    pq, ref = create_pq(), {}
    for step in range(3000):
        r = rnd.random()
        if r < 0.4 or not ref:
            it = f"t{step}"
            p = rnd.randint(0, 9)
            pq_insert(pq, it, p)
            ref[it] = (p, step)
            what = f"insert {it}"
        elif r < 0.75:
            it = rnd.choice(list(ref))
            p = rnd.randint(0, 9)
            pq_change_priority(pq, it, p)
            ref[it] = (p, ref[it][1])
            what = f"change {it}"
        else:
            want = min(ref, key=lambda k: ref[k])
            got = pq_remove_min(pq)
            _eq(got, (want, ref.pop(want)[0]), f"第 {step} 步 remove_min")
            what = "remove_min"
        _valid(pq, f"第 {step} 步 {what}")


def _p(name, got, want):
    _check(name, lambda: _eq(_ans(got), want, name))


if __name__ == "__main__":
    print("程式題")
    _check("pq_insert", _t_insert)
    _check("pq_change_priority（往上、往下）", _t_change)
    _check("pq_remove_min", _t_remove)
    _check("A6 ANALYSIS §6 的例子", _t_analysis)
    _check("同 priority 先來先出", _t_ties)
    _check("錯誤情況", _t_errors)
    _check("隨機 3000 步，每步檢查 heap 和 position", _t_random)
    print("紙上題")
    _p("Q1 heap", Q1_HEAP, [[1, 3, "d"], [3, 1, "b"], [8, 2, "c"], [5, 0, "a"]])
    _p("Q1 position", Q1_POSITION, {"d": 0, "b": 1, "c": 2, "a": 3})
    _p("Q2 heap", Q2_HEAP, [[0, 0, "a"], [1, 3, "d"], [8, 2, "c"], [3, 1, "b"]])
    _p("Q2 position", Q2_POSITION, {"a": 0, "d": 1, "c": 2, "b": 3})
    _p("Q3 回傳", Q3_RETURN, ("a", 0))
    _p("Q3 heap", Q3_HEAP, [[1, 3, "d"], [3, 1, "b"], [8, 2, "c"]])
    _p("Q3 position", Q3_POSITION, {"d": 0, "b": 1, "c": 2})
    for name, got, want in [("Q4 有 position", Q4_CHANGE_WITH_POSITION, "O(log n)"),
                            ("Q4 沒有 position", Q4_CHANGE_WITHOUT_POSITION, "O(n)"),
                            ("Q4 contains", Q4_CONTAINS, "O(1)")]:
        _check(name, lambda g=got, w=want, n=name: _eq(_bigo(_ans(g)), _bigo(w), f"{n}（正確：{w}）"))
    done = sum(1 for v in EXPLAIN.values() if v.strip())
    print(f"解釋題：寫了 {done} / {len(EXPLAIN)} 題" + ("，跟 Claude 說「改 04」" if done else ""))
    print(f"\n✓ {_R['ok']}　✗ {_R['bad']}　還沒做 {_R['todo']}")
