"""DSA 期末練習 03：Graph（dict of dicts、BFS、DFS、components、Dijkstra）

跑法：python learn/dsa/exercises/03-graph.py
做法：跟 01 一樣。程式題換掉 `raise NotImplementedError`；紙上題填變數；解釋題寫完跟 Claude 說「改 03」。
鄰居一律照「字母序」走（考試的規定）。
對照：衝刺頁「Graph」、11/30、12/2 筆記、12/7 複習課 [00:18:01]–[00:40:02]。

graph 的樣子：{'A': {'B': 4, 'C': 1}, 'B': {'A': 4, ...}, ...}
vertex → {鄰居: weight}。undirected 的 edge 兩個方向都要存。
"""
import heapq
from collections import deque

# ============================================================
# 程式題（只改這一段）
# ============================================================

def add_edge(graph, src, dest, weight=1, directed=False):
    """加一條 edge。兩個端點不在 graph 裡就先加成空 dict。undirected 時反方向也要加。"""
    raise NotImplementedError


def has_edge(graph, src, dest):
    """有沒有 src → dest 這條 edge，回傳 True / False。
    src 不在 graph 裡也回傳 False，不可以丟 KeyError。O(1) 平均。"""
    raise NotImplementedError


def neighbors(graph, u):
    """u 的鄰居，照字母序排好的 list。"""
    raise NotImplementedError


def bfs(graph, start):
    """BFS。回傳 (order, hops, parent)：
    order：visit（從 queue 拿出來）的順序 list
    hops：{vertex: 從 start 走幾條 edge}
    parent：{vertex: 從誰發現它}，start 的 parent 是 None
    用 deque；enqueue 時就標記 visited；鄰居照字母序。"""
    raise NotImplementedError


def path_to(parent, target):
    """沿 parent 從 target 走回起點，回傳「起點 → target」的 list。"""
    raise NotImplementedError


def dfs(graph, start):
    """DFS（遞迴版，可以寫 helper）。回傳 visit 順序的 list。鄰居照字母序。"""
    raise NotImplementedError


def dfs_stack(graph, start):
    """DFS（用 list 當 stack，不用遞迴）。順序要跟 dfs() 完全一樣。
    提示：stack 是後進先出，鄰居要倒著推；pop 出來時才標 visited，已經 visited 的跳過。"""
    raise NotImplementedError


def count_components(graph):
    """有幾個 connected component（undirected graph）。O(V + E)。"""
    raise NotImplementedError


def dijkstra(graph, start):
    """回傳 (dist, parent)：dist 是 {vertex: 最短距離}，走不到的 vertex 不要放進 dist。
    parent 是 {vertex: 最短路上的前一個}，start 是 None。
    用 heapq；同一個 vertex 可以被 push 好幾次，pop 出已完成的就跳過。"""
    raise NotImplementedError


# ============================================================
# 紙上題
# ============================================================
# 圖 Q12（undirected，無權重）：A–B, A–C, B–D, C–D, C–E, D–F, E–F

# G1. 從 A 做 BFS。每次從 queue 拿出一個 vertex、處理完它的鄰居之後，queue 長怎樣？依序寫。
#     格式：[[取出 A 之後的 queue], [取出 B 之後], ...]，最後一個是 []
G1 = None
# G2. 從 A 做 BFS 的 hops，例如 {'A': 0, ...}
G2 = None
# G3. 從 A 做 DFS 的 visit 順序
G3 = None

# 圖 12/7（directed，有權重）：A→C 4, A→B 2, B→C 1, C→D 2, B→D 6
# G4. 從 A 跑 Dijkstra：完成（finish）的順序
G4_ORDER = None
# G5. 最後的 dist（dict）和 parent（dict，A 的 parent 是 None）
G5_DIST = None
G5_PARENT = None
# G6. A 到 D 的最短路（list）
G6 = None

# 圖 cheat sheet Q14（undirected）：A–B 4, A–C 1, B–C 2, B–D 5, C–D 8, D–E 3, C–E 10
# G7. 從 A 跑 Dijkstra，一列完成一個 vertex。寫出每一列「完成的 vertex」和「那一列之後 B、C、D、E 的 dist」，
#     走不到（∞）寫 None。格式：[('A', {'B': 4, 'C': 1, 'D': None, 'E': None}), ('C', {...}), ...]
G7 = None
# G8. 到 D 的路和總長
G8_PATH = None
G8_COST = None

# G9. 各用什麼資料結構？填 "queue"、"stack" 或 "heap"
G9_BFS = None
G9_DFS = None
G9_DIJKSTRA = None

# G10. 成本，填字串。V 個 vertex、E 條 edge。
G10_BFS = None              # adjacency list 上的 BFS
G10_DIJKSTRA = None         # 用 heap
G10_MATRIX_SPACE = None     # adjacency matrix 的空間，例如 "O(V^2)"
G10_LIST_SPACE = None       # adjacency list 的空間
G10_HAS_EDGE_LIST = None    # dict of dicts 的 has_edge（平均）

