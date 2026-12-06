# Analysis

Fill in each section below. Short answers are fine: a few sentences each. This part is graded by hand
(25 points), on your reasoning, not on polish. Write it yourself: an AI can help you understand something,
but these answers should be in your words.

## 1. Predict first, before you run compare.py (3 points)

`compare.py` times three priority queues on n inserts, then n priority changes, then n removes (see the
README). For each one, write the cost of a **single** operation in Big-O, then guess what happens to the
time of the **whole step** when n doubles: about the same, about 2 times, a bit more than 2 times, or
about 4 times. You are graded on the reasoning, not on whether the guess is right, so do not change these
after you run it.

| Priority queue | one insert | one change | one remove_min | whole step, when n doubles (insert / change / remove) |
| --- | --- | --- | --- | --- |
| list (`list_pq.py`) | O(n) | O(n) | O(n) | about 4x / about 4x / about 4x |
| scan heap (`scan_heap_pq.py`) | O(log n) | O(n) | O(log n) | a bit more than 2x / about 4x / a bit more than 2x |
| your heap | O(log n) | O(log n) | O(log n) | a bit more than 2x / a bit more than 2x / a bit more than 2x |

Why: Each step does n operations, so the whole step costs n times one operation. If one operation is O(n), the
step is O(n^2), and doubling n makes it 2^2 = 4 times as long (going from 1000^2 = 1,000,000 to 2000^2 = 4,000,000).
If one operation is O(log n), the step is O(n log n): 1000 * 10 = 10,000 vs 2000 * 11 = 22,000, so about 2.2 times,
a bit more than 2. The queue grows from empty during the insert step and shrinks during the remove step, so the
average size is about n/2, but that constant cancels when I divide, so it is still 4x or a bit more than 2x.

- List: insert calls `_find`, which scans the whole list to check for duplicates, so even though append is O(1),
  insert is O(n). Change also uses `_find`, and remove_min uses `_most_urgent`, which scans every entry. All O(n).
- Scan heap: `heappush` and `heappop` walk one path between the root and a leaf, one compare and swap per level,
  and the tree has about log n levels, so O(log n). Change has no position dict, so it has to scan the heap with a
  for loop to find which entry holds the item (O(n)), and then `heapify` rebuilds the whole heap (O(n)).
  O(n) + O(n) = O(n).
- My heap: insert and remove_min are the same O(log n) sift up / sift down. Change looks up the item's index in the
  position dict in O(1), then sifts up and down in O(log n), so O(log n) total.

## 2. Results (2 points)

Run `python3 compare.py` and paste the three tables it prints here.

**list**

| n | insert (s) | change (s) | remove (s) | total (s) |
| --- | --- | --- | --- | --- |
| 1000 | 0.0137 | 0.0157 | 0.0465 | 0.0758 |
| 2000 | 0.0564 | 0.0693 | 0.1656 | 0.2912 |
| 4000 | 0.2298 | 0.2170 | 0.6465 | 1.0933 |
| 8000 | 0.8796 | 0.9275 | 2.8196 | 4.6266 |

**scan heap**

| n | insert (s) | change (s) | remove (s) | total (s) |
| --- | --- | --- | --- | --- |
| 1000 | 0.0003 | 0.0526 | 0.0004 | 0.0532 |
| 2000 | 0.0004 | 0.2234 | 0.0012 | 0.2249 |
| 4000 | 0.0010 | 0.8312 | 0.0017 | 0.8339 |
| 8000 | 0.0019 | 3.4688 | 0.0041 | 3.4748 |

**your heap**

| n | insert (s) | change (s) | remove (s) | total (s) |
| --- | --- | --- | --- | --- |
| 1000 | 0.0007 | 0.0008 | 0.0031 | 0.0046 |
| 2000 | 0.0018 | 0.0018 | 0.0078 | 0.0114 |
| 4000 | 0.0038 | 0.0045 | 0.0181 | 0.0264 |
| 8000 | 0.0078 | 0.0089 | 0.0443 | 0.0610 |

## 3. Explain the times (5 points)

a. Which predictions were right, and which were wrong? For one that was wrong, say what you missed.

Per doubling (averaged over 1000 -> 8000): list 4.0 / 3.9 / 3.9, scan heap 1.85 / 4.0 / 2.2, my heap 2.2 / 2.2 / 2.4.
Almost all matched. The one that missed was the scan heap insert step: 1.85x, not "a bit more than 2". I used the
worst case, O(log n) per insert, but the priorities are random. About half of a heap's entries are leaves, so a
random new entry usually belongs near the bottom and moves up zero or one level; going up more levels gets less and
less likely. So the average insert is closer to O(1) and the whole step is closer to O(n), about 2x. My heap's
insert step was about 2.1-2.2x for the same reason; the extra bit is noise (these steps take a few milliseconds)
and the list and dict sometimes resizing as they grow.

