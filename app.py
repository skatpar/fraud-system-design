"""
Streamlit app for fraud detection system
"""
import streamlit as st
import clickhouse_connect
import pandas as pd
import time

# Page configuration
st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="🔍",
    layout="wide"
)

@st.cache_resource
def get_clickhouse_client():
    """Create and cache ClickHouse connection"""
    try:
        client = clickhouse_connect.get_client(
            host='localhost',
            port=8123,
            username='default',
            password=''
        )
        return client
    except Exception as e:
        st.error(f"Failed to connect to ClickHouse: {str(e)}")
        return None

def get_user_transactions(client, user_id):
    """Fetch all transactions for a given user"""
    query = """
    SELECT
        transaction_id,
        user_id,
        transaction_time,
        amount,
        merchant_id,
        merchant_category,
        user_location,
        merchant_location,
        device_type,
        is_fraud,
        hour_of_day,
        day_of_week,
        is_weekend,
        is_night
    FROM fraud_detection.transactions
    WHERE user_id = {user_id:String}
    ORDER BY transaction_time DESC
    """

    result = client.query(query, parameters={'user_id': user_id})
    columns = [
        'transaction_id', 'user_id', 'transaction_time', 'amount',
        'merchant_id', 'merchant_category', 'user_location',
        'merchant_location', 'device_type', 'is_fraud',
        'hour_of_day', 'day_of_week', 'is_weekend', 'is_night'
    ]

    df = pd.DataFrame(result.result_rows, columns=columns)
    return df

def get_user_stats(client, user_id):
    """Get statistics for a user"""
    query = """
    SELECT
        COUNT(*) as total_transactions,
        SUM(is_fraud) as fraud_count,
        SUM(amount) as total_spent,
        AVG(amount) as avg_transaction,
        MAX(amount) as max_transaction,
        MIN(transaction_time) as first_transaction,
        MAX(transaction_time) as last_transaction
    FROM fraud_detection.transactions
    WHERE user_id = {user_id:String}
    """

    result = client.query(query, parameters={'user_id': user_id})
    if result.result_rows:
        row = result.result_rows[0]
        return {
            'total_transactions': row[0],
            'fraud_count': row[1],
            'total_spent': row[2],
            'avg_transaction': row[3],
            'max_transaction': row[4],
            'first_transaction': row[5],
            'last_transaction': row[6]
        }
    return None

def get_all_users(client):
    """Get list of all users"""
    query = "SELECT DISTINCT user_id FROM fraud_detection.transactions ORDER BY user_id LIMIT 1000"
    result = client.query(query)
    return [row[0] for row in result.result_rows]

