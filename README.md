# Fraud Detection System with ClickHouse and Streamlit

A high-performance fraud detection system using ClickHouse for data storage and Streamlit for visualization.

## Features

- **Synthetic Dataset**: 100,000 transaction records with realistic fraud patterns
- **Optimized ClickHouse Database**:
  - MergeTree engine for fast queries
  - Monthly partitioning for efficient data management
  - Primary key on (user_id, transaction_time) for fast lookups
  - Skip indexes for fraud flag, merchant category, and amount ranges
  - LowCardinality columns for categorical data
- **Interactive Streamlit Dashboard**:
  - User transaction lookup
  - Fraud detection statistics
  - Transaction breakdowns by category and device
  - Real-time query performance metrics

## Quick Start

### 1. Start ClickHouse

```bash
docker-compose up -d
```

Wait 10-15 seconds for ClickHouse to fully start.

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 3. Generate Dataset

```bash
python generate_dataset.py
```

This creates `fraud_transactions.csv` with 100,000 transactions.

### 4. Setup ClickHouse Schema

```bash
python setup_clickhouse.py
```

This creates the optimized database schema with indexes.

### 5. Load Data

```bash
python load_data.py
```

This loads the CSV data into ClickHouse (takes ~10-20 seconds).

### 6. Run Streamlit App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

## Database Schema

### Table: `fraud_detection.transactions`

| Column | Type | Description |
|--------|------|-------------|
| transaction_id | String | Unique transaction identifier |
| user_id | String | User identifier |
| transaction_time | DateTime | Transaction timestamp |
| amount | Decimal(10,2) | Transaction amount |
| merchant_id | String | Merchant identifier |
| merchant_category | LowCardinality(String) | Category of merchant |
| user_location | String | User's location |
| merchant_location | String | Merchant's location |
| device_type | LowCardinality(String) | Device used for transaction |
| is_fraud | UInt8 | Fraud flag (0=normal, 1=fraud) |
| hour_of_day | UInt8 | Hour of transaction (0-23) |
| day_of_week | UInt8 | Day of week (0=Monday, 6=Sunday) |
| is_weekend | UInt8 | Weekend flag |
| is_night | UInt8 | Night transaction flag (0-6 AM) |

## Performance Optimizations

1. **MergeTree Engine**: Optimized for analytical queries
2. **Partitioning**: By month (`toYYYYMM`) for efficient data pruning
3. **Primary Key**: `(user_id, transaction_time)` for fast user lookups
4. **Skip Indexes**:
   - Set index on `is_fraud` for fraud filtering
   - Bloom filter on `merchant_category` for category queries
   - MinMax index on `amount` for range queries
5. **LowCardinality**: For categorical columns to reduce memory usage
6. **Batch Insertion**: 10,000 rows per batch for optimal loading

## Usage Examples

### Search by User ID

1. Open the Streamlit app
2. Select a user ID from the dropdown or enter manually (e.g., `USER_000001`)
3. Click "Search"
4. View transaction history, fraud statistics, and breakdowns

### Sample User IDs

- USER_000001
- USER_000050
- USER_001000
- USER_005000

## Query Performance

Typical query times (100K records):
- Single user lookup: <10ms
- Transaction history retrieval: <20ms
- Aggregate statistics: <15ms

## Dataset Statistics

- Total Transactions: 100,000
- Fraud Rate: ~5%
- Unique Users: 10,000
- Unique Merchants: 5,000
- Date Range: 2024 full year
- Amount Range: $1 - $10,000

## Stopping the System

```bash
# Stop ClickHouse
docker-compose down

# To remove data as well
docker-compose down -v
```

## Architecture

```
┌─────────────────┐
│  Streamlit App  │  (User Interface)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   ClickHouse    │  (Database with optimizations)
│   - MergeTree   │
│   - Partitions  │
│   - Indexes     │
└─────────────────┘
```

## Technologies

- **ClickHouse**: High-performance columnar database
- **Streamlit**: Interactive web application framework
- **Pandas**: Data manipulation
- **Faker**: Synthetic data generation
- **Docker**: Containerization

## Future Enhancements

- Machine learning model for fraud prediction
- Real-time fraud detection
- Alert system for suspicious transactions
- Advanced analytics and visualizations
- Multi-user comparison
- Time-series analysis
