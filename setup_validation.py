from pymongo import MongoClient

client = MongoClient("mongodb+srv://arslanaslam:passkey126@cluster0.du4iqch.mongodb.net/?appName=Cluster0")
db = client["banking_db"]

# Customers validation
db.command("collMod", "customers", validator={
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["first_name", "last_name", "email", "phone", "cnic"],
        "properties": {
            "first_name": {
                "bsonType": "string",
                "description": "First name is required"
            },
            "last_name": {
                "bsonType": "string",
                "description": "Last name is required"
            },
            "email": {
                "bsonType": "string",
                "description": "Email is required"
            },
            "phone": {
                "bsonType": "string",
                "description": "Phone is required"
            },
            "cnic": {
                "bsonType": "string",
                "description": "CNIC is required"
            }
        }
    }
}, validationLevel="moderate")
print("Customers validation set")

# Accounts validation
db.command("collMod", "accounts", validator={
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["account_number", "customer_id", "account_type", "balance", "status"],
        "properties": {
            "account_number": {
                "bsonType": "string",
                "description": "Account number is required"
            },
            "account_type": {
                "enum": ["savings", "current"],
                "description": "Must be savings or current"
            },
            "balance": {
                "bsonType": "double",
                "minimum": 0,
                "description": "Balance cannot be negative"
            },
            "status": {
                "enum": ["active", "inactive"],
                "description": "Must be active or inactive"
            }
        }
    }
}, validationLevel="moderate")
print("Accounts validation set")

# Transactions validation
db.command("collMod", "transactions", validator={
    "$jsonSchema": {
        "bsonType": "object",
        "required": ["transaction_id", "account_id", "transaction_type", "amount", "timestamp"],
        "properties": {
            "transaction_type": {
                "enum": ["deposit", "withdrawal", "transfer"],
                "description": "Must be deposit, withdrawal, or transfer"
            },
            "amount": {
                "bsonType": "double",
                "minimum": 0,
                "description": "Amount must be positive"
            }
        }
    }
}, validationLevel="moderate")
print("Transactions validation set")

print("\nAll validations applied successfully!")