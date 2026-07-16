import json
from datetime import datetime

BASE_CATEGORIES = [
    'Groceries', 'Food and Drink', 'Transportation', 'Bills', 'Entertainment', 'Personal Expenses',
]
CUSTOM_CATEGORY_CAP = 10

# --- User profile setup ---
# On the very first run, user_profile.json won't exist yet, so opening it in
# "r" mode raises FileNotFoundError. That's our signal to ask setup questions
# once and create the file. On every later run, this loads silently instead.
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
        'custom_categories' : [],
    }

user_profile.setdefault('custom_categories', [])

print(f"Welcome back, {user_profile['name']}! Current savings: ${user_profile['total_savings']:.2f}")

# --- Log a new transaction ---
# transaction_type distinguishes spending from income on one shared record,
# instead of using separate fields/variables for each (same convention real
# bank/credit card statements use). A numbered menu (instead of free text)
# makes an invalid type impossible to submit, so we catch it immediately
# instead of collecting the whole transaction first and rejecting it at the end.
print("\nWhat type of transaction would you like to add?")
print("1. Spending")
print("2. Income")

while True:
    try:
        type_choice = int(input("Enter the number: "))
        if type_choice == 1:
            transaction_type = 'SPENDING'
            break
        elif type_choice == 2:
            transaction_type = 'INCOME'
            break
        else:
            print("Please enter 1 or 2.")
    except ValueError:
        print("That's not a valid number — try again.")

# Reject more than 2 decimal places so stored amounts always match real currency.
while True:
    amount_input = input("How much was your transaction? $").strip()
    try:
        amount = float(amount_input)
        if round(amount, 2) != amount:
            print("Please enter an amount with at most 2 decimal places.")
            continue
        break
    except ValueError:
        print("That's not a valid number — try again.")

all_categories = BASE_CATEGORIES + user_profile['custom_categories']

can_add_category = len(user_profile['custom_categories']) < CUSTOM_CATEGORY_CAP

print("\nChoose a category:")
for i, cat in enumerate(all_categories):
    print(f"{i + 1}. {cat}")

add_new_option = len(all_categories) + 1
if can_add_category:
    print(f"{add_new_option}. Add a new category")

max_choice = add_new_option if can_add_category else len(all_categories)

while True:
    try:
        choice = int(input("Enter the number of your category: "))
        if 1 <= choice <= max_choice:
            break
        print(f"Please enter a number between 1 and {max_choice}.")
    except ValueError:
        print("That's not a valid number — try again.")

if can_add_category and choice == add_new_option:
    while True:
        new_category = input("Enter the name of your new category: ").strip()
        if new_category.lower() in [c.lower() for c in all_categories]:
            print("That category already exists — try a different name.")
        else:
            break
    user_profile['custom_categories'].append(new_category)
    category = new_category
else:
    category = all_categories[choice - 1]

# Ask for the date in one fixed, parseable format so later reports can reliably
# group transactions by month/year. Pressing Enter defaults to today; typing
# something that doesn't match the format re-prompts instead of crashing later.
while True:
    date_input = input("Enter the date (MM/DD/YYYY), or press Enter for today: ").strip()
    if date_input == "":
        date = datetime.now().strftime("%m/%d/%Y")
        break
    try:
        datetime.strptime(date_input, "%m/%d/%Y")
        date = date_input
        break
    except ValueError:
        print("That doesn't match MM/DD/YYYY — try again.")
description = input("What was this transaction for? ")

transaction = {
    'transaction_type' : transaction_type,
    'amount' : amount,
    'category' : category,
    'date' : date,
    'description' : description,
}

# --- Apply this transaction to total savings ---
# Runs on every transaction (not just first-time setup), so the profile file
# is re-saved unconditionally below, not inside the try/except above.
# transaction_type is guaranteed to be SPENDING or INCOME by the menu above,
# so no third case is possible here. Rounded to 2 decimals so tiny
# floating-point errors don't quietly accumulate across many transactions.
if transaction_type == 'SPENDING':
    user_profile['total_savings'] = round(user_profile['total_savings'] - amount, 2)
else:
    user_profile['total_savings'] = round(user_profile['total_savings'] + amount, 2)

if user_profile['total_savings'] < 0:
    print(f"Warning: your savings balance is now negative (${user_profile['total_savings']:.2f}).")

with open("user_profile.json", "w") as write_file:
    json.dump(user_profile, write_file, indent=4)

# --- Save the new transaction into transactions.json ---
# Unlike the profile, this file needs to grow every run: load whatever list
# already exists (or start empty on the first run), append the new
# transaction, then rewrite the whole file. JSON can't be appended to as raw
# text without breaking its structure, so the full list is rewritten each time.
try:
    with open("transactions.json", "r") as read_transactions:
        transaction_list = json.load(read_transactions)

except FileNotFoundError as e:
    transaction_list = []

transaction_list.append(transaction)
with open("transactions.json", "w") as write_file:
    json.dump(transaction_list, write_file, indent=4)

# --- Monthly spending-by-category report ---
# category_totals is an accumulator dict: category name -> running total.
# .get(key, 0) returns the existing total, or 0 if this category hasn't been
# seen yet, so a category's very first transaction doesn't need special-casing.
current_month = datetime.now().month
current_year = datetime.now().year

category_totals = {}

for t in transaction_list:
    t_date = datetime.strptime(t['date'], "%m/%d/%Y")
    if t['transaction_type'] == 'SPENDING' and t_date.month == current_month and t_date.year == current_year:
        category_totals[t['category']] = category_totals.get(t['category'], 0) + t['amount']

print("\nSpending by category this month:")
for cat, total in category_totals.items():
    print(f"  {cat}: ${total:.2f}")
