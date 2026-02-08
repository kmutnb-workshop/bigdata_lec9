from spark_connect import get_spark

spark = get_spark("Lecture8-SmokeTest")
df = spark.range(0, 1000).withColumnRenamed("id", "x")
df.write.mode("overwrite").parquet("s3a://datasets/demo/range.parquet")
print("Wrote parquet to s3a://datasets/demo/range.parquet")

df2 = spark.read.parquet("s3a://datasets/demo/range.parquet")
print("Count:", df2.count())
df2.show(10)
