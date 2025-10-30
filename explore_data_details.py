import pandas as pd

# Load the dataset
df = pd.read_csv("food_dataset.csv")

# Display the column names
print("Column Names:")
print(df.columns)

# Display data types
print("\nData Types:")
print(df.info())

# Display missing values
print("\nMissing Values:")
print(df.isnull().sum())
