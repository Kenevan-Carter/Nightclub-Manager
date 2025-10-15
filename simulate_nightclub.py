import time
import random
from datetime import datetime

from Employee import EmployeeDatabase
from Client import ClientDatabase
from Inventory import Inventory
from Event import Event

# =========================
# ===== EDITABLE HEADER ===
# =========================
EVENT_NAME = "Midnight Madness"
EVENT_DATE = datetime(2025, 9, 22, 0, 0)
CAPACITY = 25
TICKET_PRICE = 15.00
VIP_PRICE = 40.00

# Simulation pacing
REAL_SECONDS_PER_TICK = 2     # every 2 seconds...
SIM_MINUTES_PER_TICK = 5         # ...advance 5 simulated minutes

# Club hours (in simulated minutes since midnight)
OPEN_MINUTES = 0                 # 00:00
CLOSE_MINUTES = 360              # 06:00 -> change as you like

# Event mix (weights for random choice per tick)
WEIGHT_ADD_TO_QUEUE   = 0.40
WEIGHT_ADMIT          = 0.30
WEIGHT_PURCHASE_DRINK = 0.20
WEIGHT_RANDOM_LEAVE   = 0.10

# Logging verbosity
PRINT_SNAPSHOT_EVERY_N_TICKS = 4  # print inside/queues every N ticks (set 0 to disable)
# =========================


def admit_one_or_two(test_event, minutes_since_midnight):
    """
    Try to admit up to one VIP, then one Regular (capacity permitting).
    Returns True if anyone was admitted.
    """
    admitted = False

    # Attempt VIP first
    if len(test_event.vip_queue) > 0:
        ok = test_event.check_client_at_entry("VIP", minutes_since_midnight)
        admitted = bool(ok) or admitted

    # Attempt Regular next (if capacity still allows)
    if len(test_event.regular_queue) > 0 and len(test_event.inside_event) < test_event.capacity:
        ok = test_event.check_client_at_entry("Regular", minutes_since_midnight)
        admitted = bool(ok) or admitted

    if not admitted:
        print("No one admitted (queues empty or at capacity).")
    return admitted


def random_depart(test_event, minutes_since_midnight):
    if not test_event.inside_event:
        print("No one inside to leave.")
        return False

    sim_time_str = f"{minutes_since_midnight//60}:{minutes_since_midnight%60:02d}"
    time_inside, client = test_event.random_leave_club(sim_time_str)
    if client is None:
        return False

    test_event.number_of_people_gone += 1
    test_event.total_minutes_inside += time_inside
    print(f"{client.name} spent {time_inside} minutes inside (departed).")
    return True


def add_to_queue(test_event):
    person = test_event.add_random_to_queue()
    if person is not None:
        print(f"{person.name} was added to the {person.type} Queue.")
        return True
    print("Nobody was added to the queue (lists exhausted).")
    return False


def purchase_drink(inv, test_event):
    if not test_event.inside_event:
        print("No one inside to purchase a drink.")
        return False
    inv.purchase_random_drink(test_event.inside_event)
    return True


def print_snapshot(test_event, minutes_since_midnight):
    print("\n---- Snapshot ----")
    print(f"Time: {minutes_since_midnight//60}:{minutes_since_midnight%60:02d}")
    print(f"Inside ({len(test_event.inside_event)}/{test_event.capacity}):",
          [c.name for c in test_event.inside_event])
    print(f"VIP Queue ({len(test_event.vip_queue)}):",
          [c.name for c in list(test_event.vip_queue)[:8]] + (["..."] if len(test_event.vip_queue) > 8 else []))
    print(f"Regular Queue ({len(test_event.regular_queue)}):",
          [c.name for c in list(test_event.regular_queue)[:8]] + (["..."] if len(test_event.regular_queue) > 8 else []))
    print(f"Ticket Sales: {test_event.ticket_sales}")
    print("------------------\n")

