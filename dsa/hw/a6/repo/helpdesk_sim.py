"""Part 2: a help desk simulation.

Tickets (dicts, see helpdesk_tools.py) arrive at a help desk with a few agents. Waiting tickets
sit in YOUR priority queue from priority_queue.py, keyed by ticket id, and a free agent always
takes the most urgent one. See the README for the exact rules, minute by minute.
"""
from priority_queue import (create_pq, pq_insert, pq_remove_min, pq_contains,
                            pq_change_priority, pq_is_empty)


def simulate(tickets, num_agents, escalations=()):
    """Run the help desk and return a list of records, one per ticket, in the order the
    tickets were started: (ticket_id, start_minute, agent_number).

    tickets      a list of ticket dicts, in order of id
    num_agents   how many agents; they are numbered 0, 1, ..., num_agents - 1
    escalations  a list of (minute, ticket_id, new_priority) tuples
    """
    # Group the work by minute, so each minute only looks at what happens in it.
    arrivals = {}
    for t in tickets:
        arrivals.setdefault(t['arrive'], []).append(t)     # tickets are already in id order
    escalations_at = {}
    for minute, ticket_id, new_priority in escalations:
        escalations_at.setdefault(minute, []).append((ticket_id, new_priority))

    duration = {t['id']: t['duration'] for t in tickets}
    free_at = [0] * num_agents          # the minute each agent is free again
    waiting = create_pq()
    records = []
    minute = 0
    while len(records) < len(tickets):
        # 1. arrivals, in order of id
        for t in arrivals.get(minute, []):
            pq_insert(waiting, t['id'], t['priority'])
        # 2. escalations, in the order listed; only for tickets still waiting
        for ticket_id, new_priority in escalations_at.get(minute, []):
            if pq_contains(waiting, ticket_id):
                pq_change_priority(waiting, ticket_id, new_priority)
        # 3. free agents, in number order, take the most urgent waiting ticket
        for agent in range(num_agents):
            if pq_is_empty(waiting):
                break
            if free_at[agent] <= minute:
                ticket_id, _ = pq_remove_min(waiting)
                records.append((ticket_id, minute, agent))
                free_at[agent] = minute + duration[ticket_id]
        minute += 1
    return records
