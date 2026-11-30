# Name: Anosha Naseri
# Date: November 30, 2026
# Assignment: 4.5 Performance Assessment
# Python Application Accessing a Graph Database
# Purpose: Perform CRUD operations on a Neo4j graph database.

import json
from neo4j import GraphDatabase

# Connect to the local Neo4j database
URI = "bolt://127.0.0.1:7687"
AUTH = ("neo4j", "Password1")

print("Connecting to local Neo4j database...")

driver = GraphDatabase.driver(URI, auth=AUTH)
session = driver.session(database="neo4j")

# Import data from the JSON file
print("Importing data from file...")

dataList = []

with open("dataset_en_dev.json", "r", encoding="utf-8") as file:
    for line in file:
        dataList.append(json.loads(line))

# Create Category nodes
print("Creating Category nodes...")

session.run("""
    UNWIND $data AS item
    MERGE (:Category {name: item.product_category})
""", data=dataList).consume()

# Create Product nodes
print("Creating Product nodes...")

session.run("""
    UNWIND $data AS item
    MERGE (:Product {name: item.product_id})
""", data=dataList).consume()

# Create Review nodes
print("Creating Review nodes...")

session.run("""
    UNWIND $data AS item
    MERGE (r:Review {review_id: item.review_id})
    SET r.title = item.review_title,
        r.content = item.review_body,
        r.stars = toInteger(item.stars)
""", data=dataList).consume()

# Create Reviewer nodes
print("Creating Reviewer nodes...")

session.run("""
    UNWIND $data AS item
    MERGE (:Reviewer {name: item.reviewer_id})
""", data=dataList).consume()

# Connect Products to Categories
print("Connecting Products to Categories...")

session.run("""
    UNWIND $data AS item
    MATCH (p:Product {name: item.product_id})
    MATCH (c:Category {name: item.product_category})
    MERGE (p)-[:CLASSIFIED_AS]->(c)
""", data=dataList).consume()

# Connect Reviewers to Reviews
print("Connecting Reviews to Reviewers...")

session.run("""
    UNWIND $data AS item
    MATCH (r:Review {review_id: item.review_id})
    MATCH (u:Reviewer {name: item.reviewer_id})
    MERGE (u)-[:WROTE]->(r)
""", data=dataList).consume()

# Connect Products to Reviews
print("Connecting Reviews to Products...")

session.run("""
    UNWIND $data AS item
    MATCH (p:Product {name: item.product_id})
    MATCH (r:Review {review_id: item.review_id})
    MERGE (p)-[:HAS_REVIEW]->(r)
""", data=dataList).consume()

# Display the application menu
while True:

    print("\nType in a number and press enter to execute the menu option.")
    print("1. Create a new node")
    print("2. Create a new relationship")
    print("3. Count Products per Category")
    print("4. Count Reviews per Reviewer")
    print("5. Delete a category")
    print("6. Delete all relationships")
    print("7. Delete all nodes")
    print("8. Exit the program")

    choice = input("Enter your choice: ")

    try:

        # Option 1: Create a new node
        if choice == "1":

            label = input(
                "Enter node label (Category, Product, Review, Reviewer): "
            ).strip().capitalize()

            if label in ["Category", "Product", "Reviewer"]:

                name = input("Enter node name: ")

                query = "CREATE (n:" + label + " {name: $name})"
                session.run(query, name=name).consume()

                print("Node created successfully!")

            elif label == "Review":

                title = input("Enter review title: ")
                content = input("Enter review content: ")
                stars = int(input("Enter number of stars (1-5): "))

                if stars < 1 or stars > 5:
                    print("Stars must be between 1 and 5.")
                    continue

                session.run("""
                    CREATE (:Review {
                        title: $title,
                        content: $content,
                        stars: $stars
                    })
                """, title=title,
                     content=content,
                     stars=stars).consume()

                print("Review node created successfully!")

            else:
                print("Invalid node label.")

        # Option 2: Create a new relationship
        elif choice == "2":

            print("1. Product to Category")
            print("2. Product to Review")

            relationship = input("Select relationship type: ")
            product = input("Enter product name: ")

            if relationship == "1":

                category = input("Enter category name: ")

                result = session.run("""
                    MATCH (p:Product {name: $product})
                    MATCH (c:Category {name: $category})
                    MERGE (p)-[:CLASSIFIED_AS]->(c)
                    RETURN count(*) AS total
                """, product=product, category=category)

                if result.single()["total"] > 0:
                    print("Relationship saved successfully!")
                else:
                    print("Product or Category not found.")

            elif relationship == "2":

                title = input("Enter review title: ")

                result = session.run("""
                    MATCH (p:Product {name: $product})
                    MATCH (r:Review {title: $title})
                    MERGE (p)-[:HAS_REVIEW]->(r)
                    RETURN count(*) AS total
                """, product=product, title=title)

                if result.single()["total"] > 0:
                    print("Relationship saved successfully!")
                else:
                    print("Product or Review not found.")

            else:
                print("Invalid relationship type.")

        # Option 3: Count Products per Category
        elif choice == "3":

            category = input("Enter category name: ")

            result = session.run("""
                MATCH (p:Product)-[:CLASSIFIED_AS]->
                      (c:Category {name: $category})
                RETURN count(DISTINCT p) AS total
            """, category=category)

            total = result.single()["total"]

            print(category, "has", total, "products!")

        # Option 4: Count Reviews per Reviewer
        elif choice == "4":

            reviewer = input("Enter reviewer name (reviewer_id): ")

            result = session.run("""
                MATCH (u:Reviewer {name: $reviewer})
                      -[:WROTE]->(r:Review)
                RETURN count(DISTINCT r) AS total
            """, reviewer=reviewer)

            total = result.single()["total"]

            print(reviewer, "has", total, "reviews!")

        # Option 5: Delete a Category node
        elif choice == "5":

            category = input("Enter category name to delete: ")

            result = session.run("""
                MATCH (c:Category {name: $category})
                DETACH DELETE c
            """, category=category).consume()

            print("Category nodes deleted:",
                  result.counters.nodes_deleted)

        # Option 6: Delete all relationships
        elif choice == "6":

            result = session.run("""
                MATCH ()-[r]->()
                DELETE r
            """).consume()

            print("Relationships deleted:",
                  result.counters.relationships_deleted)

            print("All relationships removed.")

        # Option 7: Delete all nodes
        elif choice == "7":

            result = session.run("""
                MATCH (n)
                DETACH DELETE n
            """).consume()

            print("Nodes deleted:",
                  result.counters.nodes_deleted)

            print("All nodes removed.")

        # Option 8: Exit the program
        elif choice == "8":

            print("Exiting the program...")
            break

        else:
            print("Invalid choice. Please try again.")

    except Exception as error:
        print("Error:", error)

# Close the database connection
session.close()
driver.close()
