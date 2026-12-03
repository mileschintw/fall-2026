"""Part 1: a priority queue you can update.

A priority queue built on a min-heap, plus a dict that remembers where each item is
in the heap, so an item's priority can be changed (or the item removed) without
searching the whole heap. See the README for the details and the hints.

A PRIORITY QUEUE is a dict with three keys:
    'heap'      a Python list used as a min-heap of ENTRIES (see below)
    'position'  a dict: item -> the index of that item's entry in 'heap'
    'counter'   how many items have ever been inserted (it only goes up)

An ENTRY is a list [priority, order, item]:
    priority  a number; SMALLER means MORE urgent
    order     the value of 'counter' when the item was inserted. Ties in priority
              are broken by order, so equal priorities come out first come, first served.
    item      the item itself. Items must be hashable (they are dict keys) and unique.

After every function returns, these must all be true (pq_checks.assert_pq_valid checks them):
    * every entry comes after its parent: entry_less(heap[i], heap[(i - 1) // 2]) is False
    * pq['position'][item] == i exactly when heap[i] holds item, and position has nothing else
"""

PQ_HEAP_KEY = 'heap'
PQ_POSITION_KEY = 'position'
PQ_COUNTER_KEY = 'counter'

PRIORITY, ORDER, ITEM = 0, 1, 2


def create_pq():
    """Return a new, empty priority queue. (Provided.)"""
    return {PQ_HEAP_KEY: [], PQ_POSITION_KEY: {}, PQ_COUNTER_KEY: 0}


def entry_less(a, b):
    """True if entry a should come out before entry b. (Provided.)
    Compares priority first, then order. Never compares the items themselves."""
    return (a[PRIORITY], a[ORDER]) < (b[PRIORITY], b[ORDER])


def _swap(pq, i, j):
    """Swap the entries at indexes i and j, and update BOTH of their positions.
    Every move inside the heap goes through here, so 'position' can't fall out of date."""
    heap = pq[PQ_HEAP_KEY]
    position = pq[PQ_POSITION_KEY]
    heap[i], heap[j] = heap[j], heap[i]
    position[heap[i][ITEM]] = i
    position[heap[j][ITEM]] = j


def _sift_up(pq, i):
    """Move the entry at index i up while it comes before its parent. Return where it stops."""
    heap = pq[PQ_HEAP_KEY]
    while i > 0:
        parent = (i - 1) // 2
        if not entry_less(heap[i], heap[parent]):
            break                       # in order: done
        _swap(pq, i, parent)
        i = parent
    return i


def _sift_down(pq, i):
    """Move the entry at index i down while a child comes before it. Return where it stops."""
    heap = pq[PQ_HEAP_KEY]
    n = len(heap)
    while True:
        left, right = 2 * i + 1, 2 * i + 2
        smallest = i
        if left < n and entry_less(heap[left], heap[smallest]):
            smallest = left
        if right < n and entry_less(heap[right], heap[smallest]):
            smallest = right
        if smallest == i:
            return i                    # no child comes first: done
        _swap(pq, i, smallest)
        i = smallest


def _remove_at(pq, i):
    """Remove the entry at index i and return it. O(log n)."""
    heap = pq[PQ_HEAP_KEY]
    position = pq[PQ_POSITION_KEY]
    last = len(heap) - 1
    if i != last:
        _swap(pq, i, last)              # the entry to remove is now at the end
    entry = heap.pop()
    del position[entry[ITEM]]
    if i < len(heap):                   # something moved into i: it may need to go up OR down
        _sift_down(pq, _sift_up(pq, i))
    return entry


def pq_size(pq):
    """Return how many items are in the queue."""
    return len(pq[PQ_HEAP_KEY])


def pq_is_empty(pq):
    """Return True if the queue has no items."""
    return not pq[PQ_HEAP_KEY]


def pq_contains(pq, item):
    """Return True if item is in the queue. This should take O(1) time."""
    return item in pq[PQ_POSITION_KEY]


def pq_priority(pq, item):
    """Return item's current priority. Raise KeyError if item is not in the queue."""
    i = pq[PQ_POSITION_KEY][item]       # KeyError if missing
    return pq[PQ_HEAP_KEY][i][PRIORITY]


def pq_insert(pq, item, priority):
    """Add item with the given priority. Raise ValueError if item is already in the queue.

    The new entry's order is the current counter, and the counter goes up by one.
    """
    if item in pq[PQ_POSITION_KEY]:
        raise ValueError(f'{item!r} is already in the queue')
    heap = pq[PQ_HEAP_KEY]
    heap.append([priority, pq[PQ_COUNTER_KEY], item])   # keeps the shape rule
    pq[PQ_COUNTER_KEY] += 1
    pq[PQ_POSITION_KEY][item] = len(heap) - 1
    _sift_up(pq, len(heap) - 1)                          # fixes the order rule


def pq_peek(pq):
    """Return (item, priority) for the most urgent item, without removing it.
    Raise IndexError if the queue is empty."""
    heap = pq[PQ_HEAP_KEY]
    if not heap:
        raise IndexError('peek at an empty priority queue')
    return heap[0][ITEM], heap[0][PRIORITY]


def pq_remove_min(pq):
    """Remove the most urgent item and return (item, priority).
    Raise IndexError if the queue is empty."""
    if not pq[PQ_HEAP_KEY]:
        raise IndexError('remove from an empty priority queue')
    entry = _remove_at(pq, 0)
    return entry[ITEM], entry[PRIORITY]


def pq_remove(pq, item):
    """Remove item from the queue, wherever it is, and return its priority.
    Raise KeyError if item is not in the queue. O(log n) time."""
    i = pq[PQ_POSITION_KEY][item]       # KeyError if missing
    return _remove_at(pq, i)[PRIORITY]


def pq_change_priority(pq, item, new_priority):
    """Change item's priority to new_priority. Its order stays the same.
    Raise KeyError if item is not in the queue. O(log n) time."""
    i = pq[PQ_POSITION_KEY][item]       # KeyError if missing
    pq[PQ_HEAP_KEY][i][PRIORITY] = new_priority
    _sift_down(pq, _sift_up(pq, i))     # at most one of the two moves it
