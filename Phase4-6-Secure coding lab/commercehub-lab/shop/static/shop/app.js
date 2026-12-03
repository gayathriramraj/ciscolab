const csrf = document.querySelector('[name=csrfmiddlewaretoken]').value;
const result = document.querySelector('#result');
document.querySelectorAll('.buy').forEach(button => {
  button.addEventListener('click', async () => {
    const card = button.closest('article');
    const response = await fetch('/api/orders/', {
      method: 'POST', headers: {'Content-Type':'application/json','X-CSRFToken':csrf},
      body: JSON.stringify({product_id:Number(button.dataset.id), quantity:Number(card.querySelector('.qty').value),price:card.querySelector('.price').value})
    });
    result.textContent = response.status + ' ' + await response.text();
  });
});
document.querySelector('#preview').addEventListener('click', () => {
  const text = document.querySelector('#review').value;
  const output = document.querySelector('#output');
  if (document.body.dataset.safe === 'yes') output.textContent = text;
  else output.innerHTML = text;
});
