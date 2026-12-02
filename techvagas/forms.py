"""
Formulários do TechVagas (Flask-WTF / WTForms).

Todos os forms enviados por POST têm proteção CSRF automática.
O FiltroVagasForm é enviado por GET (filtros na URL) e por isso desliga o CSRF.
"""
from flask_wtf import FlaskForm
from wtforms import (
    BooleanField, PasswordField, SelectField, StringField, SubmitField, TextAreaField,
)
from wtforms.validators import (
    URL, DataRequired, Email, Length, Optional, Regexp, ValidationError,
)

from .extensions import db
from .models import (
    AREAS, ASSUNTOS_CONTATO, MODALIDADES, SENIORIDADES, TIPOS_CONTRATO, Empresa,
)

TELEFONE_REGEX = r"^[\d\s()+-]{8,20}$"
MSG_TELEFONE = "Use apenas números, espaços, parênteses e hífen. Ex.: (11) 98765-4321"


def _opcoes(lista, vazio=None):
    opcoes = [(item, item) for item in lista]
    return ([("", vazio)] + opcoes) if vazio else opcoes


# ---------------------------------------------------------------------------
# Formulários públicos
# ---------------------------------------------------------------------------
class FiltroVagasForm(FlaskForm):
    """Filtros da página /vagas (método GET)."""

    class Meta:
        csrf = False

    q = StringField("Buscar", validators=[Optional(), Length(max=80)])
    area = SelectField("Área", choices=[("", "Todas")] + list(AREAS.items()), default="")
    senioridade = SelectField("Senioridade", choices=_opcoes(SENIORIDADES, "Todas"), default="")
    modalidade = SelectField("Modalidade", choices=_opcoes(MODALIDADES, "Todas"), default="")
    ordenar = SelectField(
        "Ordenar por",
        choices=[("recentes", "Mais recentes"), ("titulo", "Título (A-Z)")],
        default="recentes",
    )


class CandidaturaForm(FlaskForm):
    nome = StringField("Nome completo", validators=[
        DataRequired("Informe seu nome completo."), Length(min=3, max=120)])
    email = StringField("E-mail", validators=[
        DataRequired("Informe seu e-mail."), Email("Informe um e-mail válido."), Length(max=120)])
    telefone = StringField("Telefone (opcional)", validators=[
        Optional(), Regexp(TELEFONE_REGEX, message=MSG_TELEFONE)])
    linkedin = StringField("LinkedIn ou portfólio (opcional)", validators=[
        Optional(), URL(message="Informe uma URL válida, começando com http:// ou https://"),
        Length(max=200)])
    mensagem = TextAreaField("Por que você quer essa vaga? (opcional)", validators=[
        Optional(), Length(max=1500)])
    aceite = BooleanField(
        "Autorizo o envio dos meus dados para a empresa responsável pela vaga.",
        validators=[DataRequired("É necessário autorizar o envio dos dados.")])
    enviar = SubmitField("Enviar candidatura")


class ContatoForm(FlaskForm):
    nome = StringField("Nome completo", validators=[
        DataRequired("Informe seu nome completo."), Length(min=3, max=120)])
    email = StringField("E-mail", validators=[
        DataRequired("Informe seu e-mail."), Email("Informe um e-mail válido."), Length(max=120)])
    assunto = SelectField("Assunto", choices=_opcoes(ASSUNTOS_CONTATO, "Selecione..."),
                          validators=[DataRequired("Selecione um assunto.")])
    telefone = StringField("Telefone (opcional)", validators=[
        Optional(), Regexp(TELEFONE_REGEX, message=MSG_TELEFONE)])
    mensagem = TextAreaField("Mensagem", validators=[
        DataRequired("Escreva sua mensagem."),
        Length(min=10, max=2000, message="A mensagem deve ter entre 10 e 2000 caracteres.")])
    privacidade = BooleanField(
        "Concordo em ser contatado(a) pela equipe do TechVagas sobre esta mensagem.",
        validators=[DataRequired("É necessário concordar para enviar a mensagem.")])
    enviar = SubmitField("Enviar mensagem")


