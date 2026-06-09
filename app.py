from flask import Flask, render_template, request, redirect, url_for, flash
from pymongo import MongoClient
from bson.objectid import ObjectId
from datetime import datetime

app = Flask(__name__)
app.secret_key = "banking_secret_key"

# MongoDB Connection
client = MongoClient("mongodb+srv://arslanaslam:passkey126@cluster0.du4iqch.mongodb.net/?appName=Cluster0")
db = client["banking_db"]

# Collections
customers_col = db["customers"]
accounts_col = db["accounts"]
transactions_col = db["transactions"]

# Home Route
@app.route("/")
def index():
    total_customers = customers_col.count_documents({})
    total_accounts = accounts_col.count_documents({})
    total_transactions = transactions_col.count_documents({})
    
    return render_template("index.html", 
                           total_customers=total_customers,
                           total_accounts=total_accounts,
                           total_transactions=total_transactions)

# View All Customers
@app.route("/customers")
def customers():
    all_customers = list(customers_col.find())
    return render_template("customers.html", customers=all_customers)

# Add Customer
@app.route("/customers/add", methods=["GET", "POST"])
def add_customer():
    if request.method == "POST":
        customer = {
            "first_name": request.form["first_name"],
            "last_name": request.form["last_name"],
            "email": request.form["email"],
            "phone": request.form["phone"],
            "cnic": request.form["cnic"],
            "address": request.form["address"],
            "created_at": datetime.now()
        }
        customers_col.insert_one(customer)
        flash("Customer added successfully!", "success")
        return redirect(url_for("customers"))
    
    return render_template("add_customer.html")

# Delete Customer
@app.route("/customers/delete/<id>")
def delete_customer(id):
    customers_col.delete_one({"_id": ObjectId(id)})
    flash("Customer deleted successfully!", "danger")
    return redirect(url_for("customers"))


# View All Accounts
@app.route("/accounts")
def accounts():
    all_accounts = list(accounts_col.find())
    
    # Attach customer name to each account
    for account in all_accounts:
        customer = customers_col.find_one({"_id": ObjectId(account["customer_id"])})
        if customer:
            account["customer_name"] = customer["first_name"] + " " + customer["last_name"]
        else:
            account["customer_name"] = "Unknown"
    
    return render_template("accounts.html", accounts=all_accounts)

# Add Account
@app.route("/accounts/add", methods=["GET", "POST"])
def add_account():
    if request.method == "POST":
        # Generate account number
        last_account = accounts_col.find_one(sort=[("_id", -1)])
        if last_account and "account_number" in last_account:
            last_num = int(last_account["account_number"].split("-")[1])
            new_num = f"ACC-{last_num + 1}"
        else:
            new_num = "ACC-100001"
        
        account = {
            "account_number": new_num,
            "customer_id": request.form["customer_id"],
            "account_type": request.form["account_type"],
            "balance": float(request.form["balance"]),
            "status": "active",
            "created_at": datetime.now()
        }
        accounts_col.insert_one(account)
        flash("Account created successfully!", "success")
        return redirect(url_for("accounts"))
    
    all_customers = list(customers_col.find())
    return render_template("add_account.html", customers=all_customers)

# Delete Account
@app.route("/accounts/delete/<id>")
def delete_account(id):
    accounts_col.delete_one({"_id": ObjectId(id)})
    flash("Account deleted successfully!", "danger")
    return redirect(url_for("accounts"))

# View All Transactions
@app.route("/transactions")
def transactions():
    all_transactions = list(transactions_col.find().sort("timestamp", -1))
    
    # Attach account number to each transaction
    for txn in all_transactions:
        account = accounts_col.find_one({"_id": ObjectId(txn["account_id"])})
        if account:
            txn["account_number"] = account["account_number"]
        else:
            txn["account_number"] = "Unknown"
        
        # For transfers, get the destination account number
        if txn.get("to_account_id"):
            to_account = accounts_col.find_one({"_id": ObjectId(txn["to_account_id"])})
            txn["to_account_number"] = to_account["account_number"] if to_account else "Unknown"
    
    return render_template("transactions.html", transactions=all_transactions)

# Deposit
@app.route("/transactions/deposit", methods=["GET", "POST"])
def deposit():
    if request.method == "POST":
        account_id = request.form["account_id"]
        amount = float(request.form["amount"])
        
        # Update balance
        accounts_col.update_one(
            {"_id": ObjectId(account_id)},
            {"$inc": {"balance": amount}}
        )
        
        # Generate transaction ID
        txn_count = transactions_col.count_documents({})
        txn_id = f"TXN-{200001 + txn_count}"
        
        # Log transaction
        transaction = {
            "transaction_id": txn_id,
            "account_id": account_id,
            "transaction_type": "deposit",
            "amount": amount,
            "to_account_id": None,
            "description": request.form.get("description", "Cash deposit"),
            "timestamp": datetime.now()
        }
        transactions_col.insert_one(transaction)
        flash(f"Rs. {amount:,.2f} deposited successfully!", "success")
        return redirect(url_for("transactions"))
    
    all_accounts = list(accounts_col.find({"status": "active"}))
    return render_template("deposit.html", accounts=all_accounts)

