"""Lecture 8 helper: create a SparkSession connected to the cluster + MinIO (S3A).

Usage in notebook:
    from spark_connect import get_spark
    spark = get_spark(app_name="Lecture8-Lab")
"""
import os
from pyspark.sql import SparkSession

def get_spark(app_name: str = "Lecture8-Lab") -> SparkSession:
    master = os.getenv("SPARK_MASTER", "spark://spark-master:7077")
    driver_host = os.getenv("SPARK_DRIVER_HOST", "jupyter")

    builder = (
        SparkSession.builder
        .appName(app_name)
        .master(master)
        .config("spark.driver.host", driver_host)
        .config("spark.driver.bindAddress", "0.0.0.0")
        .config("spark.eventLog.enabled", "true")
        .config("spark.eventLog.dir", "file:/opt/spark/events")
        .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
        .config("spark.hadoop.fs.s3a.access.key", "minioadmin")
        .config("spark.hadoop.fs.s3a.secret.key", "minioadmin")
        .config("spark.hadoop.fs.s3a.path.style.access", "true")
        .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
        .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
        .config("spark.hadoop.fs.s3a.aws.credentials.provider", "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
        .config("spark.jars", "/opt/spark/jars/hadoop-aws-3.3.4.jar,/opt/spark/jars/aws-java-sdk-bundle-1.12.262.jar")
    )
    return builder.getOrCreate()
