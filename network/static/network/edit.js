document.addEventListener('DOMContentLoaded', function () {
  document.querySelectorAll('.edit-btn').forEach(button => {
    button.onclick = () => {
      const postId = button.dataset.postId;
      const contentDiv = document.querySelector(`#post-content-${postId}`);
      const originalContent = contentDiv.innerText;

      // Ако вече сме в режим на редактиране, да не правим нищо (предпазване от натискане няколко пъти)
      if (contentDiv.querySelector('textarea')) return;

      // Replace content with textarea
      const textarea = document.createElement('textarea');
      textarea.className = 'form-control';
      textarea.value = originalContent;
      contentDiv.innerHTML = '';
      contentDiv.append(textarea);

      // Save button
      const saveBtn = document.createElement('button');
      saveBtn.className = 'btn btn-success btn-sm mt-2 me-2';
      saveBtn.innerText = 'Save';

      // Cancel button
      const cancelBtn = document.createElement('button');
      cancelBtn.className = 'btn btn-secondary btn-sm mt-2';
      cancelBtn.innerText = 'Cancel';

      contentDiv.append(saveBtn);
      contentDiv.append(cancelBtn);

      saveBtn.onclick = () => {
        fetch(`/edit_post/${postId}`, {
          method: 'PUT',
          body: JSON.stringify({ content: textarea.value }),
          headers: { 'X-CSRFToken': getCSRFToken() }
        })
          .then(response => response.json())
          .then(result => {
            if (result.content) {
              contentDiv.innerHTML = result.content;
            } else if (result.error) {
              alert(result.error);
              // Връщаме обратно оригиналното съдържание
              contentDiv.innerHTML = originalContent;
            }
          })
          .catch(() => {
            alert('Error saving post.');
            contentDiv.innerHTML = originalContent;
          });
      };

      cancelBtn.onclick = () => {
        contentDiv.innerHTML = originalContent;
      };
    };
  });
});

// CSRF helper
function getCSRFToken() {
  return document.cookie
    .split('; ')
    .find(row => row.startsWith('csrftoken='))
    ?.split('=')[1];
}
