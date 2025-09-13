# Part 1: Imports and Data Setup
import pandas as pd
import sqlalchemy as sa
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Define the file path to your downloaded dataset
DATA_FILE = 'social_media_ad_optimization.csv'
DB_FILE = 'ad_campaign_db.sqlite'

# Part 2: Data Loading, Cleaning, and Database Population
if not os.path.exists(DATA_FILE):
    print(f"Error: The file '{DATA_FILE}' was not found. Please download it from Kaggle and place it in the project folder.")
else:
    try:
        df = pd.read_csv(DATA_FILE)
        print("Dataset loaded successfully!")
    except Exception as e:
        print(f"An error occurred while loading the dataset: {e}")
        df = None

    if df is not None:
        print("\nInitial data info:")
        df.info()

        # Data Cleaning and Preparation
        df.dropna(subset=['ad_id', 'user_id', 'clicks', 'conversion'], inplace=True)
        
        # Rename a column for easier use in queries
        if 'time_spent_on_ad' in df.columns:
            df.rename(columns={'time_spent_on_ad': 'time_spent'}, inplace=True)

        if 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        engine = sa.create_engine(f'sqlite:///{DB_FILE}')
        
        df.to_sql('ad_interactions', engine, if_exists='replace', index=False)
        print(f"\nCleaned data successfully loaded into SQL table 'ad_interactions' in '{DB_FILE}'")

# Part 3: SQL Queries for Deeper Analysis
        query_1 = """
        SELECT
            ad_category,
            SUM(clicks) AS total_clicks,
            SUM(conversion) AS total_conversions
        FROM
            ad_interactions
        GROUP BY
            ad_category
        ORDER BY
            total_conversions DESC;
        """
        df_results_1 = pd.read_sql(query_1, engine)
        print("\n--- Ad Performance by Category ---")
        print(df_results_1)

        query_2 = """
        SELECT
            ad_platform,
            SUM(clicks) AS total_clicks,
            SUM(conversion) AS total_conversions
        FROM
            ad_interactions
        GROUP BY
            ad_platform
        ORDER BY
            total_conversions DESC;
        """
        df_results_2 = pd.read_sql(query_2, engine)
        print("\n--- Ad Performance by Platform ---")
        print(df_results_2)

        query_3 = """
        SELECT
            gender,
            SUM(clicks) AS total_clicks,
            SUM(conversion) AS total_conversions
        FROM
            ad_interactions
        GROUP BY
            gender
        ORDER BY
            total_conversions DESC;
        """
        df_results_3 = pd.read_sql(query_3, engine)
        print("\n--- Ad Performance by Gender ---")
        print(df_results_3)
        
        query_4 = """
        SELECT
            user_id,
            SUM(time_spent) AS total_time_spent
        FROM
            ad_interactions
        GROUP BY
            user_id
        ORDER BY
            total_time_spent DESC
        LIMIT 5;
        """
        df_results_4 = pd.read_sql(query_4, engine)
        print("\n--- Top 5 Most Engaged Users ---")
        print(df_results_4)

# Part 4: Data Visualization
# This part of the script creates plots and then shows them all at once.

        # Plot 1: Ad Performance by Category
        plt.figure(figsize=(12, 7))
        sns.barplot(x='ad_category', y='total_conversions', data=df_results_1, palette='magma', hue='ad_category', legend=False)
        plt.title('Total Conversions by Ad Category', fontsize=16)
        plt.xlabel('Ad Category', fontsize=12)
        plt.ylabel('Total Conversions', fontsize=12)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig('total_conversions_by_category.png')

        # Plot 2: Ad Performance by Platform
        plt.figure(figsize=(10, 6))
        sns.barplot(x='ad_platform', y='total_conversions', data=df_results_2, palette='viridis', hue='ad_platform', legend=False)
        plt.title('Total Conversions by Ad Platform', fontsize=16)
        plt.xlabel('Ad Platform', fontsize=12)
        plt.ylabel('Total Conversions', fontsize=12)
        plt.tight_layout()
        plt.savefig('total_conversions_by_platform.png')

        # Plot 3: Ad Performance by Gender
        plt.figure(figsize=(8, 6))
        sns.barplot(x='gender', y='total_conversions', data=df_results_3, palette='plasma', hue='gender', legend=False)
        plt.title('Total Conversions by Gender', fontsize=16)
        plt.xlabel('Gender', fontsize=12)
        plt.ylabel('Total Conversions', fontsize=12)
        plt.tight_layout()
        plt.savefig('total_conversions_by_gender.png')

        # Plot 4: Top 5 Users by Time Spent
        plt.figure(figsize=(10, 6))
        sns.barplot(x='total_time_spent', y='user_id', data=df_results_4, palette='viridis', hue='user_id', legend=False)
        plt.title('Top 5 Users by Total Time Spent on Ads', fontsize=16)
        plt.xlabel('Total Time Spent (seconds)', fontsize=12)
        plt.ylabel('User ID', fontsize=12)
        plt.tight_layout()
        plt.savefig('top_5_users_by_time_spent.png')

        # Show all plots at once
        plt.show()

        # Close the database connection
        engine.dispose()