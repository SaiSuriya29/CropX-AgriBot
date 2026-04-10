// chat_animation.js

function animateChatMessage(element, text) {
  const words = text.split(" ");
  element.innerHTML = "";
  let index = 0;

  const interval = setInterval(() => {
    if (index < words.length) {
      element.innerHTML += (index > 0 ? " " : "") + words[index];
      index++;
    } else {
      clearInterval(interval);
    }
  }, 150); // Adjust speed (lower = faster)
}
