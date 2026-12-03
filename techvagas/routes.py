"""
Rotas públicas do TechVagas (blueprint "main").

    /                         página inicial (destaques, estatísticas, empresas)
    /vagas                    listagem com filtros (FiltroVagasForm, via GET) e paginação
    /vagas/<codigo>           detalhes da vaga + formulário de candidatura
    /vagas/<codigo>/favoritar marca/desmarca favorito (guardado na sessão)
    /favoritos                vagas favoritadas pelo visitante
    /empresas                 empresas parceiras
    /empresas/<slug>          detalhes da empresa e suas vagas
    /contato                  formulário de contato
    /newsletter               inscrição na newsletter (formulário do rodapé)
"""
from flask import (
    Blueprint, abort, current_app, flash, jsonify, redirect, render_template,
    request, session, url_for,
)
from sqlalchemy import func, or_
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .forms import CandidaturaForm, ContatoForm, FiltroVagasForm, NewsletterForm
from .models import (
    Candidatura, Empresa, InscricaoNewsletter, MensagemContato, Vaga,
)

main_bp = Blueprint("main", __name__)


def _favoritos():
    return session.get("favoritos", [])


@main_bp.app_context_processor
def _favoritos_no_template():
    return {"favoritos": _favoritos()}


# ---------------------------------------------------------------------------
# Página inicial
# ---------------------------------------------------------------------------
@main_bp.route("/")
def index():
    destaques = (Vaga.query.filter_by(ativa=True)
                 .order_by(Vaga.publicado.desc()).limit(6).all())
    empresas = Empresa.query.order_by(Empresa.nome).limit(6).all()
    stats = {
        "vagas": Vaga.query.filter_by(ativa=True).count(),
        "empresas": Empresa.query.count(),
        "areas": db.session.query(func.count(func.distinct(Vaga.area)))
                   .filter(Vaga.ativa.is_(True)).scalar() or 0,
    }
    return render_template("index.html", destaques=destaques, empresas=empresas, stats=stats)


# ---------------------------------------------------------------------------
# Vagas
# ---------------------------------------------------------------------------
@main_bp.route("/vagas")
def vagas():
    form = FiltroVagasForm(request.args)
    consulta = Vaga.query.join(Empresa).filter(Vaga.ativa.is_(True))

    if form.validate():
        if form.q.data:
            termo = f"%{form.q.data.strip()}%"
            consulta = consulta.filter(or_(
                Vaga.titulo.ilike(termo), Vaga.tags_texto.ilike(termo),
                Vaga.codigo.ilike(termo), Empresa.nome.ilike(termo),
            ))
        if form.area.data:
            consulta = consulta.filter(Vaga.area == form.area.data)
        if form.senioridade.data:
            consulta = consulta.filter(Vaga.senioridade == form.senioridade.data)
        if form.modalidade.data:
            consulta = consulta.filter(Vaga.modalidade == form.modalidade.data)
    else:
        current_app.logger.debug("Filtros inválidos ignorados: %s", form.errors)

    if form.ordenar.data == "titulo":
        consulta = consulta.order_by(Vaga.titulo.asc())
    else:
        consulta = consulta.order_by(Vaga.publicado.desc(), Vaga.id.desc())

    pagina = request.args.get("pagina", 1, type=int)
    paginacao = consulta.paginate(page=pagina, per_page=current_app.config["VAGAS_POR_PAGINA"],
                                  error_out=False)

    # Parâmetros atuais (sem "pagina") para montar os links da paginação
    filtros = {k: v for k, v in request.args.items() if k != "pagina" and v}
    current_app.logger.debug("Busca de vagas %s -> %d resultado(s)", filtros, paginacao.total)

    return render_template("vagas.html", form=form, paginacao=paginacao, filtros=filtros)


@main_bp.route("/vagas/<codigo>", methods=["GET", "POST"])
def vaga_detalhe(codigo):
    vaga = Vaga.query.filter_by(codigo=codigo.upper()).first_or_404()
    if not vaga.ativa and not session.get("admin"):
        abort(404)

    form = CandidaturaForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        candidatura = Candidatura(
            vaga=vaga, nome=form.nome.data.strip(), email=email,
            telefone=form.telefone.data or None, linkedin=form.linkedin.data or None,
            mensagem=form.mensagem.data or None,
        )
        db.session.add(candidatura)
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            current_app.logger.info("Candidatura duplicada: %s na vaga %s", email, vaga.codigo)
            flash("Você já se candidatou a esta vaga com esse e-mail.", "warning")
            return redirect(url_for("main.vaga_detalhe", codigo=vaga.codigo))

        current_app.logger.info("Nova candidatura #%d: %s -> %s", candidatura.id, email, vaga.codigo)
        flash(f'Candidatura enviada para "{vaga.titulo}"! A empresa entrará em contato pelo e-mail informado.',
              "success")
        return redirect(url_for("main.vaga_detalhe", codigo=vaga.codigo))

    if request.method == "POST":
        current_app.logger.debug("Candidatura inválida na vaga %s: %s", vaga.codigo, form.errors)

    relacionadas = (Vaga.query.filter(Vaga.area == vaga.area, Vaga.id != vaga.id, Vaga.ativa.is_(True))
                    .order_by(Vaga.publicado.desc()).limit(3).all())
    return render_template("vaga_detalhe.html", vaga=vaga, form=form, relacionadas=relacionadas)


