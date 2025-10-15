import csv
import os
from pathlib import Path
from datetime import date

class Client:
    def __init__(self, id, name, age, type, time, status, allowance):
        self.id = id
        self.name = name
        self.age = age
        self.type = type
        self.time = time
        self.status = status
        self.allowance = int(allowance)
    def calculate_age(self):
        # print(self.age)
        # find the exact age of the Client
        birth_day, birth_month, birth_year = map(int, self.age.split('/'))
        today = date.today()
        years = today.year - birth_year - ((today.month, today.day) < (birth_month, birth_day))
        return years

class ClientDatabase:
    def __init__(self):
        self.clients = {}  
        #load contents from csv
        self.load_from_csv()  
    
    def add_client(self, id, name, age, type, time, status, allowance):
        """ Manually add client 
        Complexity: O(1)"""
        client = Client(id, name, age, type, time, status, allowance)
        self.clients[id] = client
        self.save_to_csv()  # save after each change
    
    def ban_client(self, id):
        """Function to set ban status to true
        Complexity: O(N)"""
        if id in self.clients:
            self.clients[id].status = "True"
            self.save_to_csv()
            print(f"Client {id} has been banned")
        else:
            print("User not found")
    
    def load_from_csv(self):
        """Load the csv to the dictionary database
        Complexity: O(N)"""
        if not os.path.exists("client.csv"):
            print("CSV file doesn't exist. Creating new one with headers...")
            # Create the CSV file with headers
            with open('client.csv', mode='w', newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "Age", "Type", "Time", "Status", "Allowance"])
            return

        #load into dictionary database
        with open('client.csv', mode='r', newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                client = Client(row["ID"], row["Name"], row["Age"], row["Type"], row["Time"], row["Status"], int(row["Allowance"]))
                #store the client in a dictionary using the id as the key
                self.clients[row["ID"]] = client
    
    def save_to_csv(self):
        """Every time a new client is added, you must save it to the csv
        Complexity: O(N)"""
        with open('client.csv', mode='w', newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Age", "Type", "Time", "Status", "Allowance"])
            
            for client in self.clients.values():
                writer.writerow([client.id, client.name, client.age, client.type, client.time, client.status, client.allowance])
    def print_database(self):
        """Complexity: O(N)"""
        for client in self.clients.values():
            print(f"ID: {client.id}, Name: {client.name}, Age: {client.age}, Type: {client.type}, Time: {client.time}, Status: {client.status}, Allowance: {client.allowance}")


