import csv
import random
class Drink:
    def __init__(self, drink_name, volume, price_per_bottle, price_per_glass, alcohol_percentage, ounces_per_glass, ounces_per_bottle):
        self.drink_name = drink_name
        self.volume = int(volume)                       # qty in stock (int)
        self.price_per_bottle = float(price_per_bottle)
        self.price_per_glass = float(price_per_glass)
        self.alcohol_percentage = float(alcohol_percentage)
        self.ounces_per_glass = float(ounces_per_glass)
        self.ounces_per_bottle = float(ounces_per_bottle)
class Inventory:

    # Accept legacy spellings/cases on load

    def __init__(self):
        self.inventory = {}
        self.load_stock()
        self.money_total= 0

    def load_stock(self):
        """Load stock from csv
        Complexity: O(N)"""

        with open("inventory.csv", mode="r", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # load drink from the inventory csv and store it in the dictionary
                drink = Drink(row["Drink_name"], row["Volume"], row["Price_per_bottle"], row["Price_per_glass"], row["Alcohol_Percentage"], row["Ounces_per_glass"], row["Ounces_per_bottle"])
                self.inventory[row["Drink_name"]]= drink
            return

    def add_drink(self, drink_name, volume, price_per_bottle, price_per_glass, alcohol_percentage,opg,opb):
        """Manually add drink to the database
        Complexity: O(1)"""
        self.inventory[drink_name] = Drink(
            drink_name, volume, price_per_bottle, price_per_glass, alcohol_percentage,opg,opb
        )
        self.save_to_csv()
    
    def purchase_random_drink(self,inside_event):
        """Function that randomly adds a drink to the database
        Complexity: O(N)"""
        if len(inside_event)==0:
            print("Sombody must enter the club to purchase a Drink")
            return
        # select a random person inside of the event to purchase a drink
        client = random.choice(inside_event)
        name = random.choice(list(self.inventory))
        drink = self.inventory[name]
        choices = ["GLASS","GLASS","GLASS","GLASS","GLASS","GLASS","BOTTLE"]
        type = random.choice(choices)
        if type =="GLASS":
            if client.allowance>=1:
                print("This is included with the ticket ")
                client.allowance-=1
                self.inventory[name].volume -= drink.ounces_per_glass
                return
            else:
                self.inventory[name].volume -= drink.ounces_per_glass
                self.money_total += drink.price_per_glass
                print(f"Glass of {name} sold for {drink.price_per_glass}. Total Money earned so far = {self.money_total}")
                return
        else :
            if client.allowance>=1:
                print("The bottle is NOT included with the ticket.")
            self.inventory[name].volume -= drink.ounces_per_bottle
            self.money_total += drink.price_per_bottle
            print(f"Bottle of {name} sold for {drink.price_per_bottle}. Total Money earned so far = {self.money_total}")
            return
        
            

            


    def save_to_csv(self):
        """Save contents to csv
        Complexity: O(N)"""
        with open(self.csv_path, mode='w', newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Drink_name", "Volume", "Price_per_bottle", "Price_per_glass", "Alcohol_Percentage", "Ounces_per_glass", "Ounces_per_bottle"])
            for drink in self.inventory.values():
                writer.writerow(drink.to_row())
    def print_inventory(self):
        """Complexity: O(N)"""
        for drink in self.inventory.values():
            print(drink.drink_name)
