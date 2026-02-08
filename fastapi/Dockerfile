FROM python:3.11-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# ติดตั้ง Java 17 (รองรับ PySpark 3.5 อย่างเต็มที่ — Java 21 ยังมี bug)
RUN apt-get update && apt-get install -y --no-install-recommends \
    openjdk-17-jre-headless \
    curl \
    procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# ตั้ง JAVA_HOME แบบ portable (รองรับทั้ง amd64 และ arm64)
RUN ln -sfn $(dirname $(dirname $(readlink -f $(which java)))) /opt/java
ENV JAVA_HOME=/opt/java

# ดาวน์โหลด Hadoop AWS JARs ล่วงหน้า (ไม่ต้องดาวน์โหลดตอน runtime)
RUN mkdir -p /opt/spark-extra-jars && \
    curl -sL https://repo1.maven.org/maven2/org/apache/hadoop/hadoop-aws/3.3.4/hadoop-aws-3.3.4.jar \
         -o /opt/spark-extra-jars/hadoop-aws-3.3.4.jar && \
    curl -sL https://repo1.maven.org/maven2/com/amazonaws/aws-java-sdk-bundle/1.12.262/aws-java-sdk-bundle-1.12.262.jar \
         -o /opt/spark-extra-jars/aws-java-sdk-bundle-1.12.262.jar

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
