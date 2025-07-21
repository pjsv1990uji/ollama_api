import json

def convert_chat_to_unsloth_format(chat_data):
    messages = chat_data["messages"]
    system_msg = next((m["content"] for m in messages if m["role"] == "system"), "")
    user_msg = next((m["content"] for m in messages if m["role"] == "user"), "")
    assistant_msg = next((m["content"] for m in messages if m["role"] == "assistant"), "")

    # instruction = "{}\n\n{}".format(system_msg, user_msg)
    instruction = "{}".format(user_msg)
    output = assistant_msg

    return {"instruction": instruction, "output": output}


with open("fine_tune_dataset.jsonl", "r", encoding="utf-8") as f:
    data = [convert_chat_to_unsloth_format(json.loads(line)) for line in f]


with open("dataset_unsloth.json", "w", encoding="utf-8") as f:
    for item in data:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")