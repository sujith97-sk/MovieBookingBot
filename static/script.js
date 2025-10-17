const chatBox = document.getElementById("chat-box");
const userInput = document.getElementById("user-input");
const sendBtn = document.getElementById("send-btn");

function sendMessage(message) {
    let payload = message;
    if (!Array.isArray(message)) {
        payload = message.toString();
        const userMsg = document.createElement("div");
        userMsg.className = "user-msg";
        userMsg.innerText = message;
        chatBox.appendChild(userMsg);
        chatBox.scrollTop = chatBox.scrollHeight;
    }

    fetch("/get", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: payload })
    })
    .then(res => res.json())
    .then(data => {
        if (!data) return;

        if (data.type === "text") {
            const botMsg = document.createElement("div");
            botMsg.className = "bot-msg";
            botMsg.innerText = data.message;
            chatBox.appendChild(botMsg);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
        else if (data.type === "html") {
            const botMsg = document.createElement("div");
            botMsg.className = "bot-msg";
            botMsg.innerHTML = data.message;
            chatBox.appendChild(botMsg);
            chatBox.scrollTop = chatBox.scrollHeight;

            const seatButtons = botMsg.querySelectorAll(".seat-btn");
            if (seatButtons.length) {
                const selectedSeats = new Set();
                seatButtons.forEach(btn => {
                    btn.onclick = () => {
                        const seat = btn.dataset.seat;
                        if (selectedSeats.has(seat)) {
                            selectedSeats.delete(seat);
                            btn.style.background = "#333";
                        } else {
                            selectedSeats.add(seat);
                            btn.style.background = "#ffce00";
                        }
                    }
                });

                const confirmBtn = botMsg.querySelector("#confirm-seats");
                if (confirmBtn) {
                    confirmBtn.onclick = () => {
                        if (selectedSeats.size === 0) {
                            alert("Select at least one seat!");
                            return;
                        }
                        sendMessage(Array.from(selectedSeats));
                    }
                }
            }
        }
        else if (data.type === "options") {
            const botMsg = document.createElement("div");
            botMsg.className = "bot-msg";
            let optionsHTML = "";
            data.options.forEach(opt => {
                optionsHTML += `<button onclick="sendMessage('${opt}')">${opt}</button> `;
            });
            botMsg.innerHTML = `<p>${data.message}</p>${optionsHTML}`;
            chatBox.appendChild(botMsg);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
        else if (data.type === "input") {
            const botMsg = document.createElement("div");
            botMsg.className = "bot-msg";
            botMsg.innerText = data.message;
            chatBox.appendChild(botMsg);
            chatBox.scrollTop = chatBox.scrollHeight;
        }
    });
}

sendBtn.addEventListener("click", () => {
    const msg = userInput.value.trim();
    if (msg) {
        sendMessage(msg);
        userInput.value = "";
    }
});

userInput.addEventListener("keyup", (e) => {
    if (e.key === "Enter") sendBtn.click();
});
