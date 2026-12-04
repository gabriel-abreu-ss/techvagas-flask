# TechVagas — Portal de Vagas e Estágios de TI (versão Flask)

> **Trabalho 2 — Introdução ao Desenvolvimento Web**
> Aplicação Web dinâmica, com persistência de dados, construída a partir do site estático do Trabalho 1.

- **Aplicação em execução:** https://SEUUSUARIO.pythonanywhere.com
- **Código-fonte:** https://github.com/gabriel-abreu-ss/techvagas-flask

---

## 1. Preâmbulo

**Nome do grupo:** _[NOME DO GRUPO]_

| Integrante | RA | Responsabilidades na implementação |
|---|---|---|
| Gabriel Abreu | _[RA]_ | Banco de dados e infraestrutura: configuração e `.env` (`config.py`), extensões, models (SQLAlchemy), dados iniciais (`seed.py`), application factory com log e comandos CLI, testes automatizados e deploy no PythonAnywhere |
| João _[sobrenome]_ Azevedo | _[RA]_ | Área pública: forms públicos (Flask-WTF), rotas públicas (`routes.py`), páginas do visitante (início, vagas, detalhe, favoritos, empresas, contato), macros/partials e JavaScript |
| Davi França Emmerick de Souza | _[RA]_ | Layout e painel administrativo: template base, CSS, páginas de erro 404/500, forms do painel, login e CRUD de vagas/empresas (`admin.py` e `templates/admin/`) e README |

---

## 2. Visão geral

O TechVagas reúne vagas e estágios de TI de empresas parceiras (fictícias). No Trabalho 1, os dados ficavam
fixos em um array JavaScript; agora eles são armazenados em um banco de dados SQLite e manipulados pelo Flask.

**Tecnologias:** Python 3.10+, Flask 3, Jinja2, Flask-SQLAlchemy, Flask-WTF/WTForms, python-dotenv,
logging (biblioteca padrão), Bootstrap 5 e Bootstrap Icons (via CDN).

### Requisitos do trabalho × implementação

| Requisito | Mínimo | Implementado |
|---|---|---|
| Rotas | 5 | **22 rotas** (9 públicas + 13 do painel); ver seção 3.3 |
| Models | 3 | **5 models**: `Empresa`, `Vaga`, `Candidatura`, `MensagemContato`, `InscricaoNewsletter` |
| Forms | 2 | **7 forms**: `FiltroVagasForm`, `CandidaturaForm`, `ContatoForm`, `NewsletterForm`, `LoginForm`, `EmpresaForm`, `VagaForm` |
| Log para debug | sim | Log em console e em `logs/techvagas.log` (com rotação): requisições, envios de formulário, erros de validação, logins, alterações no banco e erros 404/500 |
| Dotenv | — | Configurações sensíveis lidas do arquivo `.env` (`config.py`) |

---

## 3. Organização da aplicação

```
techvagas-flask/
├── app.py                    # Ponto de entrada: cria a aplicação (create_app) e roda o servidor local
├── config.py                 # Classes de configuração; lê o .env com python-dotenv
├── requirements.txt          # Dependências Python
├── .env.example              # Modelo do arquivo .env (copiar para .env)
├── .gitignore                # Ignora .env, banco, logs, venv e __pycache__
├── pythonanywhere_wsgi.py    # Modelo do arquivo WSGI para o deploy no PythonAnywhere
├── README.md
│
├── techvagas/                # Pacote da aplicação
│   ├── __init__.py           # Application factory: log, extensões, blueprints, filtros Jinja2,
│   │                         #   páginas de erro e comandos CLI (init-db, seed-db, reset-db)
│   ├── extensions.py         # Instâncias de SQLAlchemy (db) e CSRFProtect (csrf)
│   ├── models.py             # Models do banco + listas de opções (áreas, senioridades, etc.)
│   ├── forms.py              # Formulários Flask-WTF com validações
│   ├── routes.py             # Blueprint "main": páginas públicas
│   ├── admin.py              # Blueprint "admin": painel administrativo (/painel)
│   ├── seed.py               # Dados iniciais (as 5 empresas e 12 vagas do Trabalho 1)
│   │
│   ├── templates/            # Templates Jinja2
│   │   ├── base.html               # Layout comum: navbar, rodapé (newsletter), toasts de mensagens
│   │   ├── index.html              # Página inicial
│   │   ├── vagas.html              # Listagem com filtros e paginação
│   │   ├── vaga_detalhe.html       # Detalhes da vaga + formulário de candidatura
│   │   ├── favoritos.html          # Vagas favoritadas
│   │   ├── empresas.html           # Lista de empresas
│   │   ├── empresa_detalhe.html    # Empresa e suas vagas abertas
│   │   ├── contato.html            # Formulário de contato + FAQ
│   │   ├── partials/
│   │   │   ├── _macros.html        # Macros: cartão de vaga, botão de favorito, campo de form, CTA
│   │   │   └── _cartao_empresa.html
│   │   ├── admin/
│   │   │   ├── _nav.html           # Abas do painel
│   │   │   ├── login.html
│   │   │   ├── painel.html         # Resumo + tabelas de vagas e empresas
│   │   │   ├── form_vaga.html      # Publicar / editar vaga
│   │   │   ├── form_empresa.html   # Cadastrar / editar empresa
│   │   │   ├── candidaturas.html   # Candidaturas recebidas (com troca de status)
│   │   │   └── mensagens.html      # Mensagens de contato e inscritos na newsletter
│   │   └── errors/
│   │       ├── 404.html
│   │       └── 500.html
│   │
│   └── static/
│       ├── css/style.css     # Estilos do Trabalho 1 + estilos do painel, paginação e tabelas
│       └── js/script.js      # Toasts, favoritar via fetch (com CSRF), voltar ao topo, filtros automáticos
│
├── tests/
│   └── test_app.py           # Testes automatizados (pytest)
│
├── instance/                 # (gerado) banco SQLite techvagas.db
└── logs/                     # (gerado) techvagas.log
```