class NewsletterForm(FlaskForm):
    email = StringField("E-mail", validators=[
        DataRequired("Informe seu e-mail."), Email("Informe um e-mail válido."), Length(max=120)])
    inscrever = SubmitField("Inscrever")


# ---------------------------------------------------------------------------
# Formulários do painel administrativo
# ---------------------------------------------------------------------------
class LoginForm(FlaskForm):
    senha = PasswordField("Senha do painel", validators=[DataRequired("Informe a senha.")])
    entrar = SubmitField("Entrar")


class EmpresaForm(FlaskForm):
    nome = StringField("Nome da empresa", validators=[DataRequired(), Length(min=2, max=120)])
    segmento = StringField("Segmento", validators=[DataRequired(), Length(max=80)],
                           render_kw={"placeholder": "Ex.: Fintech, Dados e BI"})
    cidade = StringField("Cidade", validators=[DataRequired(), Length(max=80)],
                         render_kw={"placeholder": "Ex.: São Paulo, SP"})
    site = StringField("Site (opcional)", validators=[
        Optional(), URL(message="Informe uma URL válida."), Length(max=200)])
    descricao = TextAreaField("Descrição", validators=[
        DataRequired(), Length(min=20, max=1000,
                               message="A descrição deve ter entre 20 e 1000 caracteres.")])
    salvar = SubmitField("Salvar empresa")

    def __init__(self, *args, empresa_atual=None, **kwargs):
        super().__init__(*args, **kwargs)
        self._empresa_atual = empresa_atual

    def validate_nome(self, field):
        existente = Empresa.query.filter(Empresa.nome.ilike(field.data.strip())).first()
        if existente and existente is not self._empresa_atual:
            raise ValidationError("Já existe uma empresa com esse nome.")


class VagaForm(FlaskForm):
    titulo = StringField("Título da vaga", validators=[DataRequired(), Length(min=5, max=150)])
    empresa_id = SelectField("Empresa", coerce=int, validators=[DataRequired("Escolha a empresa.")])
    area = SelectField("Área", choices=list(AREAS.items()), validators=[DataRequired()])
    tipo = SelectField("Tipo de contrato", choices=_opcoes(TIPOS_CONTRATO), validators=[DataRequired()])
    senioridade = SelectField("Senioridade", choices=_opcoes(SENIORIDADES), validators=[DataRequired()])
    modalidade = SelectField("Modalidade", choices=_opcoes(MODALIDADES), validators=[DataRequired()])
    local = StringField("Local", validators=[DataRequired(), Length(max=80)],
                        render_kw={"placeholder": "Ex.: Remoto (Brasil) ou Curitiba, PR"})
    salario = StringField("Faixa salarial", validators=[DataRequired(), Length(max=80)],
                          render_kw={"placeholder": "Ex.: R$ 4.000 a R$ 5.000"})
    tags = StringField("Tecnologias (separadas por vírgula)", validators=[Optional(), Length(max=200)],
                       render_kw={"placeholder": "Ex.: Python, Flask, SQL"})
    descricao = TextAreaField("Descrição", validators=[DataRequired(), Length(min=20, max=2000)])
    requisitos = TextAreaField("Requisitos (um por linha)", validators=[DataRequired(), Length(max=2000)])
    ativa = BooleanField("Vaga ativa (visível no site)", default=True)
    salvar = SubmitField("Salvar vaga")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.empresa_id.choices = [(0, "Selecione...")] + [
            (e.id, e.nome) for e in Empresa.query.order_by(Empresa.nome).all()
        ]

    def validate_empresa_id(self, field):
        if not field.data or db.session.get(Empresa, field.data) is None:
            raise ValidationError("Escolha uma empresa válida.")
