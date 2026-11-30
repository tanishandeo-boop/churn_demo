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

print("TABLE NAMES:", tables['name'].tolist())

#Create DataFrame : df_db_customer
#Create DataFrame : df_db_subcription
#Create DataFrame : df_db_support

# Print table name and column name

connection = sqlite3.connect("customer_churn (1).db")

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
print(df_db_customer[df_db_customer['country'].isna()] ) # withnull value in country col

# country and state - unique value pair
# Creating state → country map from non-null rows
state_country_mapping = df_db_customer.dropna(subset=['country']).set_index('state')['country'].to_dict()

# Fill the missing country using State
df_db_customer['country'] = df_db_customer['country'].fillna(df_db_customer['state'].map(state_country_mapping))

print(df_db_customer[df_db_customer['country'].isna()]) # no null value in country col




## Subscription table

print(df_db_subscription.head()) # subscription table
print(df_db_subscription.info())

# change data type to date - subscription_start_date , renewal_date, cancellation_date']
date_col = ['subscription_start_date', 'renewal_date', 'cancellation_date']

df_db_subscription[date_col] = df_db_subscription[date_col].apply(pd.to_datetime)
print(df_db_subscription.info())

print(df_db_support.head()) # support table
print(df_db_support.info())

# drop columns
df_db_support.drop(columns=['col_1', 'comment'], inplace=True)
# change data type to date - complaint_date
df_db_support['complaint_date'] = pd.to_datetime(df_db_support['complaint_date'])
print(df_db_support.info())


#3. Feature Engineering & Data Analysis
#Create a new col

# create a new col using existing col - churn flag
# Customer is churned if cancellation_date is not null
df_db_subscription['churn_flag'] = np.where(df_db_subscription['cancellation_date'].notnull(), 1, 0)
print(df_db_subscription.head())

#Merge Dataframes - JOINs

# first fix support table duplicates then merge
# Note: while merging df's always check the shape before and after
df = (df_db_subscription
            .merge(df_db_customer, on = 'customerid', how= 'left')
            .merge(df_db_support, on = 'customerid', how= 'left') )

print(df_db_subscription.shape)

print(df.shape)

print('df_db_subscription unique value:', df_db_subscription['customerid'].nunique())
print('df_db_customer unique value:', df_db_customer['customerid'].nunique())
print('df_db_support unique value:', df_db_support['customerid'].nunique())
print('df_db_support all value:', df_db_support['customerid'].size)

print(df_db_support)

df_db_support['complaint_count'] = df_db_support.groupby('customerid')['customerid'].transform('count')
df_db_support = df_db_support.sort_values('complaint_date').drop_duplicates('customerid', keep='last')
print(df_db_support['customerid'].size)

# merge df
df = (df_db_subscription
            .merge(df_db_customer, on = 'customerid', how= 'left')
            .merge(df_db_support, on = 'customerid', how= 'left') )
print(df.shape)

##Export dataframe

# export dataframe to csv file
print(df.to_csv('exported_churn_data.csv', index=False))

## Data Analysis

# 1. Churn Rate
churn_rate = df['churn_flag'].mean()*100
print("Churn Rate = ", round(churn_rate,2), "%")

# 2. Retenion Rate
retention_rate = 100 - churn_rate
print("Retention Rate = ", round(retention_rate,2), "%")

# 3. Churn by Plan type
churn_by_plan = (df.groupby('plan_type')['churn_flag'].mean().mul(100).round(2).reset_index())
print(churn_by_plan)

# 4 a. Churn by state + sum(revenue) & count of users -- home work **
# 4 b. Churn by subscription type + sum(revenue) & count of users -- home work **

# 5. ARPU - Avg Revenue per user
arpu = df['monthly_charges'].mean()
print('ARPU = ', round(arpu,2))


# 6. Avg Customer Tenure
# count of days users has used our service : cancellation date else current date
today = pd.Timestamp.today()
df['tenure_days'] = np.where(
df['cancellation_date'].notna(),
(df['cancellation_date'] - df['subscription_start_date']).dt.days,
(today - df['subscription_start_date']).dt.days
)
avg_tenure = df['tenure_days'].mean()
print("Avg Tenure (Days) = ", round(avg_tenure),0)

# 7. Revenue at risk - revenue lost from churned users
revenue_at_risk = df.loc[df['churn_flag']==1, 'monthly_charges'].sum()
print("Revenue at Risk (Rs 'K') =", revenue_at_risk)

# 8. Esclation Rate
escalation_rate = (df['escalations']=='Y').mean()*100
print("Esclation Rate = ", round(escalation_rate, 2), "%")

# 9. Avg Complaint Per User
avg_complaints = df['complaint_count'].sum() / df['customerid'].nunique()
print("Avg Compliants Per User = ", round(avg_complaints, 2))

# 10. Correlation Esclation vs Churn
df['escalations'] = np.where(df['escalations'] == 'Y', 1, 0) # encoding string to i
corr_df = df[['escalations', 'churn_flag']].dropna()
correlation = corr_df['escalations'].corr(df['churn_flag'])
print("Correlation between esclation vs churn is = ", round(correlation,2))

# 11. Create a column using existing col - Churn risk
conditions = [
(df['churn_score'] < 50),
(df['churn_score'] >= 50) & (df['churn_score'] < 70),
(df['churn_score'] >= 70)
]
choices = ['low', 'med', 'high']
df['churn_risk'] = np.select(conditions, choices, default='unkown')