b. Appending to a Python list is O(1), yet the list's insert step grows like n squared. Look at
`list_insert` and explain why.

The list is never sorted. The cost is the duplicate check: before appending, `list_insert` calls `_find`, which
walks the whole list to see if the item is already there. The k-th insert scans k entries, so the step costs
1 + 2 + ... + n, about n^2 / 2, which is O(n^2). The append itself is the cheap part.

c. The scan heap is fast at two of the three steps and slow at one. Why that one? What, exactly, does your
position dict let you skip?

Change is the slow one because the scan heap does not know where the item is. It scans every entry to find it
(O(n)), and then, since it can't fix just one spot, it calls `heapify`, which rebuilds the whole heap (O(n)).
Insert and remove_min never need to find a specific item, so they stay O(log n). My position dict skips both:
it gives me the index in O(1) instead of scanning, and because I know the index, I only fix that one entry's
path with sift up / sift down, O(log n), instead of rebuilding everything.

d. The position dict isn't free. What does it cost, in memory and in work on every swap?

Memory: one dict entry (item -> index) for every item in the queue, so O(n) extra space on top of the heap list.
Work: every swap also writes two dict entries, the new positions of both items, and insert and remove also add
or delete a key. That is constant extra work per swap, so the Big-O stays O(log n), but each operation is slower.
You can see a constant factor in the tables: the scan heap's insert and remove are 4-10 times faster than mine in
seconds even with the same Big-O, partly because of the dict work and mostly because `heapq` is written in C and
my heap is plain Python.

## 4. The help desk (5 points)

Run `python3 scenarios.py` and paste the table here.

| agents | aging | priority 1 wait | priority 2 wait | priority 3 wait |
| --- | --- | --- | --- | --- |
| 2 | none | 2.6 (12) | 4.4 (48) | 24.4 (111) |
| 2 | every 60 | 2.6 (12) | 5.7 (68) | 23.4 (97) |
| 2 | every 30 | 3.7 (70) | 10.1 (69) | 20.5 (69) |
| 3 | none | 0.7 (7) | 0.9 (15) | 1.7 (34) |
| 3 | every 60 | 0.7 (7) | 0.9 (15) | 1.7 (34) |
| 3 | every 30 | 0.7 (7) | 0.9 (15) | 1.7 (30) |

2093 tickets over 20 days. Average wait in minutes, longest wait in parentheses.

a. Compare 2 agents with 3 agents (no aging). Which priority pays for having only 2 agents, and by how much?

Priority 3 pays. Its average wait goes from 1.7 minutes with 3 agents to 24.4 with 2, about 23 minutes more
(roughly 14 times as long), and its longest wait goes from 34 to 111 minutes. Priorities 1 and 2 also wait longer
(0.7 -> 2.6 and 0.9 -> 4.4 on average), but only by 2 to 4 minutes, because they always go first.

b. In the 2-agent, no-aging row, look at the longest priority-3 wait. Explain how a priority-3 ticket can
wait that long even though every ticket eventually gets served. This is called *starvation*.

Two agents are overloaded. A ticket arrives with probability 0.23 each minute and takes 9 minutes on average
(3 to 15), so about 0.23 * 9 = 2.07 agent-minutes of work arrive every minute, and 2 agents can only do 2. The
queue keeps growing during the day. Whenever an agent becomes free there is almost always a priority 1 or 2 ticket
waiting, and it goes first, so a priority-3 ticket keeps getting passed over. It only gets served in a lull
between arrivals, or after tickets stop arriving at minute 480 and the queue drains. So it is served eventually,
but "eventually" can be almost two hours. That is starvation.

## 5. Aging (5 points)

a. With 2 agents, what did aging every 30 minutes do to each priority's average and longest wait? Who
gained and who lost?

With 2 agents, going from no aging to aging every 30 minutes: priority 1 average 2.6 -> 3.7 and longest 12 -> 70;
priority 2 average 4.4 -> 10.1 and longest 48 -> 69; priority 3 average 24.4 -> 20.5 and longest 111 -> 69.
Priority 3 gained, mostly in the worst case (its longest wait dropped by 42 minutes, its average only by 4).
Priorities 1 and 2 lost. All three longest waits ended up around 69-70 minutes: aging flattened the worst case by
pushing waiting onto the more urgent tickets.

