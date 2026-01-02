from flask import Flask, request, jsonify
from flask_cors import CORS
from tavily import TavilyClient

app = Flask(__name__)
CORS(app)

# 🔑 Tavily API
tavily = TavilyClient(api_key="YOUR_TAVILY_API_KEY")

# ---------------- PLANNER AGENT ----------------
def planner_agent(query, summary_type):
    """
    Decides what actions are needed
    """
    plan = {
        "query": query,
        "depth": "advanced",
        "summary_type": summary_type,
        "max_results": 5
    }
    return plan


# ---------------- SEARCHER AGENT ----------------
def searcher_agent(plan):
    """
    Fetches data from Tavily
    """
    response = tavily.search(
        query=plan["query"],
        search_depth=plan["depth"],
        max_results=plan["max_results"],
        include_answer=True
    )
    return response


# ---------------- WRITER AGENT ----------------
def writer_agent(search_results, summary_type):
    """
    Generates short or long summary
    """
    if summary_type == "short":
        return search_results.get("answer", "No short summary found.")

    # Long summary
    long_summary = ""
    for result in search_results.get("results", []):
        content = result.get("content", "")
        long_summary += content + "\n\n"

    return long_summary if long_summary else "No detailed summary found."


# ---------------- MAIN API ----------------
@app.route("/search", methods=["POST"])
def research_pipeline():
    data = request.json
    query = data.get("query")
    summary_type = data.get("type", "short")

    if not query:
        return jsonify({"summary": "Query is required."})

    # Step 1: Plan
    plan = planner_agent(query, summary_type)

    # Step 2: Search
    search_results = searcher_agent(plan)

    # Step 3: Write
    final_summary = writer_agent(search_results, summary_type)

    return jsonify({
        "query": query,
        "summary": final_summary
    })


if __name__ == "__main__":
    app.run(debug=True)
