from fastapi import FastAPI, Form
from fastapi.responses import HTMLResponse
import pandas as pd
import joblib

# -------------------------------
# Load pipeline and defaults
# -------------------------------
pipe = joblib.load(r"D:\IT-sem5\SGP-project\model_pipeline.pkl")
numeric_defaults = joblib.load(r"D:\IT-sem5\SGP-project\numeric_defaults.pkl")

# -------------------------------
# Initialize FastAPI app
# -------------------------------
app = FastAPI()

# -------------------------------
# Home Page: Form
# -------------------------------
@app.get("/", response_class=HTMLResponse)
def form_page():
    return """
    <html>
        <body style="font-family: Arial; margin: 50px;">
            <h2>Sales Prediction Form</h2>
            <form action="/form_predict" method="post">
                <label>Date:</label><br>
                <input type="date" name="date" required><br><br>
                
                <label>Third Category ID:</label><br>
                <input type="number" name="third_category_id" required><br><br>

                <label>Category Avg Sale:</label><br>
                <input type="number" step="0.01" name="cat_avg_sale" required><br><br>

                <label>Discount:</label><br>
                <input type="number" step="0.01" name="discount" required><br><br>

                <label>Store Avg Sale:</label><br>
                <input type="number" step="0.01" name="store_avg_sale" required><br><br>

                <label>Average Temperature:</label><br>
                <input type="number" step="0.01" name="avg_temperature" required><br><br>

                <button type="submit">Predict</button>
            </form>
        </body>
    </html>
    """

# -------------------------------
# Handle form submission
# -------------------------------
@app.post("/form_predict", response_class=HTMLResponse)
def form_predict(
    date: str = Form(...),
    third_category_id: int = Form(...),
    cat_avg_sale: float = Form(...),
    discount: float = Form(...),
    store_avg_sale: float = Form(...),
    avg_temperature: float = Form(...)
):
    try:
        # 1️⃣ Important features from user
        input_dict = {
            "third_category_id": third_category_id,
            "cat_avg_sale": cat_avg_sale,
            "discount": discount,
            "store_avg_sale": store_avg_sale,
            "avg_temperature": avg_temperature,

            # 2️⃣ Fill other required features with defaults
            "management_group_id": numeric_defaults.get("management_group_id", 0),
            "first_category_id": numeric_defaults.get("first_category_id", 0),
            "second_category_id": numeric_defaults.get("second_category_id", 0),
            "city_id": numeric_defaults.get("city_id", 0),
            "temp_bin": numeric_defaults.get("temp_bin", 0)
        }

        # 3️⃣ Fill any remaining numeric defaults
        for col, val in numeric_defaults.items():
            if col not in input_dict:
                input_dict[col] = val

        # 4️⃣ Convert to DataFrame
        df_input = pd.DataFrame([input_dict])

        # 5️⃣ Predict
        prediction = pipe.predict(df_input)[0]
        result = f"Predicted Sale: {prediction:.2f}"

    except Exception as e:
        result = f"Error: {str(e)}"

    return f"""
    <html>
        <body style="font-family: Arial; margin: 50px;">
            <h2>{result}</h2>
            <a href="/">Go back</a>
        </body>
    </html>
    """
