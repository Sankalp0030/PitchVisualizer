import json

def extract_json_from_response(data):
    try:
        raw = data["choices"][0]["message"]["content"].strip()

        # Remove markdown if present
        if raw.startswith("```"):
            raw = raw.strip("`")
            if raw.startswith("json"):
                raw = raw[4:].strip()

        return json.loads(raw)

    except (KeyError, IndexError, TypeError):
        return {
            "error": "Unexpected response structure",
            "raw": data
        }

    except json.JSONDecodeError:
        return {
            "error": "Invalid JSON from model",
            "raw": raw
        }
