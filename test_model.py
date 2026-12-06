from transformers import pipeline

print("Loading FLAN-T5 model...")

chatbot = pipeline(
    "text2text-generation",
    model="google/flan-t5-small",
    device=-1
)

print("Model loaded successfully!")

question = "What is Artificial Intelligence?"

result = chatbot(
    question,
    max_new_tokens=100
)

print("\nQuestion:", question)

print("Answer:", result[0]["generated_text"])