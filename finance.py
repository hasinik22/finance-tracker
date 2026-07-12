import json

#user_profile json file
try:
    with open("user_profile.json", "r") as profile_file:
        user_profile = json.load(profile_file)

except FileNotFoundError:
    name = input("What would you like to be called?")
    age = float(input("How old are you?"))
    income = float(input("What is your monthly income? $"))
    total_savings = float(input("What is your current savings? $"))

    user_profile = {
        'name' : name,
        'age' : age,
        'income' : income,
        'total_savings' : total_savings,
    }

    with open("user_profile.json", "w") as write_file:
        json.dump(user_profile, write_file, indent=4)

print(user_profile)

amount_spent = float(input("How much did you spend? $"))
category = input("What category would you like to add this spending to? ")
date = input("Enter today's date: ")
description = input("What was this spending for? ")

transaction = {
    'amount_spent' : amount_spent,
    'category' : category,
    'date' : date,
    'description' : description,
}

#transactions json file
try:
    with open("transactions.json", "w") as write_file:
        json.dump([transaction], write_file, indent=4)

    with open("transactions.json", "r") as new_transactions:
        loaded_data = json.load(new_transactions)

    print(loaded_data)

except FileNotFoundError as e:
    print(f"Details: {e}")
