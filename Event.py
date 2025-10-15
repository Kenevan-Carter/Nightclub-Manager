from collections import deque
import csv
import random
from Client import ClientDatabase

class Event:
    def __init__(self,name,date,capacity,ticket_price,vip_price):
        self.name = name
        self.date = date
        self.capacity = int(capacity)
        self.ticket_price = int(ticket_price)
        self.vip_price = int(vip_price)

        self.total_minutes_inside=0
        self.number_of_people_gone=0
        self.ticket_sales = 0
        self.regular_list={}
        self.vip_list={}
        self.vip_queue = deque()
        self.regular_queue = deque()
        self.inside_event=[]

    def generate_list(self):
        """ generate a random list of clients from the csv
        Complexity: O(N)     """
        cdb = ClientDatabase()
        client_ids=[]
        with open("client.csv", mode = "r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # O(N) compexity 
                client_ids.append(row["ID"])

        nums = list(range(len(client_ids)))
        random.shuffle(nums) # this function has an   O(N) compexity 

        # print("People to be added to the list:")
        #set the amount of people on the list to the capacity of the event
        for i in range(self.capacity):
            # O(N) compexity 

            # print(f'    {client_ids[nums[i]]}   ')
            client = cdb.clients.get(str(client_ids[nums[i]])) 
            if client.type == "VIP":
                self.vip_list[client_ids[nums[i]]]=client
                # rint("Added to VIP list")
            else:
                self.regular_list[client_ids[nums[i]]]=client
                # print("Added to Regular list")
    def add_random_to_queue(self):
        """ pick a random client from both vip and regular lists and add to the queue 
        Complexity: O(N) """
        # pool together both of the lists
        pool = []
        # extend both lists into the combined pool
        if self.vip_list:
            # O(N) compexity 
            pool.extend(self.vip_list.items())
        if self.regular_list:
            # O(N) compexity 
            pool.extend(self.regular_list.items())
        # check if pool is empty
        if not pool:
            print("No one left on the lists to queue.")
            return None


        #randomly choose a client from the pool
        client_id, client = random.choice(pool)

        if client.type == "VIP":
            self.vip_queue.append(client)
            del self.vip_list[client_id]       # remove so they can’t be picked again
            print(f"Queued to VIP: {client.name})")
        else:
            self.regular_queue.append(client)
            del self.regular_list[client_id]   # remove so they can’t be picked again
            print(f"Queued to Regular: {client.name}")

        return client

    def check_client_at_entry(self,list_name,time):
        """Check if the client can enter given a ban status.
        Complexity: O(1)"""
        if len(self.inside_event)>=self.capacity:
            print("At Capacity... Must wait for someone to leave before entry")
            return
        # Allow or deny person to entry into the event.
        if list_name == "VIP":
            try:
                client = self.vip_queue.popleft()
            except:
                print("Nobody is in the VIP Line")
                return
            if client.type != "VIP":
                # ban client if they try to enter VIP and do not have the status
                client.status=True
                return
            else:
                if client.status == True:
                    print(f"Denying access to {client.name} as they are BANNED")
                    # print(client.status)
                    return
                if client.calculate_age()<18:
                    print("Underage client attempted to enter the club.")
                    return
                self.ticket_sales+=self.vip_price
                client.time=(f"{time//60}:{time%60:02d}")
                self.inside_event.append(client)
        else: # Regular client
            try:
                client = self.regular_queue.popleft()
            except:
                print("Nobody is in the Regular Line")
                return
            if client.status == True:
                # check if banned
                print(f"Denying access to {client.name} as they are BANNED")
                return
            if client.calculate_age()<18:
                print("Underage client attempted to enter the club.")
                return
            self.ticket_sales+=self.ticket_price
            client.time=(f"{time//60}:{time%60:02d}")
            self.inside_event.append(client)
    def random_leave_club(self, time):
        """Pick a random person to leave the club. Also calculate the time spent inside
        Complexity: O(N)"""
        # Error catching
        if not self.inside_event:
            print("No one is inside.")
            return 0, None
        # randomly select person inside event
        client = random.choice(self.inside_event)
        # max complexoty = O(N)
        self.inside_event.remove(client)  
        time_inside_minutes = self.calculate_time_spent(client.time, time)
        print(f"Client spent {time_inside_minutes} minutes inside the club")
        return time_inside_minutes, client

    
    def time_to_minutes(self, time_str):
        """Convert time string in format "h:mm" to total minutes"""
        hours, minutes = map(int, time_str.split(':'))
        return hours * 60 + minutes

    def calculate_time_spent(self, start_time, end_time):
        """Calculate minutes spent between start_time and end_time"""
        start_minutes = self.time_to_minutes(start_time)
        end_minutes = self.time_to_minutes(end_time)
        return end_minutes - start_minutes
            
        
    


    def print_queues(self):
        print("----People Waiting in VIP Line----")
        for client in self.vip_queue:
            print(client.name)
        print("----People Waiting in Regular Line----")
        for client in self.regular_queue:
            print(client.name)

            
    def print_lists(self):
        """Print the entirety of the event list
        Complexity: O(N)"""
        #print the contents of the Regular vs VIP List
        print("----Clients in VIP List:----")
        for client in self.vip_list:
            print(f"{client}")

        print("----Clients in Regular List:----")
        for client in self.regular_list:
            print(f"{client}")
