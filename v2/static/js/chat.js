const socket = io();
const messages = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");

messages.scrollTop = messages.scrollHeight;

socket.on("message", (message) => {
  const item = document.createElement("li");

  const author = document.createElement("strong");
  author.textContent = message.username;

  const time = document.createElement("small");
  time.textContent = message.timestamp;

  const content = document.createElement("p");
  content.textContent = message.content;

  item.append(author, time, content);
  messages.append(item);
  messages.scrollTop = messages.scrollHeight;
});

form.addEventListener("submit", (event) => {
  event.preventDefault();

  const content = input.value.trim();
  if (!content) {
    return;
  }

  socket.emit("send_message", { content });
  input.value = "";
  input.focus();
});