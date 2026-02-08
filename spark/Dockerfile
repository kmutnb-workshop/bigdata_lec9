FROM apache/spark:3.5.1

USER root
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates && rm -rf /var/lib/apt/lists/*

# --- Install Python 3.11 via Miniforge (works on both amd64 and arm64) ---
# Fixes: PYTHON_VERSION_MISMATCH between Jupyter driver (3.11) and executor (3.8)
RUN curl -fsSL "https://github.com/conda-forge/miniforge/releases/latest/download/Miniforge3-$(uname -s)-$(uname -m).sh" -o /tmp/miniforge.sh && \
    bash /tmp/miniforge.sh -b -p /opt/miniforge && \
    rm /tmp/miniforge.sh && \
    /opt/miniforge/bin/conda install -y -q python=3.11 && \
    /opt/miniforge/bin/conda clean -afy

ENV PYSPARK_PYTHON=/opt/miniforge/bin/python
ENV PYSPARK_DRIVER_PYTHON=/opt/miniforge/bin/python

# --- S3A/MinIO support (hadoop-aws + aws-sdk-bundle)
# NOTE: Versions are chosen to match Hadoop 3.3.x family used by Spark 3.5.x.
# If you see classpath conflicts, align these with your Spark image's Hadoop version.
ARG HADOOP_AWS_VERSION=3.3.4
ARG AWS_SDK_BUNDLE_VERSION=1.12.262

RUN curl -fL -o /opt/spark/jars/hadoop-aws-${HADOOP_AWS_VERSION}.jar       https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/${HADOOP_AWS_VERSION}/hadoop-aws-${HADOOP_AWS_VERSION}.jar &&     curl -fL -o /opt/spark/jars/aws-java-sdk-bundle-${AWS_SDK_BUNDLE_VERSION}.jar       https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/${AWS_SDK_BUNDLE_VERSION}/aws-java-sdk-bundle-${AWS_SDK_BUNDLE_VERSION}.jar

# Create event log directory
RUN mkdir -p /opt/spark/events && chown -R 185:0 /opt/spark/events

USER 185
