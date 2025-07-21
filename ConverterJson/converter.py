import json


def format_data():
    with open("fine_tune_ollama.json", "r", encoding="utf-8") as infile, open("ollama_dataset.json", "w", encoding="utf-8") as outfile:
        for line in infile:
            data = json.loads(line)
            messages = data["messages"]
            user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")
            assistant_msg = next((m["content"] for m in messages if m["role"] == "assistant"), "")
            new_format = {
                "instruction": user_msg.strip(),
                "output": assistant_msg.strip()
            }
            outfile.write(json.dumps(new_format, ensure_ascii=False) + "\n")

format_data()