b. The longest priority-1 wait went up a lot with aging every 30 minutes. Explain why. (Hint: what happens
when an old priority-3 ticket reaches priority 1? Which one wins a tie?)

After 60 minutes of waiting, a priority-3 ticket has been escalated twice and is now priority 1. An escalation
changes the priority but keeps the order, and the old ticket was inserted earlier, so its order is smaller. When it
ties with a genuinely urgent ticket that just arrived, `entry_less` compares order and the old ticket wins. On a
busy day many old tickets reach priority 1 together, and they all go ahead of new urgent tickets, so a real
priority-1 ticket can wait behind a whole line of them, up to 70 minutes.

c. If you ran this help desk, would you add aging, add a third agent, or something else? One or two
sentences, using the numbers.

I would add a third agent. Aging can't add capacity: 2.07 agent-minutes of work arrive per minute and 2 agents
can do only 2, so aging just moves the waiting from priority 3 onto priorities 1 and 2. With 3 agents and no aging
every priority is better than in any 2-agent row (averages 0.7 / 0.9 / 1.7, longest 34), without making urgent
tickets wait behind old ones.

d. Each escalation is one `pq_change_priority`. With the list or the scan heap instead of yours, how much
would one escalation cost, in Big-O, with n tickets waiting? Why does that matter more on a busy day?

One escalation would be O(n) with either: the list scans with `_find` to find the ticket; the scan heap scans to
find it and then heapifies, O(n) + O(n). Mine is O(log n). On a busy day two things grow together: more tickets
are waiting, so n is bigger, and more tickets wait long enough to be escalated, so there are more escalations.
The total is (number of escalations) * O(n), which grows roughly like n squared, and it hits exactly when the
help desk is busiest.

## 6. By hand (5 points)

Do this on paper first, without running anything. This is the kind of question the final asks.

Start with an empty priority queue and insert, in this order: `p` with priority 6, `q` 2, `r` 9, `s` 4,
`t` 7, `u` 1. Then:

1. Write the heap (each entry as `[priority, order, item]`) and the position dict after all six inserts.
2. Then `pq_change_priority(pq, 's', 8)`. Write the heap and the position dict.
3. Then `pq_remove_min(pq)`. What does it return? Write the heap and the position dict.

Now check your answers with your code (`show_pq` in `pq_checks.py` prints a queue). Did you match? If not,
which step went wrong, and why?

Orders, by insert: p = 0, q = 1, r = 2, s = 3, t = 4, u = 5.

1. After the six inserts. p goes in alone. q2 is more urgent than its parent p6, so they swap. r9 stays under
   q2. s4 lands at index 3 under p6 (index 1), swaps with it, then stops under q2. t7 stays under s4. u1 lands
   at index 5 under r9 (index 2), swaps with it, then swaps again with q2 at the root.

   heap = [[1, 5, 'u'], [4, 3, 's'], [2, 1, 'q'], [6, 0, 'p'], [7, 4, 't'], [9, 2, 'r']]
   position = {'u': 0, 's': 1, 'q': 2, 'p': 3, 't': 4, 'r': 5}

2. `pq_change_priority(pq, 's', 8)`: s is at index 1 (from position). Its entry becomes [8, 3, 's'], keeping
   order 3. Sift up: its parent u1 is more urgent, so it doesn't move up. Sift down: its children are p6 (index 3)
   and t7 (index 4); the more urgent child is p6, and 6 < 8, so they swap. s is now at index 3 with no children.

   heap = [[1, 5, 'u'], [6, 0, 'p'], [2, 1, 'q'], [8, 3, 's'], [7, 4, 't'], [9, 2, 'r']]
   position = {'u': 0, 'p': 1, 'q': 2, 's': 3, 't': 4, 'r': 5}

3. `pq_remove_min(pq)` returns `('u', 1)`. Swap the root with the last entry (r9), pop u off the end and delete
   it from position. Sift r9 down from index 0: its children are p6 and q2, the more urgent is q2, and 2 < 9, so
   they swap. r is now at index 2 with no children.

   heap = [[2, 1, 'q'], [6, 0, 'p'], [9, 2, 'r'], [8, 3, 's'], [7, 4, 't']]
   position = {'q': 0, 'p': 1, 'r': 2, 's': 3, 't': 4}

Checking with my code: all three heaps matched. On paper I made one mistake, in step 2's position dict: I wrote
r: 9 instead of r: 5, the priority instead of the index. The heap itself was right; I just mixed up which number
goes in the position dict. (q: 2 happened to be right either way, since q's index and priority are both 2.) I
also left out the return value of remove_min the first time, which is `('u', 1)`.
