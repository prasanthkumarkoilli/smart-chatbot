const sessionId = "support-demo-session";

function appendMessage(role, text) {
    const chatBox = document.getElementById("chat-box");
    const message = document.createElement("div");
    message.className = `message ${role}`;
    message.innerHTML = `<span class="label">${role === "user" ? "You" : "Bot"}</span><p>${text}</p>`;
    chatBox.appendChild(message);
    chatBox.scrollTop = chatBox.scrollHeight;
}

async function sendMessage() {
    const input = document.getElementById("msg");
    const message = input.value.trim();

    if (!message) {
        return;
    }

    appendMessage("user", message);
    input.value = "";

    const res = await fetch("http://127.0.0.1:8000/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, session_id: sessionId })
    });

    const data = await res.json();
    appendMessage("bot", `${data.response}<br><small>Intent: ${data.intent}</small>`);
}

document.getElementById("msg").addEventListener("keydown", (event) => {
    if (event.key === "Enter") {
        sendMessage();
    }
});

window.addEventListener("load", () => {
    appendMessage(
        "bot",
        "Hello! Ask me about tracking an order, cancelling, requesting a refund, updating an address, or speaking to an agent."
    );
});
