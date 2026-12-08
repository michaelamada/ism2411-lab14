import pandas as pd

# EXERCISE 1: Inspect
df = pd.read_csv("data/messy_sales.csv")

print("--- EXERCISE 1: INITIAL INSPECTION ---")
print(df.info())
print("\nMissing values per column:")
print(df.isnull().sum())

# Data Quality Observations
# 1. Unit Price is stored as dtype 'str'/'object' instead of float because values include '$' and ',' characters.
# 2. Order Date is stored as dtype 'str'/'object' instead of datetime due to mixed date formats and text entries (65 rows become NaT).
# 3. Multiple columns have missing values out of 4,800 rows: Customer ID has 362 missing (7.5%), Region has 111 missing (2.3%),


# EXERCISE 2: Standardize column names

df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

print("\n--- EXERCISE 2: STANDARDIZED COLUMNS ---")
print(df.columns.tolist())


# EXERCISE 3: Handle missing values
print("\n--- EXERCISE 3: HANDLE MISSING VALUES ---")
print("Shape before dropping missing essential IDs:", df.shape)

# Drop rows missing essential identifiers (order_id, order_date) because a transaction 
# cannot be uniquely tracked or placed on a timeline without them.
df = df.dropna(subset=["order_id", "order_date"]).copy()

# Fill missing values in numeric columns (quantity_sold) with the column mean so we preserve
# the rest of the valid transaction data without distorting the overall average.
numeric_cols = df.select_dtypes(include=["number"]).columns
for col in numeric_cols:
    if df[col].isnull().sum() > 0:
        df[col] = df[col].fillna(df[col].mean())

print("Shape after dropping missing essential IDs:", df.shape)
print("Remaining nulls in targeted columns:\n", df.isnull().sum())


# EXERCISE 4: Fix types

df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
nat_count = df["order_date"].isnull().sum()
print(f"\n--- EXERCISE 4: FIX TYPES ---")
print(f"Dates converted to NaT: {nat_count}")


df = df.dropna(subset=["order_date"]).copy()


df["unit_price"] = (
    df["unit_price"]
    .astype(str)
    .str.replace("$", "", regex=False)
    .str.replace(",", "", regex=False)
    .astype(float)
)


df["quantity_sold"] = df["quantity_sold"].astype(int)


df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)

print("\nUpdated dtypes:")
print(df.dtypes)


# EXERCISE 5: Check duplicates
print("\n--- EXERCISE 5: CHECK DUPLICATES ---")
dup_count = df.duplicated().sum()
print(f"Duplicate rows found: {dup_count}")


if dup_count > 0:
    df = df.drop_duplicates().copy()

print("Shape after removing duplicates:", df.shape)


# EXERCISE 6: Describe
print("\n--- EXERCISE 6: SUMMARY STATISTICS ---")
print(df.describe())

# Suspicious Statistics & Business Explanations:
# 1. Negative revenue / unit_price (min < 0): Represents customer returns or refunds, which are valid 
#    financial outflows and must be kept for accurate net revenue reporting.
# 2. Max quantity_sold of 9,999: An unrealistically high max that pulls the mean away from the median. 
#    In retail systems, 9999 is a classic manual placeholder/dummy code rather than an actual customer order.



df = df[df["quantity_sold"] != 9999].copy()
print("Shape after dropping 9,999 placeholder rows:", df.shape)



# EXERCISE 7: Save

df.to_csv("data/clean_sales.csv", index=False)


check_text = pd.read_csv("data/clean_sales.csv")
print("\n--- EXERCISE 7: VERIFICATION (WITHOUT parse_dates) ---")
print(check_text.info())


check_dates = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print("\n--- EXERCISE 7: VERIFICATION (WITH parse_dates) ---")
print(check_dates.info())