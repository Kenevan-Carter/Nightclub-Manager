from Employee import EmployeeDatabase
from Client import ClientDatabase
from Inventory import Inventory
from Event import Event
from datetime import datetime

def main():
    # (All of these automatically save to CSV these are only to test)
    # Employees
    emp_db = EmployeeDatabase()
    cli_db = ClientDatabase()
    inv = Inventory()
    # Everything Starts at 0:00AM AM
    test_event = Event(name="Midnight Madness",date=datetime(2025, 9, 22, 0, 0),capacity=10,ticket_price=15.00,vip_price=40.00)
    test_event.generate_list()
    

    minutes_since_midnight = 0
    x = True
    try:
        while x:
            print("\nWhat do you want to do?")
            print("  1) Add a random person to the correct queue")
            print("  2) Admit one from VIP and one from Regular")
            print("  3) Purchase a Drink ")
            print("  4) Random depart from Club")
            print("  5) Close Early")
            print("  6) Print Queue and People Inside ")
            choice = input("Enter choice (1/2/3/4/5): ").strip()

            if choice == "1":
                # Added person to queue
                person = test_event.add_random_to_queue()
                if person is not None:
                    print(f"{person.name} was added to the {person.type} Queue.")
                else:
                    print("Nobody was added to the list")
            elif choice == "2":
                # Try VIP first
                if len(test_event.vip_queue) > 0:
                    test_event.check_client_at_entry("VIP", minutes_since_midnight)
                # Then try Regular (only if capacity remains)
                elif len(test_event.regular_queue) > 0:
                    test_event.check_client_at_entry("Regular", minutes_since_midnight)

                print("Inside:", [c.name for c in test_event.inside_event])

            elif choice == "3":
                # Drink purchase ocurred
                inv.purchase_random_drink(test_event.inside_event)
            elif choice == "4":
                # Random Person Left
                "Calculate the amount of time the person spent inside and incriment variable to calculate average time"
                time_inside, client = test_event.random_leave_club(f"{minutes_since_midnight//60}:{minutes_since_midnight%60:02d}")
                if client!=None:
                    test_event.number_of_people_gone+=1
                    test_event.total_minutes_inside+=time_inside
                    print(f"{client.name} spent {time_inside} minutes inside")
            elif choice == "5":
                x = False
            elif choice =="6":
                test_event.print_queues()
                test_event.print_lists()
            else:
                print("Invalid choice. Please enter 1, 2, 3, 4, 5 or 6.")
            if minutes_since_midnight >= 360:
                # Shut down club at Midnight
                print("-------Club Closed!!!-------")
                x= False
            minutes_since_midnight+=5
            print(f"Current Time: {minutes_since_midnight//60}:{minutes_since_midnight%60:02d}AM")
    except KeyboardInterrupt:
        print("\nInterrupted. Exiting.")
    print(f"Money Spent on Staff: $250")
    print(f"Total Money Earned = {inv.money_total+ test_event.ticket_sales - (250)}")
    if(test_event.number_of_people_gone!=0):
        print(f"Average Time Spent = {(test_event.total_minutes_inside/test_event.number_of_people_gone)}")
    




if __name__ == "__main__":

    main()