"""
Read and Write PostgreSQL via JDBC

Category: dataframe
Tags: learning-spark, jdbc, postgresql, read, write
Status: collected

Reads from and writes to a PostgreSQL table using both option() and the jdbc() helper method.
"""

jdbcDF1 = (spark.read.format("jdbc")
 .option("url", "jdbc:postgresql://[DBSERVER]")
 .option("dbtable", "[SCHEMA].[TABLENAME]")
 .option("user", "[USERNAME]")
 .option("password", "[PASSWORD]")
 .load())

(jdbcDF2.write.jdbc(
    "jdbc:postgresql:[DBSERVER]",
    "[SCHEMA].[TABLENAME]",
    properties={"user": "[USERNAME]", "password": "[PASSWORD]"},
))
