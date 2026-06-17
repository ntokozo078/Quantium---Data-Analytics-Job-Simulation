# Databricks notebook source
# DBTITLE 1,Install dependencies
# MAGIC %pip install openpyxl

# COMMAND ----------

# MAGIC %md
# MAGIC Import Libraries and Load Data

# COMMAND ----------

# DBTITLE 1,Cell 1
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import ttest_ind

# Set plot style
plt.style.use('ggplot')
sns.set_palette("Set2")

# Load datasets
transaction_data = pd.read_excel('/Workspace/Users/22304503@dut4life.ac.za/data analytics/QVI_transaction_data.xlsx')
customer_data = pd.read_csv('/Workspace/Users/22304503@dut4life.ac.za/data analytics/QVI_purchase_behaviour.csv')

print(transaction_data.head())
print(customer_data.head())

# COMMAND ----------

# MAGIC %md
# MAGIC Clean and Prepare Transaction Data

# COMMAND ----------

# 1. Convert Excel integer dates to datetime
# Excel dates have an origin of Dec 30, 1899
transaction_data['DATE'] = pd.to_datetime(transaction_data['DATE'], unit='D', origin='1899-12-30')

# 2. Extract Pack Size from PROD_NAME
# Using regular expressions to extract numbers
transaction_data['PACK_SIZE'] = transaction_data['PROD_NAME'].str.extract('(\d+)').astype(float)

# 3. Extract Brand Name from PROD_NAME (first word)
transaction_data['BRAND'] = transaction_data['PROD_NAME'].str.split().str[0].str.upper()

# Clean up brand names (consolidate abbreviations)
brand_mapping = {
    'RED': 'RRD', 
    'SNBTS': 'SUNBITES', 
    'INFZNS': 'INFUZIONS', 
    'WW': 'WOOLWORTHS',
    'SMITH': 'SMITHS',
    'NCC': 'NATURAL',
    'DORITO': 'DORITOS',
    'GRAIN': 'GRNWVES'
}
transaction_data['BRAND'] = transaction_data['BRAND'].replace(brand_mapping)

# 4. Filter out Salsa products
# We are only interested in the chips category
transaction_data = transaction_data[~transaction_data['PROD_NAME'].str.lower().str.contains('salsa')]

# 5. Check for Outliers
print(transaction_data.describe())

# Notice if PROD_QTY has a max of 200? Let's investigate.
outliers = transaction_data[transaction_data['PROD_QTY'] == 200]
print("Outlier transactions:\n", outliers)

# It's likely a commercial customer buying in bulk. Let's find their loyalty card number and remove all their transactions.
if not outliers.empty:
    outlier_card = outliers['LYLTY_CARD_NBR'].iloc[0]
    transaction_data = transaction_data[transaction_data['LYLTY_CARD_NBR'] != outlier_card]

# 6. Check for missing dates (We expect 365 days of data)
date_counts = transaction_data.groupby('DATE').size()
print(f"Total unique dates: {len(date_counts)}") 
# If it's 364, Christmas day (Dec 25) is likely missing because stores are closed.

# COMMAND ----------

# MAGIC %md
# MAGIC Clean Customer Data and Merge

# COMMAND ----------

# Check for nulls in customer data
print(customer_data.isnull().sum())

# Merge the transaction data with the customer data
# We use a left join to keep all transactions
merged_data = pd.merge(transaction_data, customer_data, on='LYLTY_CARD_NBR', how='left')

# Check for missing values after merge
print(merged_data.isnull().sum())

# COMMAND ----------

# MAGIC %md
# MAGIC Data Analysis and Customer Segments

# COMMAND ----------

# Create a grouped dataframe by LIFESTAGE and PREMIUM_CUSTOMER
grouped_sales = merged_data.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER'])['TOT_SALES'].sum().reset_index()

# 1. Total Sales by Customer Segment
plt.figure(figsize=(12, 7))
sns.barplot(data=grouped_sales, x='LIFESTAGE', y='TOT_SALES', hue='PREMIUM_CUSTOMER')
plt.title('Total Sales by Customer Segment')
plt.xticks(rotation=45)
plt.ylabel('Total Sales ($)')
plt.show()

# 2. Number of Customers by Segment
customers_per_segment = merged_data.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER'])['LYLTY_CARD_NBR'].nunique().reset_index()

