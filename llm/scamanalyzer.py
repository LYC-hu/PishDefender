import time
import json
from llm.client import client

def analyze_text_for_scam(text):
    # Prompt updated to request a structured detailed_report
    prompt = f"""
    Analyze the following text and return a JSON object with the specified structure.
    Text to analyze: "{text}"

    JSON structure to follow:
    {{
      "risk_level": "High/Moderate/Low",
      "risk_type": "A short description of the scam type (e.g., Phishing Scam Indicators Found)",
      "confidence_score": "A score from 0 to 100",
      "recommended_actions": [
        {{
          "title": "Short action title 1",
          "description": "Brief description for action 1."
        }},
        {{
          "title": "Short action title 2",
          "description": "Brief description for action 2."
        }}
      ],
      "detailed_report": {{
        "reasons": [
            "A point-by-point explanation of why the text is suspicious.",
            "Another reason or observation."
        ],
        "evidence": [
            "Direct quote from the text that is suspicious.",
            "Another piece of evidence from the text."
        ],
        "expanded_next_steps": [
            "A detailed, numbered list of actions the user should take.",
            "Another detailed step."
        ]
      }}
    }}
    """

    system_prompt = (
        "You are an expert scam detection analyst. You must respond with a single, valid JSON object that strictly "
        "adheres to the requested structure. Do not include any text or markdown formatting before or after the JSON object."
    )

    start_time = time.time()
    response = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        response_format={"type": "json_object"}
    )
    response_time = time.time() - start_time
    generated_text = response.choices[0].message.content
    print("\n\nLLM Response JSON:\n", generated_text)

    # Parse the JSON response, now with a structured detailed_report
    try:
        data = json.loads(generated_text)
        scam_likelihood = data.get("risk_level", "N/A")
        risk_type = data.get("risk_type", "")
        confidence_score = int(data.get("confidence_score", 0))
        recommended_actions = data.get("recommended_actions", [])
        # Extract the structured report or provide a default structure on failure
        scam_report = data.get("detailed_report", {
            "reasons": ["Report generation failed."],
            "evidence": ["-"],
            "expanded_next_steps": ["Please try again."]
        })

    except (json.JSONDecodeError, ValueError, KeyError) as e:
        print(f"Error parsing LLM JSON response: {e}")
        scam_likelihood = "Error"
        risk_type = "Response Parsing Error"
        confidence_score = 0
        recommended_actions = []
        scam_report = {
            "reasons": ["Could not parse the model's response."],
            "evidence": ["-"],
            "expanded_next_steps": ["Please try again."]
        }

    return scam_likelihood, risk_type, confidence_score, recommended_actions, scam_report, response_time
