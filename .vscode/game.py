import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sqlite3

#print("SQLite imported successfully!")
#print(sqlite3.sqlite_version)


# 1.Connect to the database
connection = sqlite3.connect("customer_churn (1).db")


sql_query = """
    SELECT name
    FROM sqlite_master
    WHERE type = 'table';
"""

tables = pd.read_sql(sql_query, connection)

# create dataframe from each table
for table_name in tables['name']:
    df = pd.read_sql(f"SELECT * FROM {table_name}", connection)
    globals()[f"df_{table_name}"] = df
    print(f"Created DataFrame: df_{table_name}")

connection.close()

#Create DataFrame : df_db_customer
#Create DataFrame : df_db_subcription
#Create DataFrame : df_db_support

# Print table name and column name

connection = sqlite3.connect("customer_churn.db")

for table_name in tables['name']:
    print(f"\nTable Name: {table_name}")

    # Get col information
    columns_query = f"PRAGMA table_info({table_name});"
    columns = pd.read_sql(columns_query, connection)
    print("Columns:")
    print(columns['name'].tolist())

# close connection
connection.close()

# 2.Data cleaning
print(df_db_customer.head())
print(df_db_customer.tail())
print(df_db_customer.info())


#a.rename col - name into customer_name
#b. drop columns - interest and pincode
#c. change data type - dob
#d. data standradization -gender
#e. fix mixing value- country

#a.rename col - name into customer_name
print(df_db_customer.rename(columns ={'name':'customer_name'},inplace = True))

#b. drop columns - interest and pincode

#print(df_db_customer.drop(df_db_customer.columns[-2:], axis=1, inplace=True))
#print(df_db_customer.drop(df_db_customer.columns[6:], axis=1, inplace=True))


print(df_db_customer.drop(columns=['interests', 'pincode'], inplace=True ,errors='ignore'))
print(df_db_customer.head())



#c. change data type - dob
df_db_customer['dob'] = pd.to_datetime(df_db_customer['dob'])
#print(df_db_customer.dtypes)


#d. data standradization -gender
df_db_customer['gender'] = df_db_customer['gender'].replace({'Men': 'Male', 'Women': 'Female'})
print(df_db_customer['gender'].unique())


#e. fix mixing value- country
print(df_db_customer[df_db_customer['country'].isna()] )

print("My Python file is running successfully!")