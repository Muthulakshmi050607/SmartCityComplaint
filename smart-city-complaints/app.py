import streamlit as st
from PIL import Image
import io

from src.image_classifier import classify_image
from src.pipeline import predict_complaint
from src.tweet_fetcher import fetch_many
from src import database as db
from src.urgent import detect_urgent # New Import

# Initialize Database
db.init_db()

st.set_page_config(page_title="Smart City Portal", layout="wide")

st.sidebar.title("Navigation")
role = st.sidebar.radio("Select Your Role:", ["Citizen Portal", "Municipal Admin Dashboard"])

# ---------------- CITIZEN PORTAL ----------------
if role == "Citizen Portal":
    st.title("🏙️ Citizen Complaint Portal")
    st.write("Submit your civic issues here. Our AI will automatically route it to the right department.")

    st.subheader("Submit a Complaint")
    input_mode = st.radio("Choose Input Method:", ["Type Text", "Tweet URL", "Upload Image"])

    if input_mode == "Type Text":
        text_input = st.text_area("Describe your issue:")
        if st.button("Submit Complaint"):
            if text_input:
                with st.spinner("AI is processing..."):
                    result = predict_complaint(text_input)
                    
                    # --- SMART OVERRIDE LOGIC ---
                    if detect_urgent(text_input) and ("fire" in text_input.lower() or "blaze" in text_input.lower()):
                        result['department'] = "Fire & Rescue"
                        result['priority'] = "HIGH"
                    # ----------------------------

                    ticket_id = db.add_ticket(text_input, result['department'], result['priority'], result['sentiment'])
                    st.success(f"✅ Complaint Submitted! Your Tracking ID is: **#{ticket_id}**")
                    st.info(f"AI Analysis -> Department: {result['department']} | Priority: {result['priority']}")
            else:
                st.warning("Please enter a complaint.")

    elif input_mode == "Tweet URL":
        url_input = st.text_input("Enter Tweet URL:")
        if st.button("Fetch & Submit"):
            if url_input:
                with st.spinner("Fetching tweet and processing..."):
                    fetched = fetch_many([url_input])
                    if fetched and 'text' in fetched[0]:
                        text = fetched[0]['text']
                        result = predict_complaint(text)
                        
                        # --- SMART OVERRIDE LOGIC ---
                        if detect_urgent(text) and ("fire" in text.lower() or "blaze" in text.lower()):
                            result['department'] = "Fire & Rescue"
                            result['priority'] = "HIGH"
                        # ----------------------------

                        ticket_id = db.add_ticket(text, result['department'], result['priority'], result['sentiment'])
                        st.success(f"✅ Tweet Submitted! Your Tracking ID is: **#{ticket_id}**")
                    else:
                        st.error("Failed to fetch tweet.")

    elif input_mode == "Upload Image":
        uploaded_file = st.file_uploader("Upload a photo of the civic issue:", type=["jpg", "jpeg", "png"])
        if uploaded_file is not None:
            image = Image.open(uploaded_file).convert("RGB")
            st.image(image, caption="Uploaded Image", width=300)
            
            if st.button("Analyze & Submit Image"):
                with st.spinner("AI is analyzing the image..."):
                    preds = classify_image(image)
                    category = preds[0]['label'].title()
                    confidence = preds[0]['score'] * 100
                    
                    if "Fire" in category or "Electric" in category:
                        dept = "Fire & Rescue"
                        priority = "HIGH"
                    elif "Road" in category or "Pothole" in category:
                        dept = "Roads & Potholes"
                        priority = "MEDIUM"
                    elif "Garbage" in category or "Waste" in category:
                        dept = "Sanitation & Garbage"
                        priority = "MEDIUM"
                    else:
                        dept = "General Administration"
                        priority = "LOW"
                        
                    ticket_id = db.add_ticket(f"Image Complaint: {category}", dept, priority, "Negative")
                    st.success(f"✅ Image Analyzed & Submitted! Your Tracking ID is: **#{ticket_id}**")
                    st.info(f"AI Detected: {category} ({confidence:.1f}%) | Routed to: {dept} | Priority: {priority}")

    st.divider()
    st.subheader("Track Your Complaint")
    track_id = st.number_input("Enter your Ticket ID:", min_value=1, step=1)
    if st.button("Check Status"):
        tickets = db.get_tickets()
        found = [t for t in tickets if t[0] == track_id]
        if found:
            ticket = found[0]
            st.write(f"**Complaint:** {ticket[1]}")
            st.write(f"**Department:** {ticket[2]}")
            st.write(f"**Status:** {ticket[5]}")
        else:
            st.error("Ticket ID not found.")

# ---------------- MUNICIPAL ADMIN DASHBOARD ----------------
else:
    st.title("🏢 Municipal Admin Dashboard")
    st.write("Manage incoming complaints by department.")

    dept_filter = st.selectbox("Filter by Department:", ["All Departments", "Drainage", "Electricity / Power", "Fire & Rescue", "Roads & Potholes", "Sanitation & Garbage", "Street Lighting", "Water Supply"])
    
    tickets = db.get_tickets(dept_filter)

    if not tickets:
        st.info("No complaints found for this department.")
    else:
        for t in tickets:
            ticket_id, complaint, dept, priority, sentiment, status = t
            
            with st.expander(f"Ticket #{ticket_id} | {dept} | {priority} Priority | Status: {status}"):
                st.write(f"**Complaint:** {complaint}")
                st.write(f"**Sentiment:** {sentiment}")
                
                if status == "Pending":
                    if st.button(f"Mark Ticket #{ticket_id} as Resolved", key=f"resolve_{ticket_id}"):
                        db.resolve_ticket(ticket_id)
                        st.rerun()