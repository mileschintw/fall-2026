# AI note

This assignment allows AI assistants. This note is how you tell us what you did. Nothing here lowers
your grade: the 10 points are for filling it in, honestly, whether you used AI or not.

Write your answer on the line after "Answer:" (two to five sentences is plenty), and delete
"(write here)". "I did not use AI" is a complete answer to the first three if it is true.

## 1. Which AI assistant did you use, if any, and for which files?

Answer: I used Claude Code (Claude Opus 5.5). It wrote the code in priority_queue.py (the _swap, _sift_up, _sift_down and _remove_at helpers and the eight pq_ functions) and simulate in helpdesk_sim.py. ANALYSIS.md is my own work: the AI only explained concepts and checked my hand trace against show_pq.

## 2. What did you ask it to do? Summarize your prompts.

Answer: I asked it to do Part 1 and Part 2 starting from the bubble_up and bubble_down code from class, comparing entries with entry_less and routing every move through one _swap helper so the position dict stays correct, then to run the unit tests and scenarios.py. For ANALYSIS.md I asked it to quiz me instead of giving answers, and to check my predictions and trace only after I wrote them.

## 3. What did you change, fix or throw away after reading what it gave you? Name one thing it got wrong, or say that you found nothing.

Answer: I did not change, fix or throw away any of the code it wrote: every unit test passed on the first run, and my hand trace in section 6 matched what the code printed, so I found nothing wrong in it. The mistakes were mine, in my analysis answers, and it caught them: I first said the list's insert re-sorts the list (it is never sorted; the cost is the duplicate scan in _find), I said one escalation on the list would be O(n^2) (one is O(n); the whole busy day is what grows like n^2), and in my trace I wrote r's priority (9) in the position dict instead of its index (5).

## 4. In your own words: your _swap (or whatever moves entries in your heap) forgets to update 'position' for one of the two entries. Which test or function would notice first, and what would go wrong in the help desk?

Answer: The unit tests would notice right away, because assert_pq_valid runs after nearly every operation and checks that position[item] is the index where heap[i] really holds that item; the first time an entry moves, one item's position still points at its old index, where a different item now sits, so even the Basics tests would fail. In the help desk, when that stale ticket is escalated, pq_change_priority looks up the wrong index and changes the priority of whatever other ticket is sitting there. So the wrong ticket jumps ahead, the ticket that should have been escalated keeps waiting (aging stops protecting it), and as more swaps happen the positions get worse, until one can even point past the end of the list and raise IndexError.
