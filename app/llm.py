import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

SCHEMA = "Table sales(id, product, category, amount, sale_date)"

def generate_sql(question):
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        temperature=0,
        messages=[
            {"role": "system", "content": f"Write one MySQL SELECT query. Return only SQL, no markdown.\n{SCHEMA}"},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content.strip()

def explain(question, result):
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL"),
        temperature=0,
        messages=[
            {"role": "system", "content": "Answer in one short sentence using only the given result."},
            {"role": "user", "content": f"Question: {question}\nResult: {result}"},
        ],
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    print(generate_sql("What is the total sales for Electronics?"))