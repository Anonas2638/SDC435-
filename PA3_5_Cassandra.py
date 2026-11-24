# Name: Anosha Naseri
# Date: November 24, 2026
# Assignment: 3.5 Performance Assessment
# Python Application Accessing a Column Family Database
# Purpose: Perform CRUD operations on a Cassandra database
# using a menu-driven Python application.

import json
from cassandra.cluster import Cluster

# Connect to Cassandra
print("Connecting to Cassandra database...")
cluster = Cluster()
session = cluster.connect()

# Create the Amazon keyspace
session.execute("""
    CREATE KEYSPACE IF NOT EXISTS Amazon
    WITH replication = {
        'class': 'SimpleStrategy',
        'replication_factor': 1
    };
""")

session.set_keyspace('amazon')

# Create the Reviews table
session.execute("""
    CREATE TABLE IF NOT EXISTS Reviews (
        review_id text PRIMARY KEY,
        product_id text,
        reviewer_id text,
        stars int,
        review_body text,
        review_title text,
        product_category text
    );
""")

# Create the ProductCategories table
session.execute("""
    CREATE TABLE IF NOT EXISTS ProductCategories (
        product_id text,
        stars int,
        language text,
        product_category text,
        PRIMARY KEY (product_category, stars, product_id)
    );
""")

# Import data from the JSON file
print("Importing data from JSON file...")

with open('dataset_en_dev.json', 'r') as file:
    for line in file:
        data = json.loads(line)

        session.execute("""
            INSERT INTO Reviews (
                review_id, product_id, reviewer_id,
                stars, review_body, review_title,
                product_category
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s);
        """, (
            data['review_id'],
            data['product_id'],
            data['reviewer_id'],
            int(data['stars']),
            data['review_body'],
            data['review_title'],
            data['product_category']
        ))

        session.execute("""
            INSERT INTO ProductCategories (
                product_id, stars, language,
                product_category
            )
            VALUES (%s, %s, %s, %s);
        """, (
            data['product_id'],
            int(data['stars']),
            data['language'],
            data['product_category']
        ))

print("Data imported successfully!")

# Display the menu and accept user input
while True:
    print("\nType in a number and press enter to execute the menu option.")
    print("1. Display product category list")
    print("2. Display high (4+) star review count")
    print("3. Display low (1) star review count")
    print("4. Enter a query")
    print("5. Add/Remove table columns")
    print("6. Delete tables")
    print("7. Delete keyspace")
    print("8. Exit the program")

    choice = input("Enter your choice: ")

    try:

        # Display all distinct product categories
        if choice == '1':
            print("\nProduct Category List:")

            results = session.execute("""
                SELECT DISTINCT product_category
                FROM ProductCategories;
            """)

            for row in results:
                print(row)

        # Display count of 4-star and higher reviews
        elif choice == '2':
            category = input("Enter product category: ")

            results = session.execute("""
                SELECT COUNT(*) FROM Reviews
                WHERE product_category = %s
                AND stars >= 4 ALLOW FILTERING;
            """, (category,))

            print("Number of 4-star and higher reviews:",
                  results.one().count)

        # Display count of 1-star reviews
        elif choice == '3':
            category = input("Enter product category: ")

            results = session.execute("""
                SELECT COUNT(*) FROM Reviews
                WHERE product_category = %s
                AND stars = 1 ALLOW FILTERING;
            """, (category,))

            print("Number of 1-star reviews:",
                  results.one().count)

        # Allow the user to execute CQL SELECT statements
        elif choice == '4':
            query = input("Enter a CQL SELECT statement: ")

            if query.strip().upper().startswith("SELECT "):
                results = session.execute(query)

                for row in results:
                    print(row)
            else:
                print("Only SELECT statements are allowed.")

        # Allow the user to add or remove table columns
        elif choice == '5':
            table = input(
                "Enter table name (Reviews or ProductCategories): "
            ).lower()

            if table not in ['reviews', 'productcategories']:
                print("Invalid table name.")
                continue

            action = input("Enter ADD or DROP: ").upper()
            column = input("Enter column name: ")

            if not column.isidentifier():
                print("Invalid column name.")
                continue

            if action == 'ADD':
                datatype = input("Enter column data type: ")

                query = (
                    f"ALTER TABLE {table} "
                    f"ADD {column} {datatype};"
                )

                session.execute(query)
                print("Column added successfully!")

            elif action == 'DROP':
                query = f"ALTER TABLE {table} DROP {column};"
                session.execute(query)
                print("Column removed successfully!")

            else:
                print("Invalid action.")

        # Allow the user to delete tables
        elif choice == '6':
            table = input(
                "Enter table name (Reviews or ProductCategories): "
            ).lower()

            if table in ['reviews', 'productcategories']:
                session.execute(f"DROP TABLE IF EXISTS {table};")
                print("Table deleted successfully!")
            else:
                print("Invalid table name.")

        # Allow the user to delete the Amazon keyspace
        elif choice == '7':
            session.execute("DROP KEYSPACE IF EXISTS Amazon;")
            print("Amazon keyspace deleted successfully!")

        # Exit the program
        elif choice == '8':
            print("Exiting the program...")
            cluster.shutdown()
            break

        else:
            print("Invalid choice. Please enter a number from 1 to 8.")

    except Exception as error:
        print("Error:", error)
