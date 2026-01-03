"""
Load fraud transaction data into ClickHouse with optimizations
"""
import clickhouse_connect
import pandas as pd
import time
from datetime import datetime

def load_data_to_clickhouse(csv_file='fraud_transactions.csv'):
    """
    Load transaction data into ClickHouse using optimized batch insertion
    """
    print(f"Loading data from {csv_file}...")

    # Connect to ClickHouse
    client = clickhouse_connect.get_client(
        host='localhost',
        port=8123,
        username='default',
        password=''
    )

    # Read CSV file
    print("Reading CSV file...")
    df = pd.read_csv(csv_file)

    # Convert transaction_time to datetime
    df['transaction_time'] = pd.to_datetime(df['transaction_time'])

    # Ensure correct data types
    df['amount'] = df['amount'].astype(float)
    df['is_fraud'] = df['is_fraud'].astype(int)
    df['hour_of_day'] = df['hour_of_day'].astype(int)
    df['day_of_week'] = df['day_of_week'].astype(int)
    df['is_weekend'] = df['is_weekend'].astype(int)
    df['is_night'] = df['is_night'].astype(int)

    print(f"Loaded {len(df)} transactions from CSV")

    # Insert data in batches for better performance
    print("Inserting data into ClickHouse...")
    batch_size = 10000
    total_rows = len(df)

    start_time = time.time()

    for i in range(0, total_rows, batch_size):
        batch = df.iloc[i:i+batch_size]

        # Insert batch
        client.insert_df(
            'fraud_detection.transactions',
            batch
        )

        print(f"Inserted {min(i+batch_size, total_rows)}/{total_rows} rows...")

    end_time = time.time()
    elapsed_time = end_time - start_time

    print(f"\nData loading complete!")
    print(f"Total rows inserted: {total_rows}")
    print(f"Time taken: {elapsed_time:.2f} seconds")
    print(f"Insertion rate: {total_rows/elapsed_time:.2f} rows/second")

    # Optimize table after loading
    print("\nOptimizing table...")
    client.command('OPTIMIZE TABLE fraud_detection.transactions FINAL')
    print("Table optimized!")

    # Verify data
    print("\nVerifying data...")
    count_result = client.query('SELECT COUNT(*) FROM fraud_detection.transactions')
    total_count = count_result.result_rows[0][0]
    print(f"Total transactions in database: {total_count}")

    fraud_result = client.query('SELECT COUNT(*) FROM fraud_detection.transactions WHERE is_fraud = 1')
    fraud_count = fraud_result.result_rows[0][0]
    print(f"Fraudulent transactions: {fraud_count} ({fraud_count/total_count*100:.2f}%)")

    # Show sample data
    print("\nSample data:")
    sample = client.query('SELECT * FROM fraud_detection.transactions LIMIT 5')
    for row in sample.result_rows:
        print(f"  {row}")

if __name__ == "__main__":
    load_data_to_clickhouse()
