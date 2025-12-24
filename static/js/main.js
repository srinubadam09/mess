// Chatbot popup example
function openChat() {
    document.getElementById("chatbox").style.display = "block";
}
function closeChat() {
    document.getElementById("chatbox").style.display = "none";
}
async function sendMessage() {
    let msg = document.getElementById("chat-input").value;
    let res = await fetch('/chat', {
        method:'POST',
        headers:{'Content-Type':'application/json'},
        body:JSON.stringify({message: msg})
    });
    let data = await res.json();
    document.getElementById("chat-messages").innerHTML += `<div><b>You:</b> ${msg}</div><div><b>Bot:</b> ${data.answer}</div>`;
    document.getElementById("chat-input").value = '';
}