@main_bp.route("/vagas/<codigo>/favoritar", methods=["POST"])
def favoritar(codigo):
    vaga = Vaga.query.filter_by(codigo=codigo.upper()).first_or_404()
    favoritos = _favoritos()
    if vaga.codigo in favoritos:
        favoritos.remove(vaga.codigo)
        favorito = False
    else:
        favoritos.append(vaga.codigo)
        favorito = True
    session["favoritos"] = favoritos
    current_app.logger.debug("Favorito %s = %s (total %d)", vaga.codigo, favorito, len(favoritos))

    mensagem = "Vaga salva nos favoritos." if favorito else "Vaga removida dos favoritos."
    # Chamada via fetch() (JavaScript) recebe JSON; envio de formulário comum volta para a página
    if request.accept_mimetypes.best == "application/json" or request.is_json:
        return jsonify(favorito=favorito, total=len(favoritos), mensagem=mensagem)
    flash(mensagem, "info")
    return redirect(request.referrer or url_for("main.favoritos"))


@main_bp.route("/favoritos")
def favoritos():
    codigos = _favoritos()
    vagas_fav = Vaga.query.filter(Vaga.codigo.in_(codigos), Vaga.ativa.is_(True)).all() if codigos else []
    vagas_fav.sort(key=lambda v: codigos.index(v.codigo))
    return render_template("favoritos.html", vagas=vagas_fav)


# ---------------------------------------------------------------------------
# Empresas
# ---------------------------------------------------------------------------
@main_bp.route("/empresas")
def empresas():
    lista = Empresa.query.order_by(Empresa.nome).all()
    return render_template("empresas.html", empresas=lista)


@main_bp.route("/empresas/<slug>")
def empresa_detalhe(slug):
    empresa = Empresa.query.filter_by(slug=slug).first_or_404()
    return render_template("empresa_detalhe.html", empresa=empresa)


# ---------------------------------------------------------------------------
# Contato e newsletter
# ---------------------------------------------------------------------------
@main_bp.route("/contato", methods=["GET", "POST"])
def contato():
    form = ContatoForm()
    # Permite abrir a página com o assunto já escolhido: /contato?assunto=Quero publicar vagas
    if request.method == "GET" and request.args.get("assunto"):
        form.assunto.data = request.args["assunto"]

    if form.validate_on_submit():
        msg = MensagemContato(
            nome=form.nome.data.strip(), email=form.email.data.strip().lower(),
            assunto=form.assunto.data, telefone=form.telefone.data or None,
            mensagem=form.mensagem.data.strip(),
        )
        db.session.add(msg)
        db.session.commit()
        current_app.logger.info("Mensagem de contato #%d recebida de %s (%s)", msg.id, msg.email, msg.assunto)
        flash("Mensagem enviada! Nosso time responde em até 2 dias úteis.", "success")
        return redirect(url_for("main.contato"))

    if request.method == "POST":
        current_app.logger.debug("Formulário de contato inválido: %s", form.errors)
    return render_template("contato.html", form=form)


@main_bp.route("/newsletter", methods=["POST"])
def newsletter():
    form = NewsletterForm(prefix="nl")
    destino = request.referrer or url_for("main.index")

    if not form.validate_on_submit():
        erro = next(iter(form.errors.values()), ["Dados inválidos."])[0]
        current_app.logger.debug("Inscrição na newsletter inválida: %s", form.errors)
        flash(f"Não foi possível inscrever: {erro}", "danger")
        return redirect(destino)

    email = form.email.data.strip().lower()
    if InscricaoNewsletter.query.filter_by(email=email).first():
        flash("Esse e-mail já está inscrito na newsletter.", "info")
    else:
        db.session.add(InscricaoNewsletter(email=email))
        db.session.commit()
        current_app.logger.info("Nova inscrição na newsletter: %s", email)
        flash("Inscrição confirmada! Você vai receber as novidades por e-mail.", "success")
    return redirect(destino)