# G11. 老師說會考（11/30 [01:24:02]）：g = {}; add_edge(g, 'Ballard', 'Fremont')
G11_VALUE = None            # g['Ballard']['Fremont'] 的值（那是什麼？寫在解釋題）
G11_ERROR = None            # g['Ballard']['U District'] 會丟什麼 exception？填名字，例如 "IndexError"

# ============================================================
# 解釋題：寫完跟 Claude 說「改 03」
# ============================================================
EXPLAIN = {
    "BFS 為什麼要在 enqueue 時就標記 visited？如果拿出來時才標記，加上 parent 會出什麼事（12/2 課堂的 bug）？": "",
    "BFS 找到的路和 Dijkstra 找到的路差在哪？用西雅圖地圖 Ballard → West Seattle 說明。": "",
    "Dijkstra 為什麼不能有負權重？": "",
    "G11 的 1 是什麼意思？為什麼會丟那個 exception？": "",
    "Dijkstra 不用 heap、每次掃一遍 list 找最小 dist，可以嗎？成本會變多少？": "",
}


# ============================================================
# 測試（不用改）
# ============================================================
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
    return str(s).lower().replace(" ", "").replace("²", "^2").replace("logv", "log(v)").replace("log(v)", "logv")


def _build(edges, directed=False):
    g = {}
    for e in edges:
        add_edge(g, e[0], e[1], e[2] if len(e) > 2 else 1, directed)
    return g


Q12 = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("C", "E"), ("D", "F"), ("E", "F")]
Q14 = [("A", "B", 4), ("A", "C", 1), ("B", "C", 2), ("B", "D", 5), ("C", "D", 8), ("D", "E", 3), ("C", "E", 10)]
D127 = [("A", "C", 4), ("A", "B", 2), ("B", "C", 1), ("C", "D", 2), ("B", "D", 6)]
ST = [("S", "A", 1), ("S", "B", 4), ("A", "B", 2), ("A", "C", 6), ("B", "C", 3), ("C", "T", 1), ("B", "T", 7)]
SEA = [("Ballard", "Downtown", 25), ("Ballard", "Fremont", 8), ("Capitol Hill", "Downtown", 9),
       ("Capitol Hill", "U District", 12), ("Downtown", "Fremont", 15), ("Downtown", "SoDo", 6),
       ("Downtown", "West Seattle", 20), ("Fremont", "U District", 10), ("SoDo", "West Seattle", 12)]


def _t_add():
    g = _build([("A", "B"), ("B", "C", 7)])
    _eq(g, {"A": {"B": 1}, "B": {"A": 1, "C": 7}, "C": {"B": 7}}, "undirected：兩個方向都要有")
    d = _build([("A", "B", 3)], directed=True)
    _eq(d, {"A": {"B": 3}, "B": {}}, "directed：只有 A → B，但 B 也要是 vertex")


def _t_has():
    g = _build(SEA)
    _eq(has_edge(g, "Ballard", "Fremont"), True, "Ballard–Fremont")
    _eq(has_edge(g, "Fremont", "Ballard"), True, "反方向")
    _eq(has_edge(g, "Ballard", "U District"), False, "沒有這條 edge（不能丟 KeyError）")
    _eq(has_edge(g, "Bainbridge", "Ballard"), False, "src 不在 graph 裡")
    _eq(neighbors(g, "Downtown"), ["Ballard", "Capitol Hill", "Fremont", "SoDo", "West Seattle"], "Downtown 的鄰居")


def _t_bfs():
    order, hops, parent = bfs(_build(Q12), "A")
    _eq(order, ["A", "B", "C", "D", "E", "F"], "Q12 BFS 順序")
    _eq(hops, {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 3}, "Q12 hops")
    _eq(parent, {"A": None, "B": "A", "C": "A", "D": "B", "E": "C", "F": "D"}, "Q12 parent")
    _eq(path_to(parent, "F"), ["A", "B", "D", "F"], "path_to F")
    _eq(path_to(parent, "A"), ["A"], "path_to 起點自己")


def _t_bfs_sea():
    order, hops, parent = bfs(_build(SEA), "Ballard")
    _eq(order, ["Ballard", "Downtown", "Fremont", "Capitol Hill", "SoDo", "West Seattle", "U District"], "西雅圖 BFS 順序")
    _eq(path_to(parent, "West Seattle"), ["Ballard", "Downtown", "West Seattle"], "BFS 的路（edge 最少，45 分鐘）")


def _t_bfs_directed():
    g = _build(D127, directed=True)
    order, hops, _ = bfs(g, "C")
    _eq(order, ["C", "D"], "directed：從 C 只走得到 D")


def _t_dfs():
    _eq(dfs(_build(Q12), "A"), ["A", "B", "D", "C", "E", "F"], "Q12 DFS（cheat sheet Q13）")
    _eq(dfs(_build(SEA), "Ballard"),
        ["Ballard", "Downtown", "Capitol Hill", "U District", "Fremont", "SoDo", "West Seattle"], "西雅圖 DFS")


