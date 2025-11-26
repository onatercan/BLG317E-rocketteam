from flask import Flask, jsonify
from database import get_all_clubs, get_club_by_id

app = Flask(__name__)


@app.route("/")
def home():
    return "TRANSFERMARKT Flask API is running!"


@app.route("/clubs")
def clubs():
    clubs = get_all_clubs(limit=50)
    return jsonify(clubs)


@app.route("/clubs/<int:club_id>")
def club_detail(club_id):
    club = get_club_by_id(club_id)
    if club is None:
        return jsonify({"error": "Club not found"}), 404
    return jsonify(club)


if __name__ == "__main__":
    # debug=True: kod değişince otomatik restart + hata sayfası
    app.run(debug=True)
