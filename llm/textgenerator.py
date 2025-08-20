from openai import OpenAI
import random
import re
from llm.client import client
import json

def generate_possible_text():

    # TODO: Include explanation or smth (make it educational), teach like they are 5
    # Define the prompt structure
    risk_levels = ["low", "moderate", "high"]
    topics = ["school", "work", "family", "friends", "shopping", "banking", "social media", "government", 
              "health", "insurance", "travel", "entertainment", "dating", "housing", "charity"]
    format = [

        {"type": "email",
        "format": ("Generated Text: \\n Sender email: [x] \\n title: [x] \\n body: [x] \\n"
        "Explanation: xxx")},

        {"type": "text message",
         "format": ("Generated Text: xxx"
        "Explanation: xxx")}

    ]
    rand_chosen_risk_level = random.choice(risk_levels)
    rand_chosen_format = random.choice(format)
    chosen_type = rand_chosen_format["type"]
    chosen_format = rand_chosen_format["format"]
    chosen_topic = random.choice(topics)
    
    prompt = (
        f"Generate a new {chosen_type} regarding {chosen_topic} in no longer than 150 words."
        f"It's likelihood of being a scam is {rand_chosen_risk_level}\n"
        "Your generated text must fit the given risk level and type.\n"
        "Respond in the following structure\n"
        f"{chosen_format}\n"
        "Your explanation should be educational and easy to understand."
    )

    system_prompt = (
        "I need assistance for generating a scam detection quiz, so you will generate emails and text messages that are of various risk levels: low, moderate, high, you must also strictly follow the structure. "
        "In order to not hint the user, the message should not include give-away words like 'scam', 'phishing', 'fraud', etc."
        "For text messages: \\n"
        "Generated Text: xxx \\n"
        "Explanation: xxx \\n"
        "For emails: \\n"
        "Generated text: \\n Sender email: x \\n title: x \\n body: x \\n "
        "Explanation: xxx \\n"
        "You can use example.com if you want to include links."
    )


    # Call the OpenAI API with the GPT-3.5-turbo-0125 model
    response = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.5,
        # max_tokens=150
    )

    # Extract the generated response from the API
    generated_text = response.choices[0].message.content
    print("\n\ngenerated_text: ", generated_text)

    scam_likelihood = rand_chosen_risk_level
    explanation = f"The risk level is {rand_chosen_risk_level}" # default explanation

    # parse generated text
    split_text = generated_text.split("Explanation:")
    generated_text = split_text[0].replace("Generated Text:", "").strip()
    explanation = split_text[1]

    

    return {"risk": scam_likelihood, "generated_text": generated_text, "explanation": explanation}


def generate_quiz_from_text(text):
    """Generates a new quiz scenario based on the provided text."""
    
    prompt = f"""
    Based on the following text, create a new, fictional but related quiz scenario.
    The new scenario should use similar phishing techniques or themes found in the original text, but be a completely different story.
    
    Original Text:
    ---
    {text}
    ---

    Your task is to return a JSON object with the following structure:
    {{
      "risk": "High/Moderate/Low",
      "generated_text": "The full text of the new fictional scenario (e.g., an email body, a text message).",
      "explanation": "A detailed explanation of why the new scenario has the assigned risk level, pointing out the suspicious elements."
    }}
    """

    system_prompt = (
        "You are a creative security educator. Your goal is to generate a new, educational phishing scenario based on a real example. "
        "The new scenario should be distinct but inspired by the original. "
        "You must respond with a single, valid JSON object and nothing else."
    )

    response = client.chat.completions.create(
        model="qwen-plus",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7, # Higher temperature for more creative scenarios
        response_format={"type": "json_object"}
    )
    
    generated_text = response.choices[0].message.content
    print("\n\nGenerated Quiz JSON:\n", generated_text)

    try:
        data = json.loads(generated_text)
        return {
            "risk": data.get("risk", "N/A"),
            "generated_text": data.get("generated_text", "Failed to generate scenario."),
            "explanation": data.get("explanation", "Failed to generate explanation.")
        }
    except (json.JSONDecodeError, KeyError) as e:
        print(f"Error parsing quiz generation response: {e}")
        return {
            "risk": "Error",
            "generated_text": "Could not parse the model's response.",
            "explanation": "An error occurred during generation."
        }