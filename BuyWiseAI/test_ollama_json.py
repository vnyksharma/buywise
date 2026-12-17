import ollama

response = ollama.chat(
    model="qwen2.5:3b",
    messages=[
        {
            "role": "system",
            "content": "Return only JSON with tool search_laptops and arguments budget 65000 and min_ram_gb 16."
        },
        {
            "role": "user",
            "content": "Find laptops under 65000 INR with 16GB RAM"
        }
    ],
    format="json",
    options={"temperature": 0}
)

print(response["message"]["content"])
