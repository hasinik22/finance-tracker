import json

money_earned = float(input("What is your monthly income? $"))       #update to ask only once unless usser wants to update
                                                              400     #and add weekly income option
total_savings = float(input("What is your current savings? $"))      #update to only ask user once
        #also add variable that updates savings (no user input needed) check notes
amount_spent = float(input("How much did you spend? $"))
category = input("What category would you like to add this spending to? ")
date = input("Enter today's date: ")           #update to scroll or calendar display
description = input("What was this spending for? ")       #update to optional input
#total_spent_weekly = float(input())        #check notes

finance_basics = {
    'amount_spent' : amount_spent,
    'category' : category,
    'date' : date,
    'description' : description,
    'money_earned' : money_earned,
    'total_savings' : total_savings,
    #'total_spent_weekly': total_spent_weekly,
}

try:
    with open("transactions.json", "w") as write_file:
        json.dump(finance_basics, write_file, indent=4)
    
    with open("transactions.json", "r") as new_transactions:
        loaded_data = json.load(new_transactions)
        
    print(loaded_data)
    
except FileNotFoundError as e:
    print(f"Details: {e}")