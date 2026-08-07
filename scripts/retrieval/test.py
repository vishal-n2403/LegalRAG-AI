from openai import OpenAI

client = OpenAI()

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "user", "content": "Explain Section 302 IPC in brief."}
    ]
)

print(response.choices[0].message.content)