# Withdraw
@app.route("/transactions/withdraw", methods=["GET", "POST"])
def withdraw():
    if request.method == "POST":
        account_id = request.form["account_id"]
        amount = float(request.form["amount"])
        
        # Check balance
        account = accounts_col.find_one({"_id": ObjectId(account_id)})
        if account["balance"] < amount:
            flash("Insufficient balance!", "danger")
            return redirect(url_for("withdraw"))
        
        # Update balance
        accounts_col.update_one(
            {"_id": ObjectId(account_id)},
            {"$inc": {"balance": -amount}}
        )
        
        # Generate transaction ID
        txn_count = transactions_col.count_documents({})
        txn_id = f"TXN-{200001 + txn_count}"
        
        # Log transaction
        transaction = {
            "transaction_id": txn_id,
            "account_id": account_id,
            "transaction_type": "withdrawal",
            "amount": amount,
            "to_account_id": None,
            "description": request.form.get("description", "Cash withdrawal"),
            "timestamp": datetime.now()
        }
        transactions_col.insert_one(transaction)
        flash(f"Rs. {amount:,.2f} withdrawn successfully!", "success")
        return redirect(url_for("transactions"))
    
    all_accounts = list(accounts_col.find({"status": "active"}))
    return render_template("withdraw.html", accounts=all_accounts)

# Transfer with Transaction (Concurrency Control)
@app.route("/transactions/transfer", methods=["GET", "POST"])
def transfer():
    if request.method == "POST":
        from_id = request.form["from_account_id"]
        to_id = request.form["to_account_id"]
        amount = float(request.form["amount"])

        if from_id == to_id:
            flash("Cannot transfer to the same account!", "danger")
            return redirect(url_for("transfer"))

        # Check balance
        from_account = accounts_col.find_one({"_id": ObjectId(from_id)})
        if from_account["balance"] < amount:
            flash("Insufficient balance!", "danger")
            return redirect(url_for("transfer"))

        # Multi-document transaction for atomicity
        session = client.start_session()
        try:
            session.start_transaction()

            accounts_col.update_one(
                {"_id": ObjectId(from_id)},
                {"$inc": {"balance": -amount}},
                session=session
            )
            accounts_col.update_one(
                {"_id": ObjectId(to_id)},
                {"$inc": {"balance": amount}},
                session=session
            )

            # Generate transaction ID
            txn_count = transactions_col.count_documents({})
            txn_id = f"TXN-{200001 + txn_count}"

            transactions_col.insert_one({
                "transaction_id": txn_id,
                "account_id": from_id,
                "transaction_type": "transfer",
                "amount": amount,
                "to_account_id": to_id,
                "description": request.form.get("description", "Fund transfer"),
                "timestamp": datetime.now()
            }, session=session)

            session.commit_transaction()
            flash(f"Rs. {amount:,.2f} transferred successfully!", "success")

        except Exception as e:
            session.abort_transaction()
            flash(f"Transfer failed: {str(e)}", "danger")

        finally:
            session.end_session()

        return redirect(url_for("transactions"))

    all_accounts = list(accounts_col.find({"status": "active"}))
    return render_template("transfer.html", accounts=all_accounts)

# Edit Customer
@app.route("/customers/edit/<id>", methods=["GET", "POST"])
def edit_customer(id):
    if request.method == "POST":
        customers_col.update_one(
            {"_id": ObjectId(id)},
            {"$set": {
                "first_name": request.form["first_name"],
                "last_name": request.form["last_name"],
                "email": request.form["email"],
                "phone": request.form["phone"],
                "cnic": request.form["cnic"],
                "address": request.form["address"]
            }}
        )
        flash("Customer updated successfully!", "success")
        return redirect(url_for("customers"))
    
    customer = customers_col.find_one({"_id": ObjectId(id)})
    return render_template("edit_customer.html", customer=customer)

# Aggregation - Account Summary
@app.route("/reports")
def reports():
    # Total deposits, withdrawals, transfers by type
    txn_summary = list(transactions_col.aggregate([
        {
            "$group": {
                "_id": "$transaction_type",
                "total_amount": {"$sum": "$amount"},
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]))

    # Top 3 accounts by balance
    top_accounts = list(accounts_col.aggregate([
        {"$match": {"status": "active"}},
        {"$sort": {"balance": -1}},
        {"$limit": 3},
        {
            "$project": {
                "account_number": 1,
                "balance": 1,
                "account_type": 1
            }
        }
    ]))

    # Total balance across all accounts
    total_balance = list(accounts_col.aggregate([
        {
            "$group": {
                "_id": None,
                "total": {"$sum": "$balance"}
            }
        }
    ]))
    total = total_balance[0]["total"] if total_balance else 0

    return render_template("reports.html",
                           txn_summary=txn_summary,
                           top_accounts=top_accounts,
                           total_balance=total)


if __name__ == "__main__":
    app.run(debug=True)