### 3.1 Models (`techvagas/models.py`)

```
Empresa 1 ──── N Vaga 1 ──── N Candidatura
MensagemContato          (independente)
InscricaoNewsletter      (independente)
```

| Model | Tabela | Principais campos |
|---|---|---|
| `Empresa` | `empresas` | `slug` (URL), `nome` (único), `segmento`, `cidade`, `site`, `descricao` |
| `Vaga` | `vagas` | `codigo` (ex.: `BKD-027`, único), `titulo`, `area`, `tipo`, `senioridade`, `modalidade`, `local`, `salario`, `tags_texto`, `descricao`, `requisitos_texto`, `publicado`, `ativa`, `empresa_id` |
| `Candidatura` | `candidaturas` | `nome`, `email`, `telefone`, `linkedin`, `mensagem`, `status`, `enviada_em`, `vaga_id` — um mesmo e-mail só pode se candidatar uma vez por vaga (restrição única) |
| `MensagemContato` | `mensagens_contato` | `nome`, `email`, `assunto`, `telefone`, `mensagem`, `lida`, `enviada_em` |
| `InscricaoNewsletter` | `inscricoes_newsletter` | `email` (único), `inscrito_em` |

Excluir uma empresa ou vaga remove também os registros dependentes (`cascade="all, delete-orphan"`).
O código da vaga é gerado automaticamente a partir da área (`FRT`, `BKD`, `MOB`, `DAT`, `DEV`, `UXI`).

### 3.2 Forms (`techvagas/forms.py`)

| Form | Onde é usado | Validações principais |
|---|---|---|
| `FiltroVagasForm` | `/vagas` (GET, sem CSRF) | busca até 80 caracteres; opções fixas de área, senioridade, modalidade e ordenação |
| `CandidaturaForm` | `/vagas/<codigo>` | nome (3–120), e-mail válido, telefone (regex), URL do LinkedIn/portfólio, autorização obrigatória |
| `ContatoForm` | `/contato` | nome, e-mail, assunto obrigatório, telefone (regex), mensagem (10–2000), concordância obrigatória |
| `NewsletterForm` | rodapé de todas as páginas → `/newsletter` | e-mail válido |
| `LoginForm` | `/painel/login` | senha obrigatória |
| `EmpresaForm` | painel | nome único, descrição (20–1000), URL do site |
| `VagaForm` | painel | empresa existente, campos obrigatórios, tamanho dos textos |

Todos os formulários enviados por POST são protegidos contra CSRF (Flask-WTF / `CSRFProtect`).

### 3.3 Rotas

**Públicas — blueprint `main` (`routes.py`)**

| Método | Rota | Descrição |
|---|---|---|
| GET | `/` | Página inicial: estatísticas do banco, 6 vagas mais recentes e empresas |
| GET | `/vagas` | Listagem com busca, filtros (área, senioridade, modalidade), ordenação e paginação |
| GET, POST | `/vagas/<codigo>` | Detalhes da vaga e envio de candidatura |
| POST | `/vagas/<codigo>/favoritar` | Marca/desmarca favorito (sessão); responde JSON quando chamado via `fetch` |
| GET | `/favoritos` | Vagas favoritadas pelo visitante |
| GET | `/empresas` | Empresas parceiras e quantidade de vagas abertas |
| GET | `/empresas/<slug>` | Detalhes da empresa e suas vagas |
| GET, POST | `/contato` | Formulário de contato (aceita `?assunto=` para pré-selecionar) |
| POST | `/newsletter` | Inscrição na newsletter |

**Administrativas — blueprint `admin` (`admin.py`, prefixo `/painel`, exige login)**

