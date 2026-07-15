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

print(f"Welcome back, {user_profile['name']}! Current savings: ${user_profile['total_savings']}")

# --- Log a new transaction ---
# transaction_type distinguishes spending from income on one shared record,
# instead of using separate fields/variables for each (same convention real
# bank/credit card statements use).
transaction_type = input("What type of transaction would you like to add? Spending or Income?")
transaction_type = transaction_type.upper().strip()  # normalize so "spending"/"Spending"/"SPENDING " all match
amount = float(input("How much was your transaction? $"))
category = input("What category would you like to add this transaction to? ")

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
if transaction_type == 'SPENDING':
    user_profile['total_savings'] = user_profile['total_savings'] - amount
elif transaction_type == 'INCOME':
    user_profile['total_savings'] = user_profile['total_savings'] + amount
else:
    print("Invalid transaction type. Savings not updated.")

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
