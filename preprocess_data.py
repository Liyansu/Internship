import pandas as pd

# Load the dataset
df = pd.read_csv("food_dataset.csv")

# Drop rows with missing values in 'dish_name' or 'cooking_method'
df_cleaned = df.dropna(subset=['dish_name', 'cooking_method'])

# Save the cleaned dataset to a new CSV file
df_cleaned.to_csv("food_dataset_cleaned.csv", index=False)

# Verify that the missing values have been handled
print("Missing Values in Cleaned Dataset:")
print(df_cleaned.isnull().sum())
