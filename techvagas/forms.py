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
