# Concept: Big Data Analytics & Scalable ML (Lecture 8–9) — Churn Prediction

## ภาพรวมโปรเจคนี้ทำอะไร
โปรเจคนี้เป็น “สแตกทดลอง (lab stack)” สำหรับสาธิตการทำงานแบบ End-to-End ตั้งแต่ **Data Lake → Spark Processing/ML Pipeline → Model Artifact → Inference API → Web UI** โดยโจทย์คือ **พยากรณ์การยกเลิกบริการของลูกค้า (Customer Churn Prediction)** ด้วย PySpark MLlib

สิ่งที่ได้จากโปรเจคนี้คือระบบตัวอย่างที่ “รันได้จริง” บน Docker เพื่อให้เห็นภาพการทำงานร่วมกันของหลายบริการในงาน Big Data/ML Ops เบื้องต้น (เก็บข้อมูล/โมเดลเป็น artifact และเรียกใช้งานผ่าน API/UI)

## สถาปัตยกรรมโดยย่อ (Services)
- **MinIO (S3-compatible Data Lake)**: เก็บ Raw Dataset, Analytics outputs, Models, และ artifacts อื่น ๆ ผ่าน S3A
- **Apache Spark Standalone Cluster**: Spark Master + Workers สำหรับประมวลผลและเทรนโมเดล
- **Spark History Server**: ดู event log / DAG / stages เพื่อเก็บหลักฐานการรันงาน
- **JupyterLab**: พื้นที่ทำงานสำหรับเตรียมข้อมูลและสร้าง Spark ML Pipeline (Lab 8–9 notebooks)
- **FastAPI (Inference Service)**: โหลด `PipelineModel` ที่บันทึกไว้ใน MinIO แล้วให้บริการทำนายแบบ real-time ผ่าน REST API
- **Streamlit (UI Demo)**: ฟอร์มกรอกข้อมูลลูกค้าและแสดงผลการทำนายจาก FastAPI

## Workflow หลักของงาน (แนวคิดการไหลของข้อมูล)
1) **Seed Raw Data เข้า Data Lake**  
   `customer_churn_training.csv` และ `customer_churn_testing.csv` ถูกคัดลอกเข้า bucket `datasets` (path แนว `s3a://datasets/churn/raw/`)

2) **(ต่อจาก Lab 8) เตรียม Data Product / Gold**  
   ผลลัพธ์ที่ใช้ใน Lab 9 มักอ้างถึง gold parquet เช่น `s3a://analytics/churn/gold_partitioned/`

3) **สร้าง Spark ML Pipeline และเทรนโมเดล (Lab 9 Notebook)**  
   สร้าง pipeline (เช่น StringIndexer/OneHotEncoder → VectorAssembler → Model)  
   ทำ evaluation / tuning (เช่น CrossValidator + ParamGrid) และวัด metrics (เช่น ROC-AUC)

4) **บันทึกโมเดลเป็น Artifact ลง Data Lake**  
   เซฟเป็น `PipelineModel` ไปที่ `s3a://models/churn_prediction_v1` (ค่าเริ่มต้นที่ฝั่ง API จะโหลด path นี้)

5) **ให้บริการพยากรณ์ผ่าน FastAPI**  
   Endpoint หลักคือ `POST /predict` รับฟีเจอร์ลูกค้า → รัน `model.transform()` → ตอบผล `prediction` และ `probability`

6) **ทดสอบ/สาธิตผ่าน Streamlit UI**  
   ผู้ใช้กรอกข้อมูลบน UI → UI เรียก FastAPI → แสดงผลและคำแนะนำเบื้องต้น

## เครื่องมือ/เทคโนโลยีที่ใช้
- **Containerization/Orchestration**
  - Docker, Docker Compose (`docker-compose.yml`)
- **Data Lake**
  - MinIO (S3 API), MinIO Client (`mc`) สำหรับสร้าง bucket และ seed ไฟล์
- **Big Data Processing**
  - Apache Spark 3.5.x (Standalone)
  - Spark History Server + Event Log (เก็บไว้ใน volume `spark_events`)
  - S3A Connector: `hadoop-aws` + `aws-java-sdk-bundle` (เพื่อให้ Spark อ่าน/เขียนไป MinIO ได้)
- **ML**
  - PySpark MLlib (`PipelineModel`, ML Pipeline, CrossValidator/ParamGridBuilder ใน notebook)
- **Backend API**
  - FastAPI, Uvicorn
  - Pydantic (กำหนด schema request)
- **Frontend Demo**
  - Streamlit
  - requests (เรียก API)
- **Runtime**
  - Python 3.11 (ทั้งฝั่ง FastAPI/Streamlit และ Jupyter image)
  - Java 17 (สำหรับ PySpark runtime ฝั่ง FastAPI/Jupyter; cluster image ก็มีส่วนจัดการ Python ให้ตรงกัน)

## โครงสร้างโฟลเดอร์สำคัญ
- `datasets/`: ไฟล์ข้อมูลดิบสำหรับ seed เข้า MinIO
- `notebooks/`: โน้ตบุ๊ก Lab 8–9 (เตรียมข้อมูล, สร้าง ML pipeline, เทรน/ประเมิน/บันทึกโมเดล)
- `spark/`: Dockerfile และ config ของ Spark cluster (`spark/conf/spark-defaults.conf`)
- `jupyter/`: Dockerfile สำหรับ JupyterLab (driver node + S3A jars)
- `fastapi/`: โค้ด inference API (`main.py`) + requirements + Dockerfile
- `streamlit/`: โค้ด UI (`app.py`) + requirements + Dockerfile

## จุดที่ “ตั้งใจให้เรียนรู้” จากโปรเจคนี้
- แยกบทบาทของบริการ: **storage / processing / serving / UI**
- แนวคิด artifact: dataset / model / metrics / logs เก็บซ้ำและเรียกคืนได้
- การเชื่อม Spark กับ S3-compatible storage ผ่าน **S3A**
- การนำโมเดลที่เทรนด้วย Spark MLlib ไปใช้งานจริงในรูป **API + UI**