plt.figure(figsize=(12, 7))
sns.barplot(data=customers_per_segment, x='LIFESTAGE', y='LYLTY_CARD_NBR', hue='PREMIUM_CUSTOMER')
plt.title('Number of Unique Customers by Segment')
plt.xticks(rotation=45)
plt.ylabel('Number of Customers')
plt.show()

# 3. Average units per customer by Segment
avg_units = merged_data.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER']).apply(
    lambda x: x['PROD_QTY'].sum() / x['LYLTY_CARD_NBR'].nunique()
).reset_index(name='AVG_UNITS')

plt.figure(figsize=(12, 7))
sns.barplot(data=avg_units, x='LIFESTAGE', y='AVG_UNITS', hue='PREMIUM_CUSTOMER')
plt.title('Average Units per Customer by Segment')
plt.xticks(rotation=45)
plt.ylabel('Average Units')
plt.show()

# 4. Average price per unit by Segment
avg_price = merged_data.groupby(['LIFESTAGE', 'PREMIUM_CUSTOMER']).apply(
    lambda x: x['TOT_SALES'].sum() / x['PROD_QTY'].sum()
).reset_index(name='AVG_PRICE')

plt.figure(figsize=(12, 7))
sns.barplot(data=avg_price, x='LIFESTAGE', y='AVG_PRICE', hue='PREMIUM_CUSTOMER')
plt.title('Average Price per Unit by Segment')
plt.xticks(rotation=45)
plt.ylabel('Average Price ($)')
plt.show()

# COMMAND ----------

# MAGIC %md
# MAGIC Statistical Deep Dive

# COMMAND ----------

# Create groups for t-test
# Target: Mainstream, Young & Midage Singles/Couples
target_group = merged_data[
    (merged_data['LIFESTAGE'].isin(['YOUNG SINGLES/COUPLES', 'MIDAGE SINGLES/COUPLES'])) & 
    (merged_data['PREMIUM_CUSTOMER'] == 'Mainstream')
]['TOT_SALES'] / merged_data[
    (merged_data['LIFESTAGE'].isin(['YOUNG SINGLES/COUPLES', 'MIDAGE SINGLES/COUPLES'])) & 
    (merged_data['PREMIUM_CUSTOMER'] == 'Mainstream')
]['PROD_QTY']

# Control: Premium/Budget, Young & Midage Singles/Couples
control_group = merged_data[
    (merged_data['LIFESTAGE'].isin(['YOUNG SINGLES/COUPLES', 'MIDAGE SINGLES/COUPLES'])) & 
    (merged_data['PREMIUM_CUSTOMER'].isin(['Premium', 'Budget']))
]['TOT_SALES'] / merged_data[
    (merged_data['LIFESTAGE'].isin(['YOUNG SINGLES/COUPLES', 'MIDAGE SINGLES/COUPLES'])) & 
    (merged_data['PREMIUM_CUSTOMER'].isin(['Premium', 'Budget']))
]['PROD_QTY']

# Perform Independent T-Test
t_stat, p_value = ttest_ind(target_group, control_group, equal_var=False)
print(f"T-Statistic: {t_stat:.4f}")
print(f"P-Value: {p_value:.4e}")

if p_value < 0.05:
    print("Difference is statistically significant. Target group pays more per unit.")
else:
    print("Difference is not statistically significant.")

# COMMAND ----------

# MAGIC %md
# MAGIC Brand and Pack Size Affinity

# COMMAND ----------

# Focus segment: Mainstream Young Singles/Couples
target_segment = merged_data[(merged_data['LIFESTAGE'] == 'YOUNG SINGLES/COUPLES') & 
                             (merged_data['PREMIUM_CUSTOMER'] == 'Mainstream')]
other_segments = merged_data[~((merged_data['LIFESTAGE'] == 'YOUNG SINGLES/COUPLES') & 
                               (merged_data['PREMIUM_CUSTOMER'] == 'Mainstream'))]

# Brand Affinity
target_brand_prop = target_segment['BRAND'].value_counts(normalize=True)
other_brand_prop = other_segments['BRAND'].value_counts(normalize=True)

brand_affinity = (target_brand_prop / other_brand_prop).sort_values(ascending=False)
print("\nBrand Affinity (Target vs Rest):\n", brand_affinity.head(5))

