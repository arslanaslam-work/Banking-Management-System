from pymongo import MongoClient

client = MongoClient("mongodb+srv://arslanaslam:passkey126@cluster0.du4iqch.mongodb.net/?appName=Cluster0")
db = client["banking_db"]

# Customers indexes
db.customers.create_index("cnic", unique=True)
db.customers.create_index("email", unique=True)
print("Customers indexes created")

# Accounts indexes
db.accounts.create_index("account_number", unique=True)
db.accounts.create_index("customer_id")
print("Accounts indexes created")

# Transactions indexes
db.transactions.create_index("transaction_id", unique=True)
db.transactions.create_index("account_id")
db.transactions.create_index("timestamp")
print("Transactions indexes created")

print("\nAll indexes created successfully!")