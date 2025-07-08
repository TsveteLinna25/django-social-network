document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".like-button").forEach(button => {
    button.onclick = () => {
      const postId = button.dataset.postId;

      fetch(`/like/${postId}`, {
        method: "PUT",
        headers: {
          "X-CSRFToken": getCookie("csrftoken"),
        },
      })
      .then(response => response.json())
      .then(data => {
        button.innerText = data.liked ? "❤️ Unlike" : "🤍 Like";
        document.querySelector(`#like-count-${postId}`).innerText = data.likes;
      });
    };
  });
});

// Вземи CSRF токен от cookie
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";");
    for (let cookie of cookies) {
      cookie = cookie.trim();
      if (cookie.startsWith(name + "=")) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}