def _t_dfs_stack():
    for edges, s in [(Q12, "A"), (SEA, "Ballard"), (Q14, "E")]:
        g = _build(edges)
        _eq(dfs_stack(g, s), dfs(g, s), f"從 {s} 出發：stack 版要跟遞迴版一樣")


def _t_components():
    g = _build([("A", "B"), ("A", "C"), ("B", "C"), ("D", "E"), ("F", "G")])
    _eq(count_components(g), 3, "A-B-C、D-E、F-G")
    g["H"] = {}
    _eq(count_components(g), 4, "加一個沒有 edge 的 H")
    _eq(count_components(_build(SEA)), 1, "西雅圖是 connected")


def _t_dij():
    dist, parent = dijkstra(_build(Q14), "A")
    _eq(dist, {"A": 0, "B": 3, "C": 1, "D": 8, "E": 11}, "Q14 dist")
    _eq(path_to(parent, "D"), ["A", "C", "B", "D"], "Q14 到 D 的路")
    dist, parent = dijkstra(_build(D127, directed=True), "A")
    _eq(dist, {"A": 0, "B": 2, "C": 3, "D": 5}, "12/7 有向圖 dist")
    _eq(parent, {"A": None, "B": "A", "C": "B", "D": "C"}, "12/7 有向圖 parent")
    dist, parent = dijkstra(_build(ST), "S")
    _eq((dist["T"], path_to(parent, "T")), (7, ["S", "A", "B", "C", "T"]), "S…T 練習圖")
    dist, parent = dijkstra(_build(SEA), "Ballard")
    _eq((dist["West Seattle"], path_to(parent, "West Seattle")),
        (41, ["Ballard", "Fremont", "Downtown", "SoDo", "West Seattle"]), "西雅圖 Ballard → West Seattle")
    dist, _ = dijkstra(_build(D127, directed=True), "C")
    _eq(dist, {"C": 0, "D": 2}, "走不到的 vertex 不要放進 dist")


def _p(name, got, want):
    _check(name, lambda: _eq(_ans(got), want, name))


if __name__ == "__main__":
    print("程式題")
    _check("add_edge", _t_add)
    _check("has_edge、neighbors", _t_has)
    _check("bfs + path_to：Q12", _t_bfs)
    _check("bfs：西雅圖", _t_bfs_sea)
    _check("bfs：directed", _t_bfs_directed)
    _check("dfs（遞迴）", _t_dfs)
    _check("dfs_stack 跟遞迴同順序", _t_dfs_stack)
    _check("count_components", _t_components)
    _check("dijkstra", _t_dij)
    print("紙上題")
    _p("G1 BFS 每步的 queue", G1, [["B", "C"], ["C", "D"], ["D", "E"], ["E", "F"], ["F"], []])
    _p("G2 hops", G2, {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 3})
    _p("G3 DFS 順序", G3, ["A", "B", "D", "C", "E", "F"])
    _p("G4 Dijkstra 完成順序", G4_ORDER, ["A", "B", "C", "D"])
    _p("G5 dist", G5_DIST, {"A": 0, "B": 2, "C": 3, "D": 5})
    _p("G5 parent", G5_PARENT, {"A": None, "B": "A", "C": "B", "D": "C"})
    _p("G6 A 到 D 的路", G6, ["A", "B", "C", "D"])
    _p("G7 Dijkstra 表格", G7, [("A", {"B": 4, "C": 1, "D": None, "E": None}),
                                ("C", {"B": 3, "C": 1, "D": 9, "E": 11}),
                                ("B", {"B": 3, "C": 1, "D": 8, "E": 11}),
                                ("D", {"B": 3, "C": 1, "D": 8, "E": 11}),
                                ("E", {"B": 3, "C": 1, "D": 8, "E": 11})])
    _p("G8 到 D 的路", G8_PATH, ["A", "C", "B", "D"])
    _p("G8 總長", G8_COST, 8)
    _p("G9 BFS", G9_BFS, "queue")
    _p("G9 DFS", G9_DFS, "stack")
    _p("G9 Dijkstra", G9_DIJKSTRA, "heap")
    for name, got, want in [("G10 BFS", G10_BFS, "O(V + E)"), ("G10 Dijkstra", G10_DIJKSTRA, "O((V + E) log V)"),
                            ("G10 matrix 空間", G10_MATRIX_SPACE, "O(V^2)"), ("G10 list 空間", G10_LIST_SPACE, "O(V + E)"),
                            ("G10 has_edge", G10_HAS_EDGE_LIST, "O(1)")]:
        _check(name, lambda g=got, w=want, n=name: _eq(_bigo(_ans(g)), _bigo(w), f"{n}（正確：{w}）"))
    _p("G11 值", G11_VALUE, 1)
    _p("G11 exception", G11_ERROR, "KeyError")
    done = sum(1 for v in EXPLAIN.values() if v.strip())
    print(f"解釋題：寫了 {done} / {len(EXPLAIN)} 題" + ("，跟 Claude 說「改 03」" if done else ""))
    print(f"\n✓ {_R['ok']}　✗ {_R['bad']}　還沒做 {_R['todo']}")
