import pandas as pd
from sklearn.model_selection import train_test_split

# Load the filtered dataset
df = pd.read_csv("food_dataset_filtered.csv")

# Split the data into training and testing sets (80/20 split)
train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)

# Save the training and testing data to separate CSV files
train_df.to_csv("training_data.csv", index=False)
test_df.to_csv("testing_data.csv", index=False)

print("Training and testing data models created successfully.")
print(f"Training data shape: {train_df.shape}")
print(f"Testing data shape: {test_df.shape}")
