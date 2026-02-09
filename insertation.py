import cx_Oracle
import pandas as pd
import numpy as np
csv_file = r"C:\Users\Acer\PycharmProjects\PythonProject\creditcard_engineered.csv"
df = pd.read_csv(csv_file)
conn = cx_Oracle.connect(user="zaur", password="123456", dsn="localhost:1521/FREEPDB1")
cursor = conn.cursor()
for table in ['transactions', 'accounts', 'customers']:
    cursor.execute(f"TRUNCATE TABLE {table}")
print("All tables truncated successfully")
cities = ['Baku','Ganja','Sumqayit','Shaki','Lankaran']
first_names = ['Elvin','Nijat','Tural','Murad','Ramin','Orkhan','Rafael','Elnur','Faiq','Kamran','Aysel','Leyla','Sevda','Nigar','Gunel','Aynur','Sabina','Fidan','Vusala','Rena']
last_names = ['Aliyev','Mammadov','Huseynov','Abdullayev','Quliyev','Ismayilov','Sadigov','Kerimov','Rustamov','Farzaliyev']
customer_data = []
for i in range(50):
    city = cities[i % len(cities)]
    first_name = np.random.choice(first_names)
    last_name = np.random.choice(last_names)
    email = f"user{i+1}@mail.com"
    phone = f"+994500000{i+1:02d}"
    dob = pd.to_datetime('1990-01-01')
    country = 'Azerbaijan'
    customer_data.append([i+1, first_name, last_name, email, phone, dob, city, country])
cursor.executemany("INSERT INTO customers (customer_id,first_name,last_name,email,phone,date_of_birth,city,country) VALUES (:1,:2,:3,:4,:5,:6,:7,:8)", customer_data)
print(f"Inserted {len(customer_data)} customers")
accounts_data = []
for i in range(50):
    accounts_data.append([i+1, i+1, f'checking_{i+1}', 1000.0])
cursor.executemany("INSERT INTO accounts (account_id,customer_id,account_type,balance) VALUES (:1,:2,:3,:4)", accounts_data)
print(f"Inserted {len(accounts_data)} accounts")
wanted_cols = ['Time','Amount','Class','Day','Is_business_hours','Is_late_night','Hour_of_day']
featured_cols = [col for col in wanted_cols if col in df.columns]
transactions_data = []
transaction_id = 1
np.random.seed(42)
for idx, row in df.iterrows():
    account_id = np.random.randint(1,51)
    transaction_row = [transaction_id] + [row[col] for col in featured_cols] + [account_id]
    transactions_data.append(transaction_row)
    transaction_id += 1
db_column_names = ['TRANSACTION_ID'] + [col.upper() for col in featured_cols] + ['ACCOUNT_ID']
bind_vars = ", ".join([f":{i+1}" for i in range(len(db_column_names))])
insert_sql = f"INSERT INTO transactions ({', '.join(db_column_names)}) VALUES ({bind_vars})"
batch_size = 500
for start in range(0, len(transactions_data), batch_size):
    batch = transactions_data[start:start+batch_size]
    cursor.executemany(insert_sql, batch)
    print(f"Inserted {min(start+batch_size, len(transactions_data))}/{len(transactions_data)}", end='\r')
conn.commit()
cursor.execute("SELECT COUNT(*) FROM customers")
print(f"\nCustomers: {cursor.fetchone()[0]}")
cursor.execute("SELECT COUNT(*) FROM accounts")
print(f"Accounts: {cursor.fetchone()[0]}")
cursor.execute("SELECT COUNT(*) FROM transactions")
print(f"Transactions: {cursor.fetchone()[0]}")
cursor.close()
conn.close()
print("All data successfully inserted into Oracle")
