# ใช้ Python 3.8 ให้ตรงกับ Spark workers (apache/spark:3.5.1 ใช้ 3.8) เพื่อไม่ให้เกิด PYTHON_VERSION_MISMATCH
FROM jupyter/scipy-notebook:python-3.8

USER root
RUN apt-get update && apt-get install -y --no-install-recommends openjdk-17-jre-headless curl ca-certificates &&     rm -rf /var/lib/apt/lists/*

# PySpark client that matches Spark cluster version; MinIO Python client for data ingestion
RUN pip install --no-cache-dir pyspark==3.5.1 minio

# --- S3A/MinIO jars on driver side too (safe even if executors do most FS work)
ARG HADOOP_AWS_VERSION=3.3.4
ARG AWS_SDK_BUNDLE_VERSION=1.12.262
RUN mkdir -p /opt/spark/jars && \
    curl -fL -o /opt/spark/jars/hadoop-aws-${HADOOP_AWS_VERSION}.jar \
      https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/${HADOOP_AWS_VERSION}/hadoop-aws-${HADOOP_AWS_VERSION}.jar && \
    curl -fL -o /opt/spark/jars/aws-java-sdk-bundle-${AWS_SDK_BUNDLE_VERSION}.jar \
      https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/${AWS_SDK_BUNDLE_VERSION}/aws-java-sdk-bundle-${AWS_SDK_BUNDLE_VERSION}.jar

# Copy S3A JARs into PySpark's own jars directory so the driver JVM can find them
RUN cp /opt/spark/jars/hadoop-aws-${HADOOP_AWS_VERSION}.jar \
       /opt/spark/jars/aws-java-sdk-bundle-${AWS_SDK_BUNDLE_VERSION}.jar \
       $(python -c "import pyspark; print(pyspark.__path__[0])")/jars/

COPY spark_connect.py /home/jovyan/spark_connect.py

USER jovyan
