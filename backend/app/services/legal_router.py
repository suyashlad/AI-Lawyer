from app.utils.llm import AILLM

llm = AILLM()

def route_legal_agent(user_query):
    if not user_query:
        return "No user query found."

    mapping = {
        "murder": "criminal",
        "theft": "criminal",
        "assault": "criminal",
        "contract": "civil",
        "property dispute": "civil",
        "divorce": "civil",
        "fundamental rights": "constitutional",
        "cyber": "cyber",
        "hack": "cyber",
        "gst": "taxation",
        "income tax": "taxation",
        "patent": "ip",
        "copyright": "ip",
    }

    # Detect category
    query_lower = user_query.lower()
    category = None




    # Build prompt for the LLM
    prompt = f"""
You are a legal domain classifier agent.
Based on the user query below, classify the query into the correct legal domain .

Available domains:
- criminal
- civil
- constitutional
- cyber
- taxation
- ip
- general

User Query:
{user_query}

Detected Keyword Category: {mapping}

"""

    # Call LLM
    result = llm.generate_json(prompt)

    return result