## 4. Visualization using Matplotlib

# best practice to create a copy then work on it
df_visual = df.copy()

print(df_visual.columns)

# 4.1 Monthly Churn Trend (Time Series KPI)
df_visual['cancellation_month'] = df_visual['cancellation_date'].dt.to_period('M')

churn_trend = df_visual[df_visual['churn_flag'] == 1].groupby('cancellation_month').size()

plt.figure(figsize=(8,3))
plt.plot(churn_trend.index.astype(str), churn_trend.values, color='green', marker='o', linestyle='dashed',linewidth=2, markersize=12)

plt.title('Monthly Churn Trend')
plt.xlabel('Month')
plt.ylabel('Churned Customers')


# 4.2 Churn Rate by Plan type
churn_plan = df_visual.groupby('plan_type')['churn_flag'].mean()
# colors = ['yellow', 'purple', 'blue']
colors = plt.cm.Set2(np.linspace(0, 1, len(churn_plan)))
plt.figure(figsize=(7,4))
plt.bar(churn_plan.index, churn_plan.values, color = colors)
plt.title('Churn Rate by Plan Type')
plt.xlabel('Plan Type')
plt.ylabel('Churn Rate (%)')


# 4.3 Churn by States
churn_plan = df_visual.groupby('state')['churn_flag'].mean()
# colors = ['yellow', 'purple', 'blue']
colors = plt.cm.Set2(np.linspace(0, 1, len(churn_plan)))

plt.figure(figsize=(12,4))
plt.bar(churn_plan.index, churn_plan.values, color = colors)
plt.title('Churn Rate by Country')
plt.xlabel('State')
plt.ylabel('Churn Rate (%)')
plt.xticks(rotation=45)


## Visulaization using Seaborn

# Heatmap (Correlation Matrix)
# encoding - convert str to numeric so that we can find corr between features
print(df_visual.columns)

print(df_visual[['plan_type', 'contract_type', 'churn_score', 'churn_flag', 'churn_risk','escalations']].head())

# remove warnings
import warnings

warnings.filterwarnings("ignore")

# incorrect method of encoding - as numbers are not assigned based on priority
df_encoded = df_visual[['plan_type', 'contract_type', 'churn_score', 'churn_flag', 'churn_risk', 'escalations']].copy()
categorial_cols = ['plan_type', 'contract_type', 'churn_risk']
for col in categorial_cols:
    df_encoded[col] = df_encoded[col].astype('category').cat.codes


# Heatmap (correlation matrix)
sns.heatmap(df_encoded.corr(), annot=True)

print('plan_type :', df_visual['plan_type'].unique())
print('contract_type :', df_visual['contract_type'].unique())
print('churn_risk :', df_visual['churn_risk'].unique())

# Correct method of encoding - based on priority
df_encoded = df_visual[['plan_type', 'contract_type', 'churn_score', 'churn_flag', 'churn_risk', 'escalations']]

order_mappings = {
        'plan_type' : ['Basic', 'Standard', 'Premium'],
        'contract_type' : ['Monthly', 'Annual'],
        'churn_risk': ['low', 'med', 'high']
}
for col, order in order_mappings.items():
    df_encoded[col] = pd.Categorical(df_encoded[col].astype('category'), categories=order, ordered=True).codes
print(df_visual[['plan_type', 'contract_type', 'churn_score', 'churn_flag', 'churn_risk','escalations']]
)
print(df_encoded.head())

# Heatmap (correlation matrix)
sns.heatmap(df_encoded.corr(), annot=True)

# Heatmap Using Matplotlib - difficult to plot it

corr_matrix = df_encoded.corr() # Correlation matrix

fig, ax = plt.subplots(figsize=(10, 6)) # Create figure

cax = ax.imshow(corr_matrix, cmap='coolwarm') # Heatmap

fig.colorbar(cax) # Add colorbar

# Axis labels
ax.set_xticks(np.arange(len(corr_matrix.columns)))
ax.set_yticks(np.arange(len(corr_matrix.columns)))
ax.set_xticklabels(corr_matrix.columns, rotation=45)
ax.set_yticklabels(corr_matrix.columns)
# Annotate values inside cells
for i in range(len(corr_matrix.columns)):
    for j in range(len(corr_matrix.columns)):
        ax.text(
            j,
            i,
            f"{corr_matrix.iloc[i, j]:.2f}",
            ha='center',
            va='center'
        )
plt.title('Correlation Heatmap') # Title
plt.tight_layout()

# pairplot - Plot pairwise relationships in a dataset
sns.pairplot(df_encoded)

print(df_visual.columns)

# catplt/Facegrid plot - multi-dim comparison
sns.catplot(data=df_visual,
x='plan_type',
y='monthly_charges',
hue='gender',
col='churn_risk')


# Pivot Table
pd.pivot_table(
df_visual,
index='plan_type',
values='churn_flag',
aggfunc = 'mean'
)


# pivot table using multiple cols and agg type
print(pd.pivot_table(
    df_visual,
    index='plan_type',
    values=['monthly_charges', 'customerid', 'churn_flag'],
    aggfunc = {
        'monthly_charges' : 'sum',
        'customerid' : 'nunique',
        'churn_flag' : 'mean'
    }
))


#plt.show()