def main():
    st.title("🔍 Fraud Detection System")
    st.markdown("### Transaction Analysis Dashboard")

    # Connect to ClickHouse
    client = get_clickhouse_client()

    if client is None:
        st.error("Cannot connect to ClickHouse. Please ensure the database is running.")
        st.info("Run: `docker-compose up -d` to start ClickHouse")
        return

    # Sidebar
    st.sidebar.header("Search Parameters")

    # Get list of users for dropdown
    try:
        users = get_all_users(client)
        if not users:
            st.warning("No data found in database. Please run the data loading scripts first.")
            return
    except Exception as e:
        st.error(f"Error fetching users: {str(e)}")
        return

    # User ID input
    user_input_method = st.sidebar.radio(
        "Select input method:",
        ["Select from list", "Enter manually"]
    )

    if user_input_method == "Select from list":
        user_id = st.sidebar.selectbox("Select User ID:", users)
    else:
        user_id = st.sidebar.text_input("Enter User ID:", value="USER_000001")

    search_button = st.sidebar.button("Search", type="primary")

    if search_button and user_id:
        with st.spinner(f"Fetching data for {user_id}..."):
            start_time = time.time()

            # Get user statistics
            stats = get_user_stats(client, user_id)

            if stats is None or stats['total_transactions'] == 0:
                st.warning(f"No transactions found for user {user_id}")
                return

            # Get user transactions
            transactions_df = get_user_transactions(client, user_id)

            query_time = time.time() - start_time

            # Display statistics
            st.markdown(f"## User Profile: `{user_id}`")

            # Key metrics
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("Total Transactions", f"{stats['total_transactions']:,}")

            with col2:
                fraud_rate = (stats['fraud_count'] / stats['total_transactions'] * 100) if stats['total_transactions'] > 0 else 0
                st.metric(
                    "Fraudulent",
                    f"{stats['fraud_count']:,}",
                    delta=f"{fraud_rate:.1f}%",
                    delta_color="inverse"
                )

            with col3:
                st.metric("Total Spent", f"${stats['total_spent']:,.2f}")

            with col4:
                st.metric("Avg Transaction", f"${stats['avg_transaction']:.2f}")

            with col5:
                st.metric("Max Transaction", f"${stats['max_transaction']:.2f}")

            # Timeline
            st.markdown("### Activity Timeline")
            col1, col2 = st.columns(2)
            with col1:
                st.info(f"**First Transaction:** {stats['first_transaction']}")
            with col2:
                st.info(f"**Last Transaction:** {stats['last_transaction']}")

            # Fraud alert
            if stats['fraud_count'] > 0:
                st.error(f"⚠️ **ALERT:** This user has {stats['fraud_count']} fraudulent transaction(s)!")

            # Transaction breakdown
            st.markdown("### Transaction Breakdown")

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("#### By Category")
                category_stats = transactions_df.groupby('merchant_category').agg({
                    'transaction_id': 'count',
                    'amount': 'sum',
                    'is_fraud': 'sum'
                }).reset_index()
                category_stats.columns = ['Category', 'Count', 'Total Amount', 'Fraud Count']
                category_stats = category_stats.sort_values('Total Amount', ascending=False)
                st.dataframe(category_stats, use_container_width=True, hide_index=True)

            with col2:
                st.markdown("#### By Device Type")
                device_stats = transactions_df.groupby('device_type').agg({
                    'transaction_id': 'count',
                    'amount': 'sum',
                    'is_fraud': 'sum'
                }).reset_index()
                device_stats.columns = ['Device', 'Count', 'Total Amount', 'Fraud Count']
                device_stats = device_stats.sort_values('Count', ascending=False)
                st.dataframe(device_stats, use_container_width=True, hide_index=True)

            # Recent transactions
            st.markdown("### Recent Transactions")

            # Add color coding for fraud
            def highlight_fraud(row):
                if row['is_fraud'] == 1:
                    return ['background-color: #ffcccc'] * len(row)
                return [''] * len(row)

            # Format display
            display_df = transactions_df[[
                'transaction_id', 'transaction_time', 'amount',
                'merchant_category', 'merchant_location', 'device_type', 'is_fraud'
            ]].copy()

            display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:.2f}")
            display_df['is_fraud'] = display_df['is_fraud'].apply(lambda x: '🚨 FRAUD' if x == 1 else '✅ Normal')

            st.dataframe(
                display_df.style.apply(highlight_fraud, axis=1),
                use_container_width=True,
                hide_index=True
            )

            # Performance metrics
            st.sidebar.markdown("---")
            st.sidebar.markdown("### Query Performance")
            st.sidebar.success(f"Query executed in {query_time*1000:.2f}ms")
            st.sidebar.info(f"Rows returned: {len(transactions_df)}")

    # Database info
    st.sidebar.markdown("---")
    st.sidebar.markdown("### Database Info")
    try:
        total_count = client.query('SELECT COUNT(*) FROM fraud_detection.transactions').result_rows[0][0]
        st.sidebar.info(f"Total transactions: {total_count:,}")

        fraud_count = client.query('SELECT COUNT(*) FROM fraud_detection.transactions WHERE is_fraud = 1').result_rows[0][0]
        st.sidebar.info(f"Fraudulent: {fraud_count:,} ({fraud_count/total_count*100:.2f}%)")
    except:
        pass

if __name__ == "__main__":
    main()
