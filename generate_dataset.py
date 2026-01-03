"""
Generate a synthetic fraud detection dataset
"""
import pandas as pd
import numpy as np
from faker import Faker
from datetime import datetime, timedelta
import random

fake = Faker()
Faker.seed(42)
np.random.seed(42)
random.seed(42)

def generate_transaction_data(num_transactions=100000):
    """
    Generate synthetic transaction data for fraud detection
    """
    print(f"Generating {num_transactions} transactions...")

    # Generate user IDs (10,000 unique users)
    num_users = 10000
    user_ids = [f"USER_{i:06d}" for i in range(1, num_users + 1)]

    # Generate merchant IDs (5,000 unique merchants)
    num_merchants = 5000
    merchant_ids = [f"MERCH_{i:05d}" for i in range(1, num_merchants + 1)]
    merchant_categories = ['Food', 'Shopping', 'Transportation', 'Entertainment',
                          'Healthcare', 'Utilities', 'Travel', 'Online', 'Grocery']

    transactions = []
    start_date = datetime(2024, 1, 1)

    for i in range(num_transactions):
        # Random timestamp within the year
        transaction_time = start_date + timedelta(
            days=random.randint(0, 364),
            hours=random.randint(0, 23),
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        user_id = random.choice(user_ids)
        merchant_id = random.choice(merchant_ids)
        merchant_category = random.choice(merchant_categories)

        # Generate transaction amount (log-normal distribution)
        amount = round(np.random.lognormal(mean=3.5, sigma=1.2), 2)
        amount = max(1.0, min(amount, 10000.0))  # Cap between $1 and $10,000

        # Location data
        user_location = fake.city()
        merchant_location = fake.city()

        # Device info
        device_type = random.choice(['Mobile', 'Desktop', 'Tablet'])

        # Determine if fraud (5% fraud rate)
        is_fraud = 0
        fraud_probability = random.random()

        # Fraud indicators
        if fraud_probability < 0.05:  # 5% fraud rate
            is_fraud = 1
            # Fraudulent transactions often have these characteristics:
            # - Higher amounts
            if random.random() < 0.6:
                amount = round(random.uniform(500, 10000), 2)
            # - Different location
            if random.random() < 0.7:
                merchant_location = fake.city()
            # - Unusual hours (late night)
            if random.random() < 0.5:
                transaction_time = transaction_time.replace(
                    hour=random.randint(0, 5)
                )

        transaction = {
            'transaction_id': f"TXN_{i+1:08d}",
            'user_id': user_id,
            'transaction_time': transaction_time,
            'amount': amount,
            'merchant_id': merchant_id,
            'merchant_category': merchant_category,
            'user_location': user_location,
            'merchant_location': merchant_location,
            'device_type': device_type,
            'is_fraud': is_fraud
        }

        transactions.append(transaction)

        if (i + 1) % 10000 == 0:
            print(f"Generated {i + 1} transactions...")

    df = pd.DataFrame(transactions)

    # Add some derived features
    df['hour_of_day'] = df['transaction_time'].dt.hour
    df['day_of_week'] = df['transaction_time'].dt.dayofweek
    df['is_weekend'] = df['day_of_week'].isin([5, 6]).astype(int)
    df['is_night'] = df['hour_of_day'].isin(range(0, 6)).astype(int)

    print(f"\nDataset Summary:")
    print(f"Total transactions: {len(df)}")
    print(f"Fraudulent transactions: {df['is_fraud'].sum()} ({df['is_fraud'].mean()*100:.2f}%)")
    print(f"Unique users: {df['user_id'].nunique()}")
    print(f"Unique merchants: {df['merchant_id'].nunique()}")
    print(f"Amount range: ${df['amount'].min():.2f} - ${df['amount'].max():.2f}")
    print(f"Date range: {df['transaction_time'].min()} to {df['transaction_time'].max()}")

    return df

if __name__ == "__main__":
    # Generate dataset
    df = generate_transaction_data(num_transactions=100000)

    # Save to CSV
    output_file = 'fraud_transactions.csv'
    df.to_csv(output_file, index=False)
    print(f"\nDataset saved to {output_file}")
