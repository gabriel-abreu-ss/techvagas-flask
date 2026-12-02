"""
Painel administrativo do TechVagas (blueprint "admin", prefixo /painel).

Acesso protegido por senha definida no .env (ADMIN_PASSWORD). Permite:
  - ver um resumo (vagas, candidaturas, mensagens, inscrições);
  - cadastrar / editar empresas;
  - publicar / editar / ativar-desativar / excluir vagas;
  - acompanhar candidaturas (alterar status) e mensagens de contato.
"""
import hmac
import re
import unicodedata
from functools import wraps

from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template, request,
    session, url_for,
)

from .extensions import db
from .forms import EmpresaForm, LoginForm, VagaForm
from .models import (
    STATUS_CANDIDATURA, Candidatura, Empresa, InscricaoNewsletter, MensagemContato, Vaga,
)

admin_bp = Blueprint("admin", __name__)


def login_obrigatorio(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            current_app.logger.info("Acesso negado ao painel: %s", request.path)
            flash("Faça login para acessar o painel.", "warning")
            return redirect(url_for("admin.login", proximo=request.path))
        return view(*args, **kwargs)
    return wrapper


def gerar_slug(texto):
    texto = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-") or "empresa"
    base, n = slug, 2
    while Empresa.query.filter_by(slug=slug).first():
        slug, n = f"{base}-{n}", n + 1
    return slug


def _get_or_404(model, id_):
    obj = db.session.get(model, id_)
    if obj is None:
        abort(404)
    return obj


# ---------------------------------------------------------------------------
# Login / logout
# ---------------------------------------------------------------------------
@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if session.get("admin"):
        return redirect(url_for("admin.painel"))

    form = LoginForm()
    if form.validate_on_submit():
        senha_ok = hmac.compare_digest(form.senha.data, current_app.config["ADMIN_PASSWORD"])
        if senha_ok:
            session["admin"] = True
            current_app.logger.info("Login no painel realizado (ip=%s)", request.remote_addr)
            flash("Bem-vindo(a) ao painel!", "success")
            proximo = request.args.get("proximo", "")
            # só redireciona para caminhos internos
            return redirect(proximo if proximo.startswith("/") and not proximo.startswith("//")
                            else url_for("admin.painel"))
        current_app.logger.warning("Tentativa de login com senha incorreta (ip=%s)", request.remote_addr)
        flash("Senha incorreta.", "danger")
    return render_template("admin/login.html", form=form)


@admin_bp.route("/logout")
def logout():
    session.pop("admin", None)
    current_app.logger.info("Logout do painel")
    flash("Você saiu do painel.", "info")
    return redirect(url_for("main.index"))


# ---------------------------------------------------------------------------
# Visão geral
# ---------------------------------------------------------------------------
@admin_bp.route("/")
@login_obrigatorio
def painel():
    resumo = {
        "vagas_ativas": Vaga.query.filter_by(ativa=True).count(),
        "vagas_total": Vaga.query.count(),
        "empresas": Empresa.query.count(),
        "candidaturas": Candidatura.query.count(),
        "mensagens_nao_lidas": MensagemContato.query.filter_by(lida=False).count(),
        "newsletter": InscricaoNewsletter.query.count(),
    }
    vagas = Vaga.query.order_by(Vaga.publicado.desc(), Vaga.id.desc()).all()
    empresas = Empresa.query.order_by(Empresa.nome).all()
    return render_template("admin/painel.html", resumo=resumo, vagas=vagas, empresas=empresas)


# ---------------------------------------------------------------------------
# Empresas
# ---------------------------------------------------------------------------
@admin_bp.route("/empresas/nova", methods=["GET", "POST"])
@login_obrigatorio
def empresa_nova():
    form = EmpresaForm()
    if form.validate_on_submit():
        empresa = Empresa(slug=gerar_slug(form.nome.data))
        form.populate_obj(empresa)
        empresa.nome = empresa.nome.strip()
        empresa.site = empresa.site or None
        db.session.add(empresa)
        db.session.commit()
        current_app.logger.info("Empresa cadastrada: %s (slug=%s)", empresa.nome, empresa.slug)
        flash(f"Empresa {empresa.nome} cadastrada.", "success")
        return redirect(url_for("admin.painel") + "#empresas")
    return render_template("admin/form_empresa.html", form=form, titulo="Cadastrar empresa")


@admin_bp.route("/empresas/<int:id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def empresa_editar(id):
    empresa = _get_or_404(Empresa, id)
    form = EmpresaForm(obj=empresa, empresa_atual=empresa)
    if form.validate_on_submit():
        form.populate_obj(empresa)
        empresa.site = empresa.site or None
        db.session.commit()
        current_app.logger.info("Empresa #%d editada", empresa.id)
        flash("Empresa atualizada.", "success")
        return redirect(url_for("admin.painel") + "#empresas")
    return render_template("admin/form_empresa.html", form=form, titulo=f"Editar {empresa.nome}")


# ---------------------------------------------------------------------------
# Vagas
# ---------------------------------------------------------------------------
def _preencher_vaga(vaga, form):
    vaga.titulo = form.titulo.data.strip()
    vaga.empresa_id = form.empresa_id.data
    vaga.area = form.area.data
    vaga.tipo = form.tipo.data
    vaga.senioridade = form.senioridade.data
    vaga.modalidade = form.modalidade.data
    vaga.local = form.local.data.strip()
    vaga.salario = form.salario.data.strip()
    vaga.tags_texto = ", ".join(t.strip() for t in (form.tags.data or "").split(",") if t.strip())
    vaga.descricao = form.descricao.data.strip()
    vaga.requisitos_texto = form.requisitos.data.strip()
    vaga.ativa = form.ativa.data


@admin_bp.route("/vagas/nova", methods=["GET", "POST"])
@login_obrigatorio
def vaga_nova():
    form = VagaForm()
    if request.method == "GET" and request.args.get("empresa", type=int):
        form.empresa_id.data = request.args.get("empresa", type=int)

    if form.validate_on_submit():
        vaga = Vaga(codigo=Vaga.gerar_codigo(form.area.data))
        _preencher_vaga(vaga, form)
        db.session.add(vaga)
        db.session.commit()
        current_app.logger.info("Vaga publicada: %s — %s", vaga.codigo, vaga.titulo)
        flash(f"Vaga {vaga.codigo} publicada.", "success")
        return redirect(url_for("main.vaga_detalhe", codigo=vaga.codigo))
    if request.method == "POST":
        current_app.logger.debug("Formulário de vaga inválido: %s", form.errors)
    return render_template("admin/form_vaga.html", form=form, titulo="Publicar nova vaga")


@admin_bp.route("/vagas/<int:id>/editar", methods=["GET", "POST"])
@login_obrigatorio
def vaga_editar(id):
    vaga = _get_or_404(Vaga, id)
    form = VagaForm(obj=vaga)
    if request.method == "GET":
        form.tags.data = vaga.tags_texto
        form.requisitos.data = vaga.requisitos_texto

    if form.validate_on_submit():
        _preencher_vaga(vaga, form)
        db.session.commit()
        current_app.logger.info("Vaga %s editada", vaga.codigo)
        flash("Vaga atualizada.", "success")
        return redirect(url_for("main.vaga_detalhe", codigo=vaga.codigo))
    return render_template("admin/form_vaga.html", form=form, titulo=f"Editar vaga {vaga.codigo}", vaga=vaga)


@admin_bp.route("/vagas/<int:id>/alternar", methods=["POST"])
@login_obrigatorio
def vaga_alternar(id):
    vaga = _get_or_404(Vaga, id)
    vaga.ativa = not vaga.ativa
    db.session.commit()
    current_app.logger.info("Vaga %s %s", vaga.codigo, "ativada" if vaga.ativa else "desativada")
    flash(f"Vaga {vaga.codigo} {'ativada' if vaga.ativa else 'desativada'}.", "info")
    return redirect(url_for("admin.painel") + "#vagas")


@admin_bp.route("/vagas/<int:id>/excluir", methods=["POST"])
@login_obrigatorio
def vaga_excluir(id):
    vaga = _get_or_404(Vaga, id)
    codigo = vaga.codigo
    db.session.delete(vaga)
    db.session.commit()
    current_app.logger.warning("Vaga %s excluída (com suas candidaturas)", codigo)
    flash(f"Vaga {codigo} excluída.", "info")
    return redirect(url_for("admin.painel") + "#vagas")


# ---------------------------------------------------------------------------
# Candidaturas, mensagens e newsletter
# ---------------------------------------------------------------------------
@admin_bp.route("/candidaturas")
@login_obrigatorio
def candidaturas():
    vaga_id = request.args.get("vaga", type=int)
    consulta = Candidatura.query.order_by(Candidatura.enviada_em.desc())
    vaga = None
    if vaga_id:
        vaga = _get_or_404(Vaga, vaga_id)
        consulta = consulta.filter_by(vaga_id=vaga_id)
    return render_template("admin/candidaturas.html", candidaturas=consulta.all(),
                           vaga=vaga, status_opcoes=STATUS_CANDIDATURA)


@admin_bp.route("/candidaturas/<int:id>/status", methods=["POST"])
@login_obrigatorio
def candidatura_status(id):
    candidatura = _get_or_404(Candidatura, id)
    novo = request.form.get("status")
    if novo not in STATUS_CANDIDATURA:
        current_app.logger.warning("Status inválido para candidatura #%d: %r", id, novo)
        flash("Status inválido.", "danger")
    else:
        candidatura.status = novo
        db.session.commit()
        current_app.logger.info("Candidatura #%d -> %s", id, novo)
        flash(f"Status da candidatura de {candidatura.nome} alterado para {novo}.", "success")
    return redirect(request.referrer or url_for("admin.candidaturas"))


@admin_bp.route("/mensagens")
@login_obrigatorio
def mensagens():
    lista = MensagemContato.query.order_by(MensagemContato.lida, MensagemContato.enviada_em.desc()).all()
    inscricoes = InscricaoNewsletter.query.order_by(InscricaoNewsletter.inscrito_em.desc()).all()
    return render_template("admin/mensagens.html", mensagens=lista, inscricoes=inscricoes)


@admin_bp.route("/mensagens/<int:id>/lida", methods=["POST"])
@login_obrigatorio
def mensagem_lida(id):
    msg = _get_or_404(MensagemContato, id)
    msg.lida = not msg.lida
    db.session.commit()
    current_app.logger.debug("Mensagem #%d marcada como %s", id, "lida" if msg.lida else "não lida")
    return redirect(url_for("admin.mensagens"))
