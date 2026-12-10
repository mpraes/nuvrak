"""
Read and Write SQL Server via JDBC

Category: dataframe
Tags: jdbc, sqlserver, read, write
Status: collected

Loads from and saves a DataFrame to an external JDBC database table.
"""

jdbcUrl = "jdbc:sqlserver://[DBSERVER]:1433;database=[DATABASE]"
jdbcDF = spark.read.format("jdbc").option("url", jdbcUrl).option("dbtable", "[TABLENAME]").option("user", "[USERNAME]").option("password", "[PASSWORD]").load()
jdbcDF.write.format("jdbc").option("url", jdbcUrl).option("dbtable", "[TABLENAME]").option("user", "[USERNAME]").option("password", "[PASSWORD]").save()
