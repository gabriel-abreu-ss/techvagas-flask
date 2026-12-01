"""
Models (tabelas) do TechVagas, mapeados com SQLAlchemy.

Relacionamentos:
    Empresa 1 ── N Vaga 1 ── N Candidatura
    MensagemContato e InscricaoNewsletter são independentes.
"""
from datetime import date, datetime

from .extensions import db

# Opções usadas nos models, nos forms e nos templates
AREAS = {
    "frontend": "Frontend",
    "backend": "Backend",
    "mobile": "Mobile",
    "dados": "Dados & IA",
    "devops": "DevOps & Infra",
    "uxui": "UX/UI Design",
}
PREFIXO_AREA = {
    "frontend": "FRT", "backend": "BKD", "mobile": "MOB",
    "dados": "DAT", "devops": "DEV", "uxui": "UXI",
}
SENIORIDADES = ["Estágio", "Júnior", "Pleno", "Sênior"]
MODALIDADES = ["Remoto", "Híbrido", "Presencial"]
TIPOS_CONTRATO = ["Estágio", "Efetivo (CLT)", "PJ", "Temporário"]
ASSUNTOS_CONTATO = [
    "Dúvida sobre uma vaga",
    "Quero publicar vagas",
    "Sugestão para o site",
    "Outro assunto",
]
STATUS_CANDIDATURA = ["Recebida", "Em análise", "Aprovada", "Recusada"]


class Empresa(db.Model):
    __tablename__ = "empresas"

    id = db.Column(db.Integer, primary_key=True)
    slug = db.Column(db.String(60), unique=True, nullable=False, index=True)
    nome = db.Column(db.String(120), unique=True, nullable=False)
    segmento = db.Column(db.String(80), nullable=False)
    cidade = db.Column(db.String(80), nullable=False)
    site = db.Column(db.String(200))
    descricao = db.Column(db.Text, nullable=False)
    criada_em = db.Column(db.DateTime, default=datetime.now)

    vagas = db.relationship(
        "Vaga", back_populates="empresa", cascade="all, delete-orphan",
        order_by="Vaga.publicado.desc()",
    )

    @property
    def sigla(self):
        return "".join(p[0] for p in self.nome.split()[:2]).upper()

    @property
    def vagas_ativas(self):
        return [v for v in self.vagas if v.ativa]

    def __repr__(self):
        return f"<Empresa {self.nome}>"


class Vaga(db.Model):
    __tablename__ = "vagas"

    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(12), unique=True, nullable=False, index=True)
    titulo = db.Column(db.String(150), nullable=False)
    area = db.Column(db.String(20), nullable=False, index=True)
    tipo = db.Column(db.String(30), nullable=False)
    senioridade = db.Column(db.String(20), nullable=False, index=True)
    modalidade = db.Column(db.String(20), nullable=False, index=True)
    local = db.Column(db.String(80), nullable=False)
    salario = db.Column(db.String(80), nullable=False)
    tags_texto = db.Column(db.String(200), default="")          # separadas por vírgula
    descricao = db.Column(db.Text, nullable=False)
    requisitos_texto = db.Column(db.Text, default="")           # um por linha
    publicado = db.Column(db.Date, default=date.today, nullable=False)
    ativa = db.Column(db.Boolean, default=True, nullable=False)

    empresa_id = db.Column(db.Integer, db.ForeignKey("empresas.id"), nullable=False)
    empresa = db.relationship("Empresa", back_populates="vagas")

    candidaturas = db.relationship(
        "Candidatura", back_populates="vaga", cascade="all, delete-orphan",
        order_by="Candidatura.enviada_em.desc()",
    )

    @property
    def tags(self):
        return [t.strip() for t in (self.tags_texto or "").split(",") if t.strip()]

    @property
    def requisitos(self):
        return [r.strip() for r in (self.requisitos_texto or "").splitlines() if r.strip()]

    @property
    def area_nome(self):
        return AREAS.get(self.area, self.area)

    @staticmethod
    def gerar_codigo(area):
        """Gera um código único no formato PREFIXO-NNN (ex.: BKD-062)."""
        prefixo = PREFIXO_AREA.get(area, "VAG")
        maior = 0
        for (codigo,) in db.session.query(Vaga.codigo).all():
            try:
                maior = max(maior, int(codigo.split("-")[1]))
            except (IndexError, ValueError):
                continue
        return f"{prefixo}-{maior + 1:03d}"

    def __repr__(self):
        return f"<Vaga {self.codigo} {self.titulo}>"


class Candidatura(db.Model):
    __tablename__ = "candidaturas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(30))
    linkedin = db.Column(db.String(200))
    mensagem = db.Column(db.Text)
    status = db.Column(db.String(20), default="Recebida", nullable=False)
    enviada_em = db.Column(db.DateTime, default=datetime.now)

    vaga_id = db.Column(db.Integer, db.ForeignKey("vagas.id"), nullable=False)
    vaga = db.relationship("Vaga", back_populates="candidaturas")

    __table_args__ = (
        db.UniqueConstraint("vaga_id", "email", name="uq_candidatura_vaga_email"),
    )

    def __repr__(self):
        return f"<Candidatura {self.email} -> {self.vaga_id}>"


class MensagemContato(db.Model):
    __tablename__ = "mensagens_contato"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    assunto = db.Column(db.String(60), nullable=False)
    telefone = db.Column(db.String(30))
    mensagem = db.Column(db.Text, nullable=False)
    lida = db.Column(db.Boolean, default=False, nullable=False)
    enviada_em = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<MensagemContato {self.email} - {self.assunto}>"


class InscricaoNewsletter(db.Model):
    __tablename__ = "inscricoes_newsletter"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    inscrito_em = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<InscricaoNewsletter {self.email}>"
