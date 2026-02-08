import streamlit as st
import requests

st.set_page_config(page_title="Churn Prediction Demo", page_icon="📊")

st.title("🚀 Customer Churn Prediction")
st.markdown("แบบจำลองพยากรณ์การยกเลิกบริการลูกค้า (Lab Lecture 9: Spark MLlib)")

# สร้าง Form รับอินพุตจากผู้ใช้
with st.sidebar:
    st.header("📋 ข้อมูลลูกค้า")
    gender = st.selectbox("เพศ (Gender)", ["Male", "Female"])
    sub_type = st.selectbox("ประเภทสมาชิก", ["Basic", "Standard", "Premium"])
    contract = st.selectbox("ประเภทสัญญา", ["Monthly", "Quarterly", "Annual"])
    age = st.slider("อายุ", 18, 80, 30)
    tenure = st.number_input("อายุการใช้งาน (เดือน)", 0, 100, 12)
    usage = st.number_input("ความถี่การใช้งาน", 0, 50, 10)
    calls = st.number_input("จำนวนครั้งที่ติดต่อ Support", 0, 20, 2)
    delay = st.number_input("จำนวนวันที่จ่ายเงินล่าช้า", 0, 30, 0)
    spend = st.number_input("ยอดใช้จ่ายทั้งหมด ($)", 0.0, 5000.0, 500.0)
    interaction = st.number_input("วันนับจากการติดต่อครั้งล่าสุด", 0, 30, 5)

# ปุ่มกดพยากรณ์
if st.button("วิเคราะห์โอกาสการยกเลิกบริการ"):
    # เตรียมข้อมูลส่งไป API
    input_payload = {
        "Age": age,
        "Gender": gender,
        "Tenure": tenure,
        "Usage_Frequency": usage,
        "Support_Calls": calls,
        "Payment_Delay": delay,
        "Subscription_Type": sub_type,
        "Contract_Length": contract,
        "Total_Spend": spend,
        "Last_Interaction": interaction
    }
    
    with st.spinner('กำลังคำนวณผ่าน Spark Cluster...'):
        try:
            # เชื่อมต่อไปยัง FastAPI (ปรับ URL ตามจริง)
            response = requests.post("http://fastapi:8000/predict", json=input_payload)
            res_data = response.json()
            
            # แสดงผลลัพธ์
            st.divider()
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("ผลลัพธ์", res_data["prediction"])
                
            with col2:
                prob = res_data["probability"] * 100
                st.metric("ความน่าจะเป็นในการ Churn", f"{prob:.2f}%")
            
            # การแจ้งเตือน
            if res_data["prediction"] == "Churn":
                st.error("⚠️ ลูกค้าคนนี้มีแนวโน้มจะยกเลิกบริการสูง! ควรติดต่อเสนอโปรโมชั่นพิเศษ")
            else:
                st.success("✅ ลูกค้าคนนี้มีแนวโน้มใช้งานต่อ")
                
        except Exception as e:
            st.error(f"ไม่สามารถติดต่อ API ได้: {e}")