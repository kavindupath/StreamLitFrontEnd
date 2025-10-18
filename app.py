import streamlit as st
import requests
from PIL import Image
import io
import pandas as pd


# Your FastAPI endpoint
API_URL = "http://127.0.0.1:8000/predict/"

st.title(":blue[NutriSnap]")
st.subheader("Food Detection & Calorie Estimation")


# Upload image
uploaded_file = st.file_uploader("Upload a dish image", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    image = Image.open(uploaded_file)

    # Create two columns: image on left, results on right
    col1, col2 = st.columns([1, 2])  

    with col1:
        st.image(image, caption="Uploaded Dish", width="content")

    with col2:
        if st.button(":green[Analyze Dish]"):
            # Prepare file for request
            files = {
                "file": (
                    uploaded_file.name,
                    io.BytesIO(uploaded_file.getvalue()),
                    uploaded_file.type
                )
            }

            response = requests.post(API_URL, files=files)

            if response.status_code == 200:
                result = response.json()

                st.subheader("Detected Foods and Nutrition Details")
                for item in result["foods"]:
                    st.write(f"**{item['name']}** - {item['calories']} kcal")

                    # --- Get top 5 nutrients ---
                    nutrients = item["nutrition"].get("foodNutrients", [])
                    sorted_nutrients = sorted(
                        nutrients, key=lambda x: x.get("amount", 0), reverse=True
                    )[:5]

                    # Convert to DataFrame for display
                    df = pd.DataFrame(
                        [
                            {
                                "Nutrient": n["nutrient"]["name"],
                                "Amount": n["amount"],
                                "Unit": n["nutrient"]["unitName"],
                            }
                            for n in sorted_nutrients
                        ]
                    )

                    st.table(df)

                # Total Calories
                st.markdown(
                    f"<h4 style='color:goldenrod'>Total Calories: "
                    f"<span style='color:goldenrod'>{result['total_calories']} kcal</span></h4>",
                    unsafe_allow_html=True
                )

                # Meal summary
                st.markdown(
                    f"<h5 style='color:#ff3333'>Meal Improvement suggestion: "
                    f"<span style='color:green'>{result["meal_summary"]}</span></h5>",
                    unsafe_allow_html=True
                )


            else:
                st.error("Error from API: " + response.text)
