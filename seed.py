from pymongo import MongoClient
from datetime import datetime, timedelta
import random

client = MongoClient("mongodb+srv://arslanaslam:passkey126@cluster0.du4iqch.mongodb.net/?appName=Cluster0")
db = client["banking_db"]

customers_col = db["customers"]
accounts_col = db["accounts"]
transactions_col = db["transactions"]

# Clear existing data
customers_col.delete_many({})
accounts_col.delete_many({})
transactions_col.delete_many({})

# Sample Customers
customers = [
    {"first_name": "Ali", "last_name": "Khan", "email": "ali.khan@email.com", "phone": "03001234567", "cnic": "3520112345678", "address": "Lahore, Pakistan", "created_at": datetime(2026, 1, 15)},
    {"first_name": "Sara", "last_name": "Ahmed", "email": "sara.ahmed@email.com", "phone": "03119876543", "cnic": "3520298765432", "address": "Karachi, Pakistan", "created_at": datetime(2026, 2, 10)},
    {"first_name": "Usman", "last_name": "Malik", "email": "usman.malik@email.com", "phone": "03215556789", "cnic": "3520356789012", "address": "Islamabad, Pakistan", "created_at": datetime(2026, 3, 5)},
    {"first_name": "Ayesha", "last_name": "Siddiqui", "email": "ayesha.s@email.com", "phone": "03331112233", "cnic": "3520411223344", "address": "Rawalpindi, Pakistan", "created_at": datetime(2026, 3, 20)},
    {"first_name": "Hassan", "last_name": "Raza", "email": "hassan.raza@email.com", "phone": "03451234321", "cnic": "3520543214321", "address": "Faisalabad, Pakistan", "created_at": datetime(2026, 4, 1)},
]

inserted_customers = customers_col.insert_many(customers)
customer_ids = inserted_customers.inserted_ids
print(f"Inserted {len(customer_ids)} customers")

# Sample Accounts
accounts = [
    {"account_number": "ACC-100001", "customer_id": str(customer_ids[0]), "account_type": "savings", "balance": 75000.00, "status": "active", "created_at": datetime(2026, 1, 15)},
    {"account_number": "ACC-100002", "customer_id": str(customer_ids[1]), "account_type": "current", "balance": 120000.00, "status": "active", "created_at": datetime(2026, 2, 10)},
    {"account_number": "ACC-100003", "customer_id": str(customer_ids[2]), "account_type": "savings", "balance": 45000.00, "status": "active", "created_at": datetime(2026, 3, 5)},
    {"account_number": "ACC-100004", "customer_id": str(customer_ids[3]), "account_type": "savings", "balance": 200000.00, "status": "active", "created_at": datetime(2026, 3, 20)},
    {"account_number": "ACC-100005", "customer_id": str(customer_ids[4]), "account_type": "current", "balance": 30000.00, "status": "active", "created_at": datetime(2026, 4, 1)},
]

inserted_accounts = accounts_col.insert_many(accounts)
account_ids = inserted_accounts.inserted_ids
print(f"Inserted {len(account_ids)} accounts")

# Sample Transactions
transactions = [
    {"transaction_id": "TXN-200001", "account_id": str(account_ids[0]), "transaction_type": "deposit", "amount": 50000.00, "to_account_id": None, "description": "Initial deposit", "timestamp": datetime(2026, 1, 15)},
    {"transaction_id": "TXN-200002", "account_id": str(account_ids[1]), "transaction_type": "deposit", "amount": 120000.00, "to_account_id": None, "description": "Salary credit", "timestamp": datetime(2026, 2, 12)},
    {"transaction_id": "TXN-200003", "account_id": str(account_ids[0]), "transaction_type": "withdrawal", "amount": 15000.00, "to_account_id": None, "description": "ATM withdrawal", "timestamp": datetime(2026, 2, 20)},
    {"transaction_id": "TXN-200004", "account_id": str(account_ids[2]), "transaction_type": "deposit", "amount": 45000.00, "to_account_id": None, "description": "Cash deposit", "timestamp": datetime(2026, 3, 6)},
    {"transaction_id": "TXN-200005", "account_id": str(account_ids[1]), "transaction_type": "transfer", "amount": 25000.00, "to_account_id": str(account_ids[0]), "description": "Rent payment", "timestamp": datetime(2026, 3, 15)},
    {"transaction_id": "TXN-200006", "account_id": str(account_ids[3]), "transaction_type": "deposit", "amount": 200000.00, "to_account_id": None, "description": "Business income", "timestamp": datetime(2026, 3, 22)},
    {"transaction_id": "TXN-200007", "account_id": str(account_ids[4]), "transaction_type": "deposit", "amount": 30000.00, "to_account_id": None, "description": "Freelance payment", "timestamp": datetime(2026, 4, 2)},
    {"transaction_id": "TXN-200008", "account_id": str(account_ids[0]), "transaction_type": "deposit", "amount": 40000.00, "to_account_id": None, "description": "Online transfer received", "timestamp": datetime(2026, 4, 10)},
]

transactions_col.insert_many(transactions)
print(f"Inserted {len(transactions)} transactions")

print("\nSeed data inserted successfully!")