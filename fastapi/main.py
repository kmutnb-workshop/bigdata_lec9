from fastapi import FastAPI
from pydantic import BaseModel
from pyspark.sql import SparkSession
from pyspark.ml import PipelineModel
from pyspark.sql import types as T
import os

app = FastAPI(title="Spark ML Churn Prediction API")

# ---------- Lazy-loaded globals ----------
_spark = None
_model = None

MODEL_PATH = os.getenv("MODEL_PATH", "s3a://models/churn_prediction_v1")


def get_spark():
    """สร้าง SparkSession แบบ local mode (ไม่ต้องต่อ cluster)"""
    global _spark
    if _spark is None:
        _spark = (
            SparkSession.builder
            .appName("ChurnInference")
            .master("local[*]")
            .config("spark.jars", ",".join([
                "/opt/spark-extra-jars/hadoop-aws-3.3.4.jar",
                "/opt/spark-extra-jars/aws-java-sdk-bundle-1.12.262.jar",
            ]))
            .config("spark.hadoop.fs.s3a.endpoint",
                    os.getenv("MINIO_ENDPOINT", "http://minio:9000"))
            .config("spark.hadoop.fs.s3a.access.key",
                    os.getenv("MINIO_ACCESS_KEY", "minioadmin"))
            .config("spark.hadoop.fs.s3a.secret.key",
                    os.getenv("MINIO_SECRET_KEY", "minioadmin"))
            .config("spark.hadoop.fs.s3a.path.style.access", "true")
            .config("spark.hadoop.fs.s3a.connection.ssl.enabled", "false")
            .config("spark.hadoop.fs.s3a.impl",
                    "org.apache.hadoop.fs.s3a.S3AFileSystem")
            .config("spark.hadoop.fs.s3a.aws.credentials.provider",
                    "org.apache.hadoop.fs.s3a.SimpleAWSCredentialsProvider")
            .config("spark.driver.memory", "1g")
            .config("spark.ui.enabled", "false")
            .getOrCreate()
        )
    return _spark


def get_model():
    """โหลด Model แบบ lazy — โหลดครั้งแรกที่มี request เข้ามาเท่านั้น"""
    global _model
    if _model is None:
        spark = get_spark()
        _model = PipelineModel.load(MODEL_PATH)
    return _model


# ---------- Schema ----------
class CustomerData(BaseModel):
    Age: float
    Gender: str
    Tenure: float
    Usage_Frequency: float
    Support_Calls: float
    Payment_Delay: float
    Subscription_Type: str
    Contract_Length: str
    Total_Spend: float
    Last_Interaction: float


# ---------- Endpoints ----------
@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/predict")
async def predict(data: CustomerData):
    spark = get_spark()
    model = get_model()

    # กำหนด schema ให้ตรงกับที่ใช้ตอน train (ชื่อ column มี _ ไม่มีช่องว่าง, numeric เป็น Double)
    schema = T.StructType([
        T.StructField("Age", T.DoubleType()),
        T.StructField("Gender", T.StringType()),
        T.StructField("Tenure", T.DoubleType()),
        T.StructField("Usage_Frequency", T.DoubleType()),
        T.StructField("Support_Calls", T.DoubleType()),
        T.StructField("Payment_Delay", T.DoubleType()),
        T.StructField("Subscription_Type", T.StringType()),
        T.StructField("Contract_Length", T.StringType()),
        T.StructField("Total_Spend", T.DoubleType()),
        T.StructField("Last_Interaction", T.DoubleType()),
    ])

    row = [
        float(data.Age), data.Gender, float(data.Tenure),
        float(data.Usage_Frequency), float(data.Support_Calls),
        float(data.Payment_Delay), data.Subscription_Type,
        data.Contract_Length, float(data.Total_Spend),
        float(data.Last_Interaction),
    ]

    sdf = spark.createDataFrame([row], schema=schema)

    prediction_df = model.transform(sdf)
    result = prediction_df.select("prediction", "probability").collect()[0]

    return {
        "prediction": "Churn" if result[0] == 1.0 else "Not Churn",
        "probability": float(result[1][1])  # ค่าความน่าจะเป็นของ Class 1 (Churn)
    }
