// Atualiza trechos da página a cada 15 segundos usando AJAX.
// O elemento precisa ter o atributo data-atualizar e, em data-url,
// o endereço da view que devolve o HTML (partial) atualizado.
// Ex.: <div data-atualizar data-url="/pedidos/1/andamento/">...</div>

const QUINZE_SEGUNDOS = 15000;

function atualizarElemento(elemento) {
  fetch(elemento.dataset.url)
    .then(response => response.text())
    .then(html => {
      elemento.innerHTML = html;
    })
    .catch(error => console.log("Falha ao atualizar:", error));
}

document.querySelectorAll("[data-atualizar]").forEach(elemento => {
  setInterval(() => atualizarElemento(elemento), QUINZE_SEGUNDOS);
});
