🚀 Big Data Analytics & Scalable ML (Lecture 8-9)
โปรเจกต์นี้เป็นส่วนหนึ่งของวิชา Big Data Analytics โดยเน้นการสร้างระบบนิเวศข้อมูล (Data Ecosystem) ที่รองรับการประมวลผลข้อมูลขนาดใหญ่ ตั้งแต่การจัดเก็บใน Data Lake, การประมวลผลด้วย Spark Cluster, ไปจนถึงการทำ Model Serving ผ่าน API

🏗️ System Architecture
Storage: MinIO (S3-Compatible Data Lake) สำหรับเก็บ Raw Data และ ML Models
Processing: Apache Spark Standalone Cluster (Master + 2 Workers)
Inference: FastAPI สำหรับให้บริการ Prediction Service
Frontend: Streamlit Dashboard สำหรับผู้ใช้งานทั่วไป
Development: JupyterLab สำหรับนักวิทยาศาสตร์ข้อมูล (Data Scientist)
📂 Project Structure

Plaintext


.
├── datasets/           # ข้อมูลดิบ (customer_churn_training.csv / testing.csv)
├── notebooks/          # Jupyter Notebooks สำหรับ Lab 8 และ Lab 9
├── spark/              # Dockerfile และ Configurations ของ Spark Cluster
├── jupyter/            # Dockerfile สำหรับ JupyterLab (Driver Node)
├── fastapi/            # Backend API (Python 3.11 + Java 21 + PySpark)
└── streamlit/          # Frontend Dashboard (UI สำหรับพยากรณ์ Churn)


🛠️ Installation & Setup
1. การเตรียมตัว
ติดตั้ง Docker Desktop
จัดสรร RAM ให้ Docker อย่างน้อย 6-8 GB (เนื่องจากต้องรัน Spark Worker หลายตัว)
2. เริ่มต้นใช้งาน
รันคำสั่งด้านล่างเพื่อ Build และ Start ทุกบริการพร้อมกัน:

docker compose up -d --build


3. ตรวจสอบสถานะการเชื่อมต่อ (Endpoints)
บริการ
URL
การใช้งาน
Streamlit UI
http://localhost:8501
หน้าจอสำหรับกรอกข้อมูลเพื่อพยากรณ์ Churn
FastAPI Docs
http://localhost:8000/docs
ทดสอบ API Endpoint /predict
JupyterLab
http://localhost:8888
เขียนโค้ด PySpark (Token: easytoken)
MinIO Console
http://localhost:9001
ดูไฟล์ใน Data Lake (minioadmin / minioadmin)
Spark Master
http://localhost:8080
ตรวจสอบสถานะ Cluster และ Jobs
Spark History
http://localhost:18080
ดูรายละเอียด Physical Plan และ DAG ของ Job

🧪 Workflow ใน Lab 9
Step 1: Model Training (Jupyter)
ใช้ PySpark สร้าง Pipeline เพื่อประมวลผลข้อมูล customer_churn จาก MinIO:
ทำ StringIndexer และ OneHotEncoder สำหรับข้อมูลหมวดหมู่
ทำ VectorAssembler สำหรับรวม Features
เทรนโมเดล Logistic Regression และบันทึกไว้ที่ s3a://models/churn_prediction_v1
Step 2: Model Deployment (FastAPI)
ตัว Backend จะทำการโหลดโมเดลจาก MinIO โดยอัตโนมัติผ่าน Java 21 Runtime เพื่อใช้ในการทำ Real-time Inference
Step 3: Visualizing & Testing (Streamlit)
ทดสอบกรอกข้อมูลลูกค้าในหน้าเว็บ เพื่อดูความน่าจะเป็นในการยกเลิกบริการ (Churn Probability)

📊 Benchmark Insight
ใน Lab นี้มีการเปรียบเทียบระหว่าง Scikit-learn และ PySpark MLlib:
Scikit-learn: เร็วกว่าเมื่อข้อมูลมีขนาดเล็ก (Small Data) เนื่องจากไม่มี Network Overhead
PySpark: รองรับข้อมูลระดับ Terabytes (Horizontal Scaling) และจัดการ Pipeline ได้เป็นระบบกว่าเมื่อต้องทำงานร่วมกับ Cluster

🧹 Cleanup
เพื่อหยุดการทำงานและล้างข้อมูลทั้งหมด (รวมถึงใน MinIO):

docker compose down -v

Note: โปรเจกต์นี้ได้รับการทดสอบบนระบบปฏิบัติการ Windows/Mac ผ่าน Docker โดยใช้ Java 21 สำหรับความเข้ากันได้ล่าสุดของ PySpark 3.5.0