def evacuate_all(test_event, minutes_since_midnight):
    """
    Force everyone inside to leave at closing time.
    Updates number_of_people_gone and total_minutes_inside.
    """
    if not test_event.inside_event:
        print("No one left inside at closing.")
        return

    sim_time_str = f"{minutes_since_midnight//60}:{minutes_since_midnight%60:02d}"
    print("\n--- Evacuating everyone at closing ---")
    # Pop from the end to avoid O(n^2) remove
    while test_event.inside_event:
        client = test_event.inside_event.pop()
        # Safety: if client.time missing, assume they entered at 0:00
        start_time = getattr(client, "time", "0:00")
        time_inside = test_event.calculate_time_spent(start_time, sim_time_str)
        test_event.number_of_people_gone += 1
        test_event.total_minutes_inside += time_inside
        print(f"{client.name} exits after {time_inside} minutes.")

def main():
    # Init DBs (as in your test script)
    emp_db = EmployeeDatabase()
    cli_db = ClientDatabase()
    inv = Inventory()

    # Create and seed the Event
    test_event = Event(
        name=EVENT_NAME,
        date=EVENT_DATE,
        capacity=CAPACITY,
        ticket_price=TICKET_PRICE,
        vip_price=VIP_PRICE
    )
    test_event.generate_list()

    minutes_since_midnight = OPEN_MINUTES
    tick = 0

    print(f"=== Starting Event: {EVENT_NAME} | Capacity={CAPACITY} | "
          f"Ticket={TICKET_PRICE} | VIP={VIP_PRICE} ===")

    try:
        while minutes_since_midnight < CLOSE_MINUTES:
            tick += 1
            print(f"\n=== TICK {tick} | {minutes_since_midnight//60}:{minutes_since_midnight%60:02d} ===")

            # Choose one random action, weighted
            action = random.choices(
                population=["add_queue", "admit", "drink", "leave"],
                weights=[WEIGHT_ADD_TO_QUEUE, WEIGHT_ADMIT, WEIGHT_PURCHASE_DRINK, WEIGHT_RANDOM_LEAVE],
                k=1
            )[0]

            if action == "add_queue":
                # If lists are exhausted and queues are empty, try to admit or do a drink/leave to keep things moving
                added = add_to_queue(test_event)
                if not added and (len(test_event.vip_queue) or len(test_event.regular_queue)):
                    # try an admit if someone is queued
                    admit_one_or_two(test_event, minutes_since_midnight)

            elif action == "admit":
                admitted = admit_one_or_two(test_event, minutes_since_midnight)
                if not admitted:
                    # If no one to admit, try adding to queue to keep flow
                    add_to_queue(test_event)

            elif action == "drink":
                ok = purchase_drink(inv, test_event)
                if not ok:
                    # fall back to adding some people to the queue
                    add_to_queue(test_event)

            elif action == "leave":
                ok = random_depart(test_event, minutes_since_midnight)
                if not ok:
                    # no one inside -> add someone to queue
                    add_to_queue(test_event)

            # Periodic snapshot
            if PRINT_SNAPSHOT_EVERY_N_TICKS and tick % PRINT_SNAPSHOT_EVERY_N_TICKS == 0:
                print_snapshot(test_event, minutes_since_midnight)

            # Advance time
            minutes_since_midnight += SIM_MINUTES_PER_TICK
            print(f"Sim Time -> {minutes_since_midnight//60}:{minutes_since_midnight%60:02d}")

            # Close if capacity reached and nobody can leave? (Optional—currently we only close by time)
            if minutes_since_midnight >= CLOSE_MINUTES:
                print("\n------- Club Closed (time) -------")
                # Ensure everyone leaves at closing
                close_time = min(minutes_since_midnight, CLOSE_MINUTES)
                evacuate_all(test_event, close_time)
                break

            # Real time pacing
            time.sleep(REAL_SECONDS_PER_TICK)

    except KeyboardInterrupt:
        print("\nInterrupted. Closing early...")

    # Final summary
    print("\n========== SUMMARY ==========")
    print(f"Tickets Revenue: {test_event.ticket_sales:.2f}")
    print(f"Bar Revenue:     {inv.money_total:.2f}")
    print(f"Total Revenue:   {inv.money_total + test_event.ticket_sales:.2f}")
    if test_event.number_of_people_gone > 0:
        avg_time = test_event.total_minutes_inside / test_event.number_of_people_gone
        print(f"Avg Time Inside: {avg_time:.1f} minutes "
              f"({test_event.number_of_people_gone} departures)")
    else:
        print("Avg Time Inside: n/a (nobody left)")
    print("==============================")

if __name__ == "__main__":
    main()