| Método | Rota | Descrição |
|---|---|---|
| GET, POST | `/painel/login` | Login com a senha do `.env` (não exige login) |
| GET | `/painel/logout` | Encerra a sessão administrativa |
| GET | `/painel/` | Resumo e tabelas de vagas e empresas |
| GET, POST | `/painel/empresas/nova` | Cadastrar empresa |
| GET, POST | `/painel/empresas/<id>/editar` | Editar empresa |
| GET, POST | `/painel/vagas/nova` | Publicar vaga (`?empresa=<id>` pré-seleciona a empresa) |
| GET, POST | `/painel/vagas/<id>/editar` | Editar vaga |
| POST | `/painel/vagas/<id>/alternar` | Ativar/desativar vaga |
| POST | `/painel/vagas/<id>/excluir` | Excluir vaga |
| GET | `/painel/candidaturas` | Candidaturas recebidas (`?vaga=<id>` filtra por vaga) |
| POST | `/painel/candidaturas/<id>/status` | Altera o status (Recebida, Em análise, Aprovada, Recusada) |
| GET | `/painel/mensagens` | Mensagens de contato e inscritos na newsletter |
| POST | `/painel/mensagens/<id>/lida` | Marca mensagem como lida/não lida |

### 3.4 Log

Configurado em `configurar_log()` (`techvagas/__init__.py`):

- saída no **console** e no arquivo **`logs/techvagas.log`** (até 1 MB por arquivo, 5 backups);
- nível definido por `LOG_LEVEL` no `.env` (`DEBUG` mostra tudo);
- formato: `data hora [NÍVEL] módulo.função:linha — mensagem`.

O que é registrado: cada requisição (método, URL, status, tempo e IP) em `DEBUG`; buscas de vagas com a
quantidade de resultados; formulários inválidos com os erros; candidaturas, mensagens e inscrições criadas
(`INFO`); candidaturas duplicadas; logins, tentativas com senha errada (`WARNING`) e acessos negados ao
painel; criação, edição e exclusão de vagas e empresas; páginas 404 e erros 500 (com *traceback*).

Exemplo:
```
2026-11-10 10:08:13,290 [DEBUG] routes.vagas:91 — Busca de vagas {'area': 'backend'} -> 2 resultado(s)
2026-11-10 10:08:17,973 [DEBUG] routes.vaga_detalhe:125 — Candidatura inválida na vaga BKD-027: {'email': ['Informe seu e-mail.']}
2026-11-10 10:09:02,114 [INFO] routes.vaga_detalhe:119 — Nova candidatura #1: maria@exemplo.com -> BKD-027
```

### 3.5 Variáveis de ambiente (`.env`)

| Variável | Padrão | Para que serve |
|---|---|---|
| `SECRET_KEY` | — | Assinatura da sessão e dos tokens CSRF (**troque em produção**) |
| `ADMIN_PASSWORD` | `admin123` | Senha do painel administrativo |
| `DATABASE_URL` | `sqlite:///instance/techvagas.db` | URL do banco |
| `AUTO_SEED` | `1` | Insere os dados de exemplo se o banco estiver vazio |
| `LOG_LEVEL` | `DEBUG` | Nível do log |
| `LOG_DIR` | `logs/` (na pasta do projeto) | Pasta onde o arquivo de log é gravado |
| `VAGAS_POR_PAGINA` | `9` | Paginação da listagem |

---

## 4. Como executar

### 4.1 Localmente

**Windows (PowerShell)**, na pasta do projeto:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1         # no Prompt de Comando (cmd): venv\Scripts\activate.bat
pip install -r requirements.txt
Copy-Item .env.example .env         # no cmd: copy .env.example .env  — depois edite os valores
python app.py                       # ou: flask --app app run --debug
```

Se o PowerShell bloquear o `Activate.ps1` ("a execução de scripts foi desabilitada"), rode uma vez
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo.

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                # depois edite os valores
python app.py                       # ou: flask --app app run --debug
```

Acesse http://127.0.0.1:5000. Na primeira execução o banco é criado em `instance/techvagas.db` e preenchido
com as 5 empresas e 12 vagas do Trabalho 1.

Comandos úteis:
```bash
flask --app app init-db     # cria as tabelas
flask --app app seed-db     # insere os dados de exemplo (se o banco estiver vazio)
flask --app app reset-db    # APAGA tudo e recria com os dados de exemplo
python -m pytest -q         # roda os testes automatizados (pip install pytest)
```

### 4.2 No PythonAnywhere

1. Em **Consoles → Bash**, clone o repositório e instale as dependências:
   ```bash
   git clone https://github.com/gabriel-abreu-ss/techvagas-flask.git
   cd techvagas-flask
   python3.10 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env && nano .env      # defina SECRET_KEY e ADMIN_PASSWORD
   ```
