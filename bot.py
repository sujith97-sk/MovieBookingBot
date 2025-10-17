from chatterbot import ChatBot
from chatterbot.trainers import ChatterBotCorpusTrainer, ListTrainer

# Create chatbot
chatbot = ChatBot('MovieBot')

# Train with English corpus
trainer = ChatterBotCorpusTrainer(chatbot)
trainer.train('chatterbot.corpus.english')

# Custom conversation training
custom_conversations = [
    "Hi",
    "Hello! I'm MovieBot. I can help you book movie tickets.",
    "Book tickets",
    "Sure! Which movie would you like to watch?",
    "Thank you",
    "You're welcome!",
]
trainer = ListTrainer(chatbot)
trainer.train(custom_conversations)

# Sample data for movies and their showtimes
available_movies = {
    "Avatar 2": ["12:00 PM", "3:00 PM", "6:00 PM", "9:00 PM"],
    "Joker 2": ["11:00 AM", "2:30 PM", "6:30 PM", "10:00 PM"],
    "Deadpool & Wolverine": ["1:00 PM", "4:00 PM", "7:00 PM", "10:30 PM"],
    "Inception": ["10:00 AM", "1:00 PM", "4:00 PM", "8:00 PM"]
}

# Booking system memory
bookings = {}


def show_bookings():
    if not bookings:
        print("\nYou don’t have any bookings yet.\n")
        return

    print("\nYour Bookings:")
    for booking_id, details in bookings.items():
        print(f"""
            Booking ID: {booking_id}
            Movie: {details['movie']}
            Show Time: {details['show_time']}
            Tickets: {details['tickets']}
        """)
    print("")


def book_ticket():
    """Book a new movie ticket."""
    print("\nLet's book your movie tickets!")
    print("Available movies:")

    # Display movies
    for i, movie in enumerate(available_movies.keys(), start=1):
        print(f"{i}. {movie}")

    # Ask user to choose a movie by number
    while True:
        try:
            movie_choice = int(input("Select a movie number: "))
            movie_list = list(available_movies.keys())
            if 1 <= movie_choice <= len(movie_list):
                movie = movie_list[movie_choice - 1]
                break
            else:
                print("Please enter a valid number.")
        except ValueError:
            print("Please enter a valid number.")

    # Show available show times
    print(f"\nAvailable showtimes for {movie}:")
    for i, time in enumerate(available_movies[movie], start=1):
        print(f"{i}. {time}")

    # Ask user to choose showtime
    while True:
        try:
            time_choice = int(input("Select a showtime number: "))
            if 1 <= time_choice <= len(available_movies[movie]):
                show_time = available_movies[movie][time_choice - 1]
                break
            else:
                print("Please enter a valid number.")
        except ValueError:
            print("Please enter a valid number.")

    # Ask number of tickets
    while True:
        try:
            num_tickets = int(input("How many tickets would you like to book? "))
            if num_tickets > 0:
                break
            else:
                print("Please enter at least one ticket.")
        except ValueError:
            print("Please enter a valid number.")

    booking_id = len(bookings) + 1
    bookings[booking_id] = {
        "movie": movie,
        "show_time": show_time,
        "tickets": num_tickets
    }

    print(f"\nBooking Confirmed! Your Booking ID is {booking_id}.")
    print(f"Movie: {movie}\nTime: {show_time}\nTickets: {num_tickets}\n")


def chat():
    print("MovieBot is online! Type 'book' to book tickets, 'my bookings' to view them, or 'exit' to quit.\n")
    while True:
        user_input = input("You: ").strip().lower()

        if user_input in ['exit', 'quit']:
            print("Goodbye! Enjoy your movie!")
            break

        elif user_input in ['book', 'book ticket', 'book tickets']:
            book_ticket()

        elif user_input in ['my bookings', 'show bookings', 'view bookings']:
            show_bookings()

        else:
            response = chatbot.get_response(user_input)
            print("MovieBot:", response)

if __name__ == "__main__":
    chat()


def get_bot_reply(user_message):
    """
    This function allows Flask to use the same MovieBot logic.
    """
    user_input = user_message.strip().lower()

    if user_input in ['exit', 'quit']:
        return "👋 Goodbye! Enjoy your movie!"

    elif user_input in ['book', 'book ticket', 'book tickets']:
        return "🎬 Please open the console version to use ticket booking for now."

    elif user_input in ['my bookings', 'show bookings', 'view bookings']:
        if not bookings:
            return "📭 You don’t have any bookings yet."
        else:
            msg = "🎟️ Your Bookings:\n"
            for bid, details in bookings.items():
                msg += f"Booking ID: {bid} | Movie: {details['movie']} | Time: {details['show_time']} | Tickets: {details['tickets']}\n"
            return msg

    else:
        response = chatbot.get_response(user_message)
        return str(response)
