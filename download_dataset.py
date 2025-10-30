from datasets import load_dataset

# Load the dataset from Hugging Face
dataset = load_dataset("Codatta/MM-Food-100K")

# Save the dataset to a CSV file
dataset['train'].to_csv("food_dataset.csv", index=False)