2. Em **Web → Add a new web app → Manual configuration** (mesma versão do Python do venv).
3. Em **Virtualenv**, informe `/home/SEUUSUARIO/techvagas-flask/venv`.
4. Abra o **WSGI configuration file** e substitua o conteúdo pelo de `pythonanywhere_wsgi.py`, trocando `SEUUSUARIO`.
5. Em **Static files**, adicione: URL `/static/` → Directory `/home/SEUUSUARIO/techvagas-flask/techvagas/static`.
6. Clique em **Reload**. O banco e os dados de exemplo são criados no primeiro acesso.

Para ver o log no servidor: `tail -f ~/techvagas-flask/logs/techvagas.log` (os erros também aparecem no *error log* da aba Web).

---

## 5. Guia do usuário

### 5.1 Visitante (quem procura vaga)

**Página inicial** — mostra quantas vagas, empresas e áreas existem, as 6 vagas mais recentes e as empresas
parceiras. Digite um termo na busca (ex.: *React*, *estágio*, *Python*) e clique em **Buscar**.

**Encontrar vagas** — no menu **Vagas**, escolha *Todas as vagas*, uma área ou *Somente estágios*. Na página
de vagas, use o painel da esquerda:
- **Buscar**: procura no título, nas tecnologias, no código da vaga e no nome da empresa;
- **Área**, **Senioridade**, **Modalidade** e **Ordenar por**: a lista é atualizada assim que você troca uma opção;
- **Limpar filtros** volta para todas as vagas. Quando houver mais de 9 resultados, use a paginação no fim da lista.

**Ver detalhes e candidatar-se** — clique no título ou em **Ver detalhes**. A página mostra tipo de contrato,
faixa salarial, tecnologias, descrição e requisitos. Preencha o formulário **Candidatar-se** (nome e e-mail
são obrigatórios; telefone, LinkedIn/portfólio e mensagem são opcionais), marque a autorização e clique em
**Enviar candidatura**. Se algum campo estiver errado, ele fica vermelho com a explicação. Cada e-mail pode
se candidatar uma única vez a cada vaga.

**Favoritos** — clique na estrela (☆) de qualquer vaga para salvá-la. O contador ao lado de **Favoritos**
no menu é atualizado na hora; a página **Favoritos** lista as vagas salvas. Clique de novo na estrela para remover.
Os favoritos ficam guardados na sessão do navegador.

**Empresas** — lista as empresas com segmento, cidade, descrição e número de vagas abertas. Clique em uma
empresa para ver todas as vagas dela.

**Contato** — preencha nome, e-mail, assunto e mensagem (mínimo de 10 caracteres), aceite ser contatado e
clique em **Enviar mensagem**. Os botões "Falar com a equipe" e "Quero cadastrar minha empresa" abrem o
formulário com o assunto *Quero publicar vagas* já selecionado.

**Newsletter** — no rodapé de qualquer página, informe seu e-mail e clique em **Inscrever**.

Após cada envio, uma mensagem de confirmação (ou de erro) aparece no canto inferior direito da tela.

### 5.2 Administrador (equipe do TechVagas)

1. Clique em **Área administrativa** no rodapé (ou acesse `/painel`) e entre com a senha definida em
   `ADMIN_PASSWORD` no `.env`. Após o login, aparece o menu **Painel** na barra de navegação.
2. **Visão geral** — cartões com o total de vagas ativas, empresas, candidaturas, mensagens não lidas e
   inscritos; tabela de vagas e tabela de empresas.
3. **Cadastrar empresa** — botão **Nova empresa**; preencha nome, segmento, cidade, site (opcional) e descrição.
4. **Publicar vaga** — botão **Publicar vaga** (ou o **+** na linha de uma empresa). Escolha a empresa e preencha
   os campos; tecnologias separadas por vírgula e um requisito por linha. O código é gerado automaticamente.
5. **Gerenciar vagas** — na tabela de vagas: ✏️ editar, 👁 ativar/desativar (vagas inativas somem do site
   público, mas continuam no banco) e 🗑 excluir (pede confirmação e apaga também as candidaturas da vaga).
   Na página de uma vaga, o administrador também vê os botões **Editar** e **candidatura(s)**.
6. **Candidaturas** — lista todas as candidaturas com dados de contato e mensagem. Altere o **status** no
   seletor da última coluna (é salvo automaticamente). Clicar no número da coluna *Cand.* filtra por vaga.
7. **Mensagens e newsletter** — mensagens de contato (as não lidas aparecem primeiro; use *Marcar como lida*)
   e a lista de e-mails inscritos na newsletter.
8. **Sair** — encerra a sessão administrativa.

---

> Projeto acadêmico. Empresas, vagas e candidaturas são fictícias, usadas apenas para fins didáticos.
