## Week 1 - Performance Assessment 1.8

**File:** Week1-PA2.py

**Description:**
This Python application connects to a Redis key-value database
and allows users to perform CRUD operations through an interactive
menu. Users can create sets, retrieve set members, update members,
delete individual sets, and clear the database.

**Technologies Used:**
- Python 3
- Redis
- Redis-py library
- Ubuntu Linux


## Week 2 - MongoDB Document Database

### AmazonReviewManager.py

This Python application uses PyMongo to perform CRUD operations on the Amazon MongoDB database and ReviewData collection. It includes an interactive menu that allows users to add reviews, retrieve documents, search by star ratings or keywords, update review fields, delete individual documents, delete all documents, and remove the collection.

**Assignment:** 2.5 Performance Assessment - Python Application Accessing a Document Database


## Week 3 – Performance Assessment 3.5

**File:** PA3_5_Cassandra.py

This Python application uses the Cassandra driver to perform CRUD operations on a column family database. It creates the Amazon keyspace, imports JSON data into the Reviews and ProductCategories tables, and provides an interactive menu for retrieving data, counting reviews, executing CQL SELECT statements, modifying table columns, deleting tables, and deleting the keyspace.


## Week 4 – Neo4j Graph Database

**reviewGraph.py**

Python application that connects to a Neo4j graph database and imports Amazon product review data from a JSON file. The application creates Category, Product, Review, and Reviewer nodes and establishes relationships between them.

Features:
- Create new nodes and relationships.
- Count products per category.
- Count reviews per reviewer.
- Delete category nodes.
- Delete all relationships and nodes.
- Interactive menu for performing database operations.

**Dependency:** Neo4j Python driver (`neo4j`).
