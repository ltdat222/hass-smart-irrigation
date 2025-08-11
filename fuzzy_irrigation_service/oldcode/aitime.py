from openai import OpenAI

client = OpenAI(
  api_key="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"
)

completion = client.chat.completions.create(
  model="gpt-4o-mini",
  store=True,
  messages=[
    {"role": "user", "content": "Hello"}
  ]
)

print(completion.choices[0].message);
