import csv
import os
from pathlib import Path

class Employee:
    def __init__(self, id, name, role, salary, time):
        self.id = id
        self.name = name
        self.role= role
        self.salary = salary
        self.time = time

class EmployeeDatabase:
    def __init__(self):
        self.employees = {}  
        #load contents from csv
        self.load_from_csv()  
    
    def add_employee(self, id, name, role, salary, time):
        """ Manually add employee 
        Complexity: O(1)"""
        # create client object and store it in 
        employee = Employee(id, name, role, salary, time)
        self.employees[id] = employee
        self.save_to_csv()  # save after each change
    
    def load_from_csv(self):
        """Load the csv to the dictionary database
        Complexity: O(N)"""
        if not os.path.exists("employee.csv"):
            print("CSV file doesn't exist. Creating new one with headers...")
            # Create the CSV file with headers
            with open('employee.csv', mode='w', newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "Role", "Salary", "Time"])
            return

        #load into dictionary database
        with open('employee.csv', mode='r', newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                employee = Employee(row["ID"], row["Name"], row["Role"], row["Salary"], row["Time"])
                #store the client in a dictionary using the id as the key
                self.employees[row["ID"]] = employee
    
    def save_to_csv(self):
        """Every time a new employee is added, you must save it to the csv
        Complexity: O(N)"""
        # save current database to csv file 
        with open('employee.csv', mode='w', newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Role", "Salary", "Time"])
            
            for employee in self.employees.values():
                writer.writerow([employee.id, employee.name, employee.role, employee.salary, employee.time])
    def print_database(self):
        """Complexity: O(N)"""
        for employee in self.employees.values():
            print(f"ID: {employee.id}, Name: {employee.name}, Role: {employee.role}, Salary: {employee.salary}, Time: {employee.time}")
