import ollama

response = ollama.embed(
    model="nomic-embed-text",
    input="ASUS Vivobook 15 has 16GB RAM and 512GB SSD."
)

print("Embedding model working!")
print("Vector dimensions:", len(response["embeddings"][0]))
