"""
Setup ClickHouse database with optimized schema for fraud detection
"""
import clickhouse_connect
import time

def wait_for_clickhouse(client, max_retries=30):
    """Wait for ClickHouse to be ready"""
    for i in range(max_retries):
        try:
            client.command('SELECT 1')
            print("ClickHouse is ready!")
            return True
        except Exception as e:
            print(f"Waiting for ClickHouse... ({i+1}/{max_retries})")
            time.sleep(2)
    return False

def create_optimized_schema(client):
    """
    Create optimized ClickHouse table for fraud detection with:
    - MergeTree engine for best performance
    - Partitioning by month for efficient data management
    - Primary key for fast user_id lookups
    - Skip indexes for common query patterns
    - Optimized column types
    """

    # Drop table if exists
    print("Dropping existing table if present...")
    client.command('DROP TABLE IF EXISTS fraud_detection.transactions')

    # Create database
    print("Creating database...")
    client.command('CREATE DATABASE IF NOT EXISTS fraud_detection')

    # Create optimized table
    print("Creating optimized transactions table...")

    create_table_query = """
    CREATE TABLE fraud_detection.transactions
    (
        transaction_id String,
        user_id String,
        transaction_time DateTime,
        amount Decimal(10, 2),
        merchant_id String,
        merchant_category LowCardinality(String),
        user_location String,
        merchant_location String,
        device_type LowCardinality(String),
        is_fraud UInt8,
        hour_of_day UInt8,
        day_of_week UInt8,
        is_weekend UInt8,
        is_night UInt8
    )
    ENGINE = MergeTree()
    PARTITION BY toYYYYMM(transaction_time)
    PRIMARY KEY (user_id, transaction_time)
    ORDER BY (user_id, transaction_time, transaction_id)
    SETTINGS index_granularity = 8192
    """

    client.command(create_table_query)
    print("Table created successfully!")

    # Create skip indexes for optimization
    print("Creating skip indexes for better query performance...")

    # Index for fraud flag queries
    client.command("""
        ALTER TABLE fraud_detection.transactions
        ADD INDEX fraud_idx is_fraud TYPE set(2) GRANULARITY 4
    """)

    # Index for merchant category queries
    client.command("""
        ALTER TABLE fraud_detection.transactions
        ADD INDEX merchant_cat_idx merchant_category TYPE bloom_filter() GRANULARITY 4
    """)

    # Index for amount range queries
    client.command("""
        ALTER TABLE fraud_detection.transactions
        ADD INDEX amount_idx amount TYPE minmax GRANULARITY 4
    """)

    print("Skip indexes created successfully!")

    # Materialize the indexes
    print("Materializing indexes...")
    client.command('OPTIMIZE TABLE fraud_detection.transactions FINAL')

    print("\nDatabase schema setup complete!")
    print("\nOptimizations applied:")
    print("✓ MergeTree engine for fast queries")
    print("✓ Partitioning by month (toYYYYMM)")
    print("✓ Primary key on (user_id, transaction_time) for fast user lookups")
    print("✓ Skip index on is_fraud for fraud filtering")
    print("✓ Bloom filter on merchant_category")
    print("✓ MinMax index on amount for range queries")
    print("✓ LowCardinality for categorical columns")

def main():
    # Connect to ClickHouse
    print("Connecting to ClickHouse...")
    client = clickhouse_connect.get_client(
        host='localhost',
        port=8123,
        username='default',
        password=''
    )

    # Wait for ClickHouse to be ready
    if not wait_for_clickhouse(client):
        print("Error: ClickHouse is not ready")
        return

    # Create schema
    create_optimized_schema(client)

    # Show table info
    print("\nTable structure:")
    result = client.query("DESCRIBE TABLE fraud_detection.transactions")
    for row in result.result_rows:
        print(f"  {row[0]:<25} {row[1]:<20}")

if __name__ == "__main__":
    main()
