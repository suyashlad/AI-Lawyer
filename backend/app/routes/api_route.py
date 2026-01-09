from flask import Blueprint,request,jsonify
from app.services.legal_router import route_legal_agent

chat_blueprint = Blueprint("chat", __name__)

@chat_blueprint.route("/ask",methods=["POST"])
def chat_laywer():
    data = request.json
    user_query = data.get("query")
    
    if not user_query:
        return jsonify({"error": "Query is required"}), 400
    try:
        res = route_legal_agent(user_query)
        return jsonify({"response": res})
    except Exception as e:
        return jsonify({"msg":"got unexcpeted error.","error":str(e)}),500
