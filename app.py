from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# --- Movie data ---
movies = {
    "Avatar 2": {
        "poster": "/static/posters/avatar2.jpg",
        "genre": "Action / Sci-Fi",
        "rating": "PG-13",
        "duration": "3h 12m",
        "showtimes": ["12:00 PM", "3:00 PM", "6:00 PM", "9:00 PM"]
    },
    "Joker 2": {
        "poster": "/static/posters/joker2.jpg",
        "genre": "Drama / Thriller",
        "rating": "R",
        "duration": "2h 55m",
        "showtimes": ["11:00 AM", "2:30 PM", "6:30 PM", "10:00 PM"]
    },
    "Deadpool & Wolverine": {
        "poster": "/static/posters/deadpool.jpg",
        "genre": "Action / Comedy",
        "rating": "R",
        "duration": "2h 40m",
        "showtimes": ["1:00 PM", "4:00 PM", "7:00 PM", "10:30 PM"]
    },
    "Inception": {
        "poster": "/static/posters/inception.jpg",
        "genre": "Sci-Fi / Thriller",
        "rating": "PG-13",
        "duration": "2h 28m",
        "showtimes": ["10:00 AM", "1:00 PM", "4:00 PM", "8:00 PM"]
    }
}

# --- Seats layout ---
seat_rows = ["A", "B", "C", "D", "E"]
seat_cols = 8

# --- Booking storage ---
bookings = {}
user_state = {}

