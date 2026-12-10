"""
Read Relational Table via JDBC

Category: dataframe
Tags: jdbc, mysql, read, database
Status: collected

Loads a relational database table into a PySpark DataFrame over JDBC.
"""

dataframe_mysql = spark.read.format("jdbc").options(
    url="jdbc:mysql://localhost:3306/pysparkdb",
    driver="org.mariadb.jdbc.Driver",
    dbtable="authors",
    user="user",
    password="password",
).load()
