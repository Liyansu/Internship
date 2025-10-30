import pandas as pd

# Load the cleaned dataset
df = pd.read_csv("food_dataset_cleaned.csv")

# Define the food categories to filter by
food_categories = ["Pizza", "Salad", "Sushi", "Burger", "Pasta"]

# Filter the DataFrame to include only the specified food categories (case-insensitive)
df_filtered = df[df['dish_name'].str.contains('|'.join(food_categories), case=False, na=False)]

# Save the filtered dataset to a new CSV file
df_filtered.to_csv("food_dataset_filtered.csv", index=False)

# Verify the filtering by printing the unique dish names in the filtered dataset
print("Unique dish names in the filtered dataset:")
print(df_filtered['dish_name'].unique())