# Pack Size Affinity
target_pack_prop = target_segment['PACK_SIZE'].value_counts(normalize=True)
other_pack_prop = other_segments['PACK_SIZE'].value_counts(normalize=True)

pack_affinity = (target_pack_prop / other_pack_prop).sort_values(ascending=False)
print("\nPack Size Affinity (Target vs Rest):\n", pack_affinity.head(5))

# COMMAND ----------

# MAGIC %md
# MAGIC Load Data and Calculate Monthly Store Metrics

# COMMAND ----------

# MAGIC %md
# MAGIC

# COMMAND ----------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import t, ttest_ind

# Set plot style
plt.style.use('ggplot')

# 1. Load Data
data = pd.read_csv('QVI_data.csv')
data['DATE'] = pd.to_datetime(data['DATE'])

# Create a YEARMONTH column for monthly aggregation (e.g., 201807)
data['YEARMONTH'] = data['DATE'].dt.strftime('%Y%m').astype(int)

# 2. Calculate Monthly Metrics per Store
monthly_metrics = data.groupby(['STORE_NBR', 'YEARMONTH']).agg({
    'TOT_SALES': 'sum',
    'LYLTY_CARD_NBR': 'nunique',
    'TXN_ID': 'nunique'
}).reset_index()

monthly_metrics.rename(columns={'LYLTY_CARD_NBR': 'n_customers', 'TXN_ID': 'n_txns'}, inplace=True)

# Calculate Transactions per Customer
monthly_metrics['txns_per_cust'] = monthly_metrics['n_txns'] / monthly_metrics['n_customers']

# 3. Filter for stores with a full 12 months of observation
store_observation_counts = monthly_metrics['STORE_NBR'].value_counts()
full_observ_stores = store_observation_counts[store_observation_counts == 12].index
monthly_metrics = monthly_metrics[monthly_metrics['STORE_NBR'].isin(full_observ_stores)]

# Split into pre-trial and trial periods (Trial is Feb, Mar, Apr 2019)
pre_trial_data = monthly_metrics[monthly_metrics['YEARMONTH'] < 201902]

# COMMAND ----------

# MAGIC %md
# MAGIC Create Control Store Selection Functions

# COMMAND ----------

def calc_correlation(df, metric, trial_store):
    """Calculates Pearson correlation of a metric between a trial store and all other stores."""
    trial_data = df[df['STORE_NBR'] == trial_store][['YEARMONTH', metric]].rename(columns={metric: 'trial_metric'})
    other_data = df[df['STORE_NBR'] != trial_store][['STORE_NBR', 'YEARMONTH', metric]]
    
    merged = pd.merge(other_data, trial_data, on='YEARMONTH')
    
    correlations = []
    for store, group in merged.groupby('STORE_NBR'):
        corr = group[metric].corr(group['trial_metric'])
        correlations.append({'STORE_NBR': store, 'corr_score': corr})
        
    return pd.DataFrame(correlations)

def calc_magnitude_dist(df, metric, trial_store):
    """Calculates the magnitude distance measure as defined by the client."""
    trial_data = df[df['STORE_NBR'] == trial_store][['YEARMONTH', metric]].rename(columns={metric: 'trial_metric'})
    other_data = df[df['STORE_NBR'] != trial_store][['STORE_NBR', 'YEARMONTH', metric]]
    
    merged = pd.merge(other_data, trial_data, on='YEARMONTH')
    merged['abs_diff'] = abs(merged[metric] - merged['trial_metric'])
    
    # Get max and min differences for that month to normalize
    merged['max_diff'] = merged.groupby('YEARMONTH')['abs_diff'].transform('max')
    merged['min_diff'] = merged.groupby('YEARMONTH')['abs_diff'].transform('min')
    
    # Distance measure: 1 - (Observed - Min) / (Max - Min)
    merged['dist_score'] = 1 - ((merged['abs_diff'] - merged['min_diff']) / (merged['max_diff'] - merged['min_diff']))
    
    return merged.groupby('STORE_NBR')['dist_score'].mean().reset_index()

# COMMAND ----------

# MAGIC %md
# MAGIC Find Control Stores

# COMMAND ----------

# DBTITLE 1,Cell 19
trial_store = 77

# Calculate metrics for Sales
corr_sales = calc_correlation(pre_trial_data, 'TOT_SALES', trial_store)
dist_sales = calc_magnitude_dist(pre_trial_data, 'TOT_SALES', trial_store)

