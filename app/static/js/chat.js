document.addEventListener("DOMContentLoaded", () => {
    const messagesDiv = document.getElementById("messages");
    const input = document.getElementById("message-input");
    const sendButton = document.getElementById("send-button");

    function addMessage(sender, text) {
        const message = document.createElement("div");
        message.classList.add("message", sender);
        message.textContent = text;
        messagesDiv.appendChild(message);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
        return message;
    }

    async function sendMessage() {
        const text = input.value.trim();
        if (!text) return;

        // Show user message
        addMessage("user", text);
        input.value = "";

        // Placeholder AI message
        const aiMessage = addMessage("ai", "🤖");

        try {
            const response = await fetch("/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ message: text })
            });

            if (!response.ok) {
                aiMessage.textContent = "⚠️ Error: " + response.statusText;
                return;
            }

            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            aiMessage.textContent = "";

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                aiMessage.textContent += decoder.decode(value, { stream: true });
                messagesDiv.scrollTop = messagesDiv.scrollHeight;
            }
        } catch (err) {
            aiMessage.textContent = "⚠️ Error: " + err.message;
        }
    }

    sendButton.addEventListener("click", sendMessage);
    input.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendMessage();
    });
});