# --- Pricing ---
TICKET_PRICE = 200
SNACKS = {"Popcorn": 100, "Soda": 50}

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/get", methods=["POST"])
def get_bot_response():
    user_message = request.json.get("message")
    user_id = "default_user"

    if user_id not in user_state:
        user_state[user_id] = {"step": None, "movie": None, "show_time": None,
                               "tickets": 0, "seats": [], "snacks": []}

    state = user_state[user_id]

    # --- Movie selection ---
    if state["step"] == "select_movie":
        if user_message in movies:
            state["movie"] = user_message
            state["step"] = "select_time"
            showtimes = movies[user_message]["showtimes"]
            return jsonify({"type": "options",
                            "message": f"🕒 Select a showtime for '{user_message}':",
                            "options": showtimes})
        return jsonify({"type": "text", "message": "⚠️ Pick a movie from the list."})

    # --- Showtime selection ---
    if state["step"] == "select_time":
        if user_message in movies[state["movie"]]["showtimes"]:
            state["show_time"] = user_message
            state["step"] = "choose_tickets"
            return jsonify({"type": "input", "message": "🎫 How many tickets would you like?"})
        return jsonify({"type": "text", "message": "⚠️ Pick a valid showtime."})

    # --- Ticket input ---
    if state["step"] == "choose_tickets":
        try:
            tickets = int(user_message)
            if tickets <= 0:
                raise ValueError
            state["tickets"] = tickets
            state["step"] = "select_seats"

            # Seat grid HTML
            seats_html = "<p>🪑 Select your seats:</p><div>"
            for row in seat_rows:
                for col in range(1, seat_cols + 1):
                    seat_id = f"{row}{col}"
                    seats_html += f"<button class='seat-btn' data-seat='{seat_id}'>{seat_id}</button>"
                seats_html += "<br>"
            seats_html += "<button id='confirm-seats'>Confirm Seats</button></div>"

            return jsonify({"type": "html", "message": seats_html})
        except ValueError:
            return jsonify({"type": "text", "message": "⚠️ Enter a valid number of tickets."})

    # --- Seat selection ---
    if state["step"] == "select_seats":
        if isinstance(user_message, list):
            if len(user_message) != state["tickets"]:
                return jsonify({"type": "text",
                                "message": f"⚠️ You must select exactly {state['tickets']} seats."})
            state["seats"] = user_message
            state["step"] = "choose_snacks"

            snack_html = ""
            for snack in SNACKS:
                snack_html += f"<button onclick=\"sendMessage('{snack}')\">{snack}</button>"
            snack_html += "<button onclick=\"sendMessage('No Snacks')\">No Snacks</button>"

            return jsonify({"type": "html",
                            "message": f"🍿 Select snacks (optional):<br>{snack_html}"})

    # --- Snack selection ---
    if state["step"] == "choose_snacks":
        if user_message != "No Snacks":
            state["snacks"].append(user_message)
            return jsonify({"type": "text", "message": f"✅ {user_message} added. Click 'No Snacks' if done."})

        # Booking confirmation
        booking_id = len(bookings) + 1
        total_cost = state["tickets"] * TICKET_PRICE + sum(SNACKS[s] for s in state["snacks"])
        bookings[booking_id] = {
            "movie": state["movie"],
            "show_time": state["show_time"],
            "tickets": state["tickets"],
            "seats": state["seats"],
            "snacks": state["snacks"],
            "total": total_cost
        }
        summary_html = f"""
        <div class='booking-card'>
            ✅ <strong>Booking Confirmed!</strong><br>
            🎫 Booking ID: {booking_id}<br>
            🎬 Movie: {state['movie']}<br>
            🕒 Showtime: {state['show_time']}<br>
            🪑 Seats: {', '.join(state['seats'])}<br>
            🎟️ Tickets: {state['tickets']}<br>
            🍿 Snacks: {', '.join(state['snacks']) if state['snacks'] else 'None'}<br>
            💰 Total: ₹{total_cost}
        </div>
        """
        # Reset state
        user_state[user_id] = {"step": None, "movie": None, "show_time": None,
                               "tickets": 0, "seats": [], "snacks": []}
        return jsonify({"type": "html", "message": summary_html})

    # --- General commands ---
    msg_lower = str(user_message).lower()
    if msg_lower in ["hi", "hello"]:
        return jsonify({"type": "text", "message": "👋 Hello! I'm MovieBot. Type 'book' to start booking tickets or 'my bookings' to view them."})

    if msg_lower in ["book", "book ticket", "book tickets"]:
        state["step"] = "select_movie"
        movies_html = ""
        for m, info in movies.items():
            movies_html += f"<button onclick=\"sendMessage('{m}')\" style='display:inline-block; margin:8px; text-align:center;'>"
            movies_html += f"<img src='{info['poster']}' width='120'><br>{m}</button>"
        return jsonify({"type": "html", "message": f"🎬 Select a movie:<br>{movies_html}"})

    if msg_lower in ["my bookings", "show bookings", "view bookings"]:
        if not bookings:
            return jsonify({"type": "text", "message": "📭 You have no bookings."})
        msg = ""
        for bid, b in bookings.items():
            msg += f"""
            <div class='booking-card'>
                🎫 <strong>Booking ID:</strong> {bid}<br>
                🎬 <strong>Movie:</strong> {b['movie']}<br>
                🕒 <strong>Showtime:</strong> {b['show_time']}<br>
                🪑 <strong>Seats:</strong> {', '.join(b['seats'])}<br>
                🎟️ <strong>Tickets:</strong> {b['tickets']}<br>
                🍿 <strong>Snacks:</strong> {', '.join(b['snacks']) if b['snacks'] else 'None'}<br>
                💰 <strong>Total:</strong> ₹{b['total']}<br>
                <button onclick="sendMessage('cancel {bid}')">Cancel Booking</button>
            </div>
            """
        return jsonify({"type": "html", "message": msg})

    if msg_lower.startswith("cancel"):
        try:
            bid = int(msg_lower.split()[-1])
            if bid in bookings:
                canceled = bookings.pop(bid)
                return jsonify({"type": "text", "message": f"❌ Booking ID {bid} canceled for '{canceled['movie']}'."})
            return jsonify({"type": "text", "message": "⚠️ Invalid Booking ID."})
        except:
            return jsonify({"type": "text", "message": "⚠️ Could not cancel booking."})

    return jsonify({"type": "text", "message": "🤖 I didn't understand that. Type 'book' to start or 'my bookings' to view your tickets."})


if __name__ == "__main__":
    app.run(debug=True)
