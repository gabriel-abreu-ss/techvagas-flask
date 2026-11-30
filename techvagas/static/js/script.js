/* =========================================================
   TechVagas — script.js (versão Flask)
   Os dados agora vêm do banco via Flask/Jinja2. Este arquivo cuida
   apenas do comportamento no navegador:
     - toasts das mensagens flash
     - favoritar vagas sem recarregar a página (fetch + CSRF)
     - botão "voltar ao topo"
     - envio automático de selects (filtros e status) e confirmação de exclusão
   ========================================================= */

const CSRF_TOKEN = document.querySelector('meta[name="csrf-token"]')?.content || "";

// ---------- Toasts ----------
function mostrarToast(mensagem, estilo = "dark") {
  let area = document.querySelector(".tv-toast-area");
  if (!area) {
    area = document.createElement("div");
    area.className = "tv-toast-area position-fixed bottom-0 end-0 p-3";
    document.body.appendChild(area);
  }
  const el = document.createElement("div");
  el.className = `toast align-items-center text-bg-${estilo} border-0`;
  el.setAttribute("role", "alert");
  el.innerHTML = `<div class="d-flex">
      <div class="toast-body"></div>
      <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Fechar"></button>
    </div>`;
  el.querySelector(".toast-body").textContent = mensagem;
  area.appendChild(el);
  const toast = new bootstrap.Toast(el, { delay: 3000 });
  toast.show();
  el.addEventListener("hidden.bs.toast", () => el.remove());
}

function initFlashToasts() {
  document.querySelectorAll(".tv-flash").forEach(el => {
    new bootstrap.Toast(el, { delay: 5000 }).show();
    el.addEventListener("hidden.bs.toast", () => el.remove());
  });
}

// ---------- Favoritos (persistidos na sessão do Flask) ----------
function initFavoritos() {
  document.addEventListener("submit", async (e) => {
    const form = e.target.closest(".fav-form");
    if (!form) return;
    e.preventDefault();

    try {
      const resp = await fetch(form.action, {
        method: "POST",
        headers: { "Accept": "application/json", "X-CSRFToken": CSRF_TOKEN },
      });
      if (!resp.ok) throw new Error(resp.status);
      const dados = await resp.json();

      // Atualiza todos os botões da mesma vaga que estejam na página
      const codigo = form.querySelector("[data-fav]").dataset.fav;
      document.querySelectorAll(`[data-fav="${codigo}"]`).forEach(btn => {
        btn.classList.toggle("is-fav", dados.favorito);
        btn.title = dados.favorito ? "Remover dos favoritos" : "Favoritar vaga";
        btn.querySelector("i").className = `bi ${dados.favorito ? "bi-star-fill" : "bi-star"}`;
      });
      const contador = document.getElementById("contadorFavoritos");
      if (contador) contador.textContent = dados.total;
      mostrarToast(dados.mensagem);
    } catch (err) {
      // Se algo falhar, envia o formulário do jeito tradicional
      form.submit();
    }
  });
}

// ---------- Botão voltar ao topo ----------
function initBackToTop() {
  const btn = document.getElementById("backToTop");
  if (!btn) return;
  window.addEventListener("scroll", () => {
    btn.classList.toggle("show", window.scrollY > 480);
  });
  btn.addEventListener("click", () => window.scrollTo({ top: 0, behavior: "smooth" }));
}

// ---------- Filtros da página de vagas: aplica ao trocar um select ----------
function initFiltros() {
  const form = document.getElementById("formFiltros");
  if (!form) return;
  form.querySelectorAll("select").forEach(sel => sel.addEventListener("change", () => form.submit()));
}

// ---------- Painel: selects que se enviam sozinhos e confirmação de exclusão ----------
function initPainel() {
  document.querySelectorAll("select[data-autosubmit]").forEach(sel => {
    sel.addEventListener("change", () => sel.form.submit());
  });
  document.querySelectorAll("form[data-confirmar]").forEach(form => {
    form.addEventListener("submit", (e) => {
      if (!confirm(form.dataset.confirmar)) e.preventDefault();
    });
  });
}

// ---------- Boot ----------
document.addEventListener("DOMContentLoaded", () => {
  initFlashToasts();
  initFavoritos();
  initBackToTop();
  initFiltros();
  initPainel();
});
