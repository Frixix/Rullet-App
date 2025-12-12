# app.py
from flask import Flask, request, jsonify, render_template
from ruleta_logic import analizar_patron

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/procesar", methods=["POST"])
def procesar():
    data = request.get_json()
    numero = data["numero"]
    mensaje = analizar_patron(numero)
    return jsonify({"mensaje": mensaje})

if __name__ == "__main__":
    app.run(debug=True)