# Calculate metrics for Customers
corr_cust = calc_correlation(pre_trial_data, 'n_customers', trial_store)
dist_cust = calc_magnitude_dist(pre_trial_data, 'n_customers', trial_store)

# Rename columns to avoid merge conflicts
corr_sales = corr_sales.rename(columns={'corr_score': 'corr_score_sales'})
dist_sales = dist_sales.rename(columns={'dist_score': 'dist_score_sales'})
corr_cust = corr_cust.rename(columns={'corr_score': 'corr_score_cust'})
dist_cust = dist_cust.rename(columns={'dist_score': 'dist_score_cust'})

# Merge all scores
composite_scores = pd.merge(corr_sales, dist_sales, on='STORE_NBR')
composite_scores = pd.merge(composite_scores, corr_cust, on='STORE_NBR')
composite_scores = pd.merge(composite_scores, dist_cust, on='STORE_NBR')

# Calculate Final Composite Score (Average of all 4 metrics)
composite_scores['final_score'] = composite_scores[['corr_score_sales', 'dist_score_sales', 
                                                    'corr_score_cust', 'dist_score_cust']].mean(axis=1)

# Find the store with the highest score
control_store = composite_scores.sort_values(by='final_score', ascending=False).iloc[0]['STORE_NBR']
print(f"The best control store for Trial Store {trial_store} is Store {int(control_store)}")

# COMMAND ----------

# MAGIC %md
# MAGIC Evaluate Trial Performance & Statistical Testing

# COMMAND ----------

# 1. Calculate Scaling Factor based on Pre-Trial Sales
trial_sum = pre_trial_data[pre_trial_data['STORE_NBR'] == trial_store]['TOT_SALES'].sum()
control_sum = pre_trial_data[pre_trial_data['STORE_NBR'] == control_store]['TOT_SALES'].sum()
scaling_factor_sales = trial_sum / control_sum

# 2. Extract Control and Trial data for the whole year
control_data = monthly_metrics[monthly_metrics['STORE_NBR'] == control_store].copy()
trial_data_full = monthly_metrics[monthly_metrics['STORE_NBR'] == trial_store].copy()

# Scale the control store's sales
control_data['scaled_sales'] = control_data['TOT_SALES'] * scaling_factor_sales

# 3. Calculate Percentage Difference in the Pre-Trial period to get Standard Deviation
merged_eval = pd.merge(trial_data_full[['YEARMONTH', 'TOT_SALES']], 
                       control_data[['YEARMONTH', 'scaled_sales']], 
                       on='YEARMONTH')

merged_eval['percentage_diff'] = abs(merged_eval['TOT_SALES'] - merged_eval['scaled_sales']) / merged_eval['scaled_sales']

# Standard Deviation of the percentage difference during pre-trial
std_dev = merged_eval[merged_eval['YEARMONTH'] < 201902]['percentage_diff'].std()

# 4. Calculate 95% Confidence Intervals for Control Store
# Degrees of freedom is 7 (8 pre-trial months - 1)
t_val = t.ppf(0.95, df=7) 

merged_eval['Control_95_CI_Upper'] = merged_eval['scaled_sales'] * (1 + (t_val * std_dev))
merged_eval['Control_95_CI_Lower'] = merged_eval['scaled_sales'] * (1 - (t_val * std_dev))

# 5. Plotting the Assessment
plt.figure(figsize=(10, 6))
plt.plot(merged_eval['YEARMONTH'].astype(str), merged_eval['TOT_SALES'], label='Trial Store (77)', marker='o', color='blue')
plt.plot(merged_eval['YEARMONTH'].astype(str), merged_eval['scaled_sales'], label='Control Store (Scaled)', marker='x', color='red')

# Add Confidence Intervals
plt.fill_between(merged_eval['YEARMONTH'].astype(str), 
                 merged_eval['Control_95_CI_Lower'], 
                 merged_eval['Control_95_CI_Upper'], 
                 color='red', alpha=0.2, label='95% Confidence Interval')

# Highlight Trial Period
plt.axvspan('201902', '201904', color='grey', alpha=0.3, label='Trial Period')

plt.title('Total Sales: Trial Store 77 vs Control Store')
plt.xlabel('Year-Month')
plt.ylabel('Total Sales ($)')
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.show()