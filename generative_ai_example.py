import google.generativeai as genai

# Configure API key
genai.configure(api_key="AIzaSyA4nm0gFbnyXG0dSpwqt1WAdx2FEK6EvFQ")

# Initialize Gemini model
model = genai.GenerativeModel("gemini-1.5-flash")

# Generate a response
response = model.generate_content("Hello, how are you?")
print("Generated Response:", response.text)  # Added label to check output
