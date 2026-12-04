"""
Pacote principal do TechVagas.

Usa o padrão "application factory": a função create_app() monta a aplicação,
configura o log, as extensões, os blueprints, os filtros do Jinja2 e os
comandos de linha de comando (flask init-db, flask seed-db, flask reset-db).
"""
import logging
import os
import time
from datetime import datetime
from logging.handlers import RotatingFileHandler

import click
from flask import Flask, g, render_template, request

from config import Config

from .extensions import csrf, db

MESES = ["jan.", "fev.", "mar.", "abr.", "mai.", "jun.",
         "jul.", "ago.", "set.", "out.", "nov.", "dez."]


def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_class)

    configurar_log(app)

    db.init_app(app)
    csrf.init_app(app)

    from .routes import main_bp
    from .admin import admin_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp, url_prefix="/painel")

    registrar_filtros(app)
    registrar_contexto(app)
    registrar_log_requisicoes(app)
    registrar_erros(app)
    registrar_comandos(app)

    with app.app_context():
        # Garante que a pasta do SQLite exista antes de criar as tabelas
        uri = app.config["SQLALCHEMY_DATABASE_URI"]
        if uri.startswith("sqlite:///") and ":memory:" not in uri:
            os.makedirs(os.path.dirname(uri.replace("sqlite:///", "", 1)), exist_ok=True)
        db.create_all()
        if app.config.get("AUTO_SEED"):
            from .seed import popular_banco
            popular_banco()

    app.logger.info("Aplicação TechVagas iniciada (banco: %s)", app.config["SQLALCHEMY_DATABASE_URI"])
    return app


# ---------------------------------------------------------------------------
# Log
# ---------------------------------------------------------------------------
def configurar_log(app):
    """Envia o log para o console e para logs/techvagas.log (com rotação)."""
    nivel = getattr(logging, app.config.get("LOG_LEVEL", "DEBUG"), logging.DEBUG)
    formato = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(module)s.%(funcName)s:%(lineno)d — %(message)s"
    )

    app.logger.handlers.clear()
    app.logger.setLevel(nivel)
    app.logger.propagate = False

    console = logging.StreamHandler()
    console.setFormatter(formato)
    console.setLevel(nivel)
    app.logger.addHandler(console)

    if not app.config.get("TESTING"):
        log_dir = app.config["LOG_DIR"]
        os.makedirs(log_dir, exist_ok=True)
        arquivo = RotatingFileHandler(
            os.path.join(log_dir, "techvagas.log"),
            maxBytes=1_000_000, backupCount=5, encoding="utf-8",
        )
        arquivo.setFormatter(formato)
        arquivo.setLevel(nivel)
        app.logger.addHandler(arquivo)


def registrar_log_requisicoes(app):
    """Registra cada requisição (método, rota, status e tempo) no nível DEBUG."""

    @app.before_request
    def _inicio():
        g._inicio = time.perf_counter()

    @app.after_request
    def _fim(response):
        if request.endpoint != "static":
            ms = (time.perf_counter() - g.get("_inicio", time.perf_counter())) * 1000
            app.logger.debug("%s %s -> %s (%.1f ms) ip=%s", request.method, request.full_path.rstrip("?"),
                             response.status_code, ms, request.remote_addr)
        return response


# ---------------------------------------------------------------------------
# Jinja2: filtros e variáveis globais
# ---------------------------------------------------------------------------
def registrar_filtros(app):
    @app.template_filter("data_br")
    def data_br(valor):
        """2026-09-18 -> 18 set. 2026"""
        if not valor:
            return ""
        return f"{valor.day:02d} {MESES[valor.month - 1]} {valor.year}"

    @app.template_filter("data_hora_br")
    def data_hora_br(valor):
        """datetime -> 18/09/2026 14:32"""
        return valor.strftime("%d/%m/%Y %H:%M") if valor else ""

    @app.template_filter("plural")
    def plural(qtd, singular, plural_):
        return f"{qtd} {singular if qtd == 1 else plural_}"


def registrar_contexto(app):
    from flask import session

    from .forms import NewsletterForm
    from .models import AREAS

    @app.context_processor
    def _contexto_global():
        return {
            "AREAS": AREAS,
            "ano_atual": datetime.now().year,
            "form_newsletter": NewsletterForm(prefix="nl"),
            "admin_logado": session.get("admin", False),
        }


# ---------------------------------------------------------------------------
# Páginas de erro
# ---------------------------------------------------------------------------
def registrar_erros(app):
    @app.errorhandler(404)
    def nao_encontrado(e):
        app.logger.warning("404 em %s", request.path)
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def erro_interno(e):
        db.session.rollback()
        app.logger.exception("Erro 500 em %s", request.path)
        return render_template("errors/500.html"), 500


# ---------------------------------------------------------------------------
# Comandos: flask --app app init-db | seed-db | reset-db
# ---------------------------------------------------------------------------
def registrar_comandos(app):
    from .seed import popular_banco

    @app.cli.command("init-db")
    def init_db():
        """Cria as tabelas que ainda não existem."""
        db.create_all()
        click.echo("Tabelas criadas.")

    @app.cli.command("seed-db")
    def seed_db():
        """Insere empresas e vagas de exemplo (se o banco estiver vazio)."""
        click.echo("Dados inseridos." if popular_banco() else "O banco já tinha dados; nada foi feito.")

    @app.cli.command("reset-db")
    @click.confirmation_option(prompt="Isso APAGA todos os dados. Continuar?")
    def reset_db():
        """Apaga e recria todas as tabelas, com os dados de exemplo."""
        db.drop_all()
        db.create_all()
        popular_banco()
        app.logger.warning("Banco de dados recriado via flask reset-db")
        click.echo("Banco recriado com os dados de exemplo.")
