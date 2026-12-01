"""
Dados iniciais (fictícios) do TechVagas — os mesmos do Trabalho 1,
que antes ficavam no js/script.js e agora vão para o banco de dados.
"""
from datetime import date

from flask import current_app

from .extensions import db
from .models import Empresa, Vaga

EMPRESAS = [
    {"slug": "nimbus", "nome": "Nimbus Cloud", "segmento": "Infraestrutura em nuvem",
     "cidade": "São Paulo, SP",
     "descricao": "Plataforma de hospedagem em nuvem para pequenas e médias empresas brasileiras, "
                  "com foco em simplicidade e suporte em português."},
    {"slug": "orbita", "nome": "Órbita Sistemas", "segmento": "Fintech", "cidade": "Curitiba, PR",
     "descricao": "Meios de pagamento para varejo físico e online, processando transações para "
                  "milhares de lojistas em todo o país."},
    {"slug": "praia", "nome": "Praia Tech", "segmento": "Turismo digital", "cidade": "Remoto (Brasil)",
     "descricao": "Aplicativos de turismo e experiências locais, conectando viajantes a pequenos "
                  "negócios em destinos turísticos."},
    {"slug": "cerrado", "nome": "Cerrado Analytics", "segmento": "Dados e BI", "cidade": "Goiânia, GO",
     "descricao": "Consultoria de dados que ajuda empresas do agronegócio a tomar decisões com "
                  "dashboards e relatórios sob medida."},
    {"slug": "vale", "nome": "Vale do Código", "segmento": "Serviços financeiros",
     "cidade": "Belo Horizonte, MG",
     "descricao": "Banco digital voltado a autônomos e microempreendedores, com forte investimento "
                  "em dados e experiência mobile."},
]

VAGAS = [
    {"codigo": "REM-014", "titulo": "Estagiário(a) de Desenvolvimento Frontend", "empresa": "nimbus",
     "area": "frontend", "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Remoto",
     "local": "Remoto (Brasil)", "salario": "R$ 1.800 + benefícios", "publicado": "2026-09-18",
     "tags": "HTML/CSS, JavaScript, React",
     "descricao": "Você vai apoiar o time de produto na construção de telas responsivas e componentes "
                  "reutilizáveis, com mentoria semanal de um dev sênior.",
     "requisitos": ["Cursando Análise e Desenvolvimento de Sistemas ou áreas afins",
                    "Conhecimento básico de HTML, CSS e JavaScript", "Disponibilidade de 6h diárias"]},
    {"codigo": "BKD-027", "titulo": "Desenvolvedor(a) Backend Pleno (Node.js)", "empresa": "orbita",
     "area": "backend", "tipo": "Efetivo (CLT)", "senioridade": "Pleno", "modalidade": "Híbrido",
     "local": "Curitiba, PR", "salario": "R$ 7.500 a R$ 9.200", "publicado": "2026-09-20",
     "tags": "Node.js, PostgreSQL, Docker",
     "descricao": "Atuação no time de plataforma de pagamentos, construindo APIs REST de alta "
                  "disponibilidade e participando do desenho de arquitetura.",
     "requisitos": ["Experiência com Node.js e bancos relacionais", "Vivência com testes automatizados",
                    "Comunicação clara em times multidisciplinares"]},
    {"codigo": "MOB-009", "titulo": "Desenvolvedor(a) Mobile Júnior (Flutter)", "empresa": "praia",
     "area": "mobile", "tipo": "Efetivo (CLT)", "senioridade": "Júnior", "modalidade": "Remoto",
     "local": "Remoto (Brasil)", "salario": "R$ 4.200 a R$ 5.000", "publicado": "2026-09-15",
     "tags": "Flutter, Dart, Firebase",
     "descricao": "Time enxuto responsável por um app de turismo local. Você vai implementar telas, "
                  "integrar com APIs e ajudar a manter a qualidade do app.",
     "requisitos": ["Já publicou algum app ou projeto pessoal em Flutter", "Familiaridade com Git",
                    "Curiosidade para aprender sobre UX mobile"]},
    {"codigo": "DAT-033", "titulo": "Analista de Dados Júnior", "empresa": "cerrado",
     "area": "dados", "tipo": "Efetivo (CLT)", "senioridade": "Júnior", "modalidade": "Presencial",
     "local": "Goiânia, GO", "salario": "R$ 3.800 a R$ 4.600", "publicado": "2026-09-10",
     "tags": "SQL, Power BI, Python",
     "descricao": "Você vai construir dashboards e relatórios para o time comercial, além de apoiar "
                  "análises exploratórias em conjuntos de dados de vendas.",
     "requisitos": ["SQL no dia a dia", "Noções de estatística descritiva",
                    "Vontade de aprender Python para dados"]},
    {"codigo": "DEV-041", "titulo": "Estagiário(a) de DevOps", "empresa": "nimbus",
     "area": "devops", "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Híbrido",
     "local": "São Paulo, SP", "salario": "R$ 2.000 + benefícios", "publicado": "2026-09-22",
     "tags": "Linux, Docker, CI/CD",
     "descricao": "Apoio na esteira de integração contínua e no monitoramento de ambientes de "
                  "homologação, com contato direto com infraestrutura em nuvem.",
     "requisitos": ["Conhecimentos básicos de Linux", "Interesse em automação e nuvem",
                    "Cursando cursos técnicos ou superior em TI"]},
    {"codigo": "UXI-018", "titulo": "Designer UX/UI Pleno", "empresa": "praia",
     "area": "uxui", "tipo": "Efetivo (CLT)", "senioridade": "Pleno", "modalidade": "Remoto",
     "local": "Remoto (Brasil)", "salario": "R$ 6.500 a R$ 8.000", "publicado": "2026-09-12",
     "tags": "Figma, Design System, Pesquisa",
     "descricao": "Você vai liderar entrevistas com usuários e evoluir o design system do produto "
                  "principal, em conjunto com o time de frontend.",
     "requisitos": ["Portfólio com projetos de produto digital",
                    "Experiência com Figma e testes de usabilidade",
                    "Facilidade para apresentar decisões de design"]},
    {"codigo": "FRT-052", "titulo": "Desenvolvedor(a) Frontend Sênior (Vue)", "empresa": "orbita",
     "area": "frontend", "tipo": "Efetivo (CLT)", "senioridade": "Sênior", "modalidade": "Remoto",
     "local": "Remoto (Brasil)", "salario": "R$ 11.000 a R$ 14.000", "publicado": "2026-09-08",
     "tags": "Vue 3, TypeScript, Acessibilidade",
     "descricao": "Referência técnica para um time de 5 desenvolvedores, responsável por definir "
                  "padrões de componentes e acessibilidade do produto.",
     "requisitos": ["Sólida experiência com Vue ou React",
                    "Vivência guiando decisões técnicas em equipe",
                    "Preocupação genuína com acessibilidade web"]},
    {"codigo": "BKD-061", "titulo": "Estagiário(a) de Backend (PHP/Laravel)", "empresa": "cerrado",
     "area": "backend", "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Presencial",
     "local": "Goiânia, GO", "salario": "R$ 1.700 + benefícios", "publicado": "2026-09-19",
     "tags": "PHP, Laravel, MySQL",
     "descricao": "Você vai trabalhar em módulos internos de relatórios, com acompanhamento próximo "
                  "de um desenvolvedor backend pleno.",
     "requisitos": ["Cursando graduação em TI", "Lógica de programação consolidada",
                    "Interesse em back-end e bancos de dados"]},
    {"codigo": "DAT-070", "titulo": "Cientista de Dados Pleno", "empresa": "vale",
     "area": "dados", "tipo": "Efetivo (CLT)", "senioridade": "Pleno", "modalidade": "Híbrido",
     "local": "Belo Horizonte, MG", "salario": "R$ 9.000 a R$ 11.500", "publicado": "2026-09-05",
     "tags": "Python, Machine Learning, Airflow",
     "descricao": "Você vai desenvolver modelos preditivos para o time de risco e colocar modelos em "
                  "produção junto ao time de engenharia de dados.",
     "requisitos": ["Experiência com modelagem preditiva",
                    "Python para dados (pandas, scikit-learn)", "Noções de deploy de modelos"]},
    {"codigo": "MOB-084", "titulo": "Estagiário(a) Mobile (Android nativo)", "empresa": "vale",
     "area": "mobile", "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Presencial",
     "local": "Belo Horizonte, MG", "salario": "R$ 1.900 + benefícios", "publicado": "2026-09-21",
     "tags": "Kotlin, Android, Git",
     "descricao": "Apoio na manutenção de um app bancário simplificado, com foco em correções de bugs "
                  "e pequenas funcionalidades supervisionadas.",
     "requisitos": ["Cursando graduação em TI", "Noções de Kotlin ou Java",
                    "Perfil colaborativo e curioso"]},
    {"codigo": "DEV-091", "titulo": "Engenheiro(a) DevOps Sênior", "empresa": "orbita",
     "area": "devops", "tipo": "Efetivo (CLT)", "senioridade": "Sênior", "modalidade": "Remoto",
     "local": "Remoto (Brasil)", "salario": "R$ 13.000 a R$ 16.000", "publicado": "2026-09-02",
     "tags": "Kubernetes, AWS, Terraform",
     "descricao": "Responsável por evoluir a infraestrutura como código e a confiabilidade dos "
                  "ambientes produtivos de um produto de pagamentos.",
     "requisitos": ["Experiência sólida com Kubernetes e nuvem pública", "Vivência com observabilidade",
                    "Boa comunicação com times de produto"]},
    {"codigo": "UXI-099", "titulo": "Estagiário(a) de UX Research", "empresa": "cerrado",
     "area": "uxui", "tipo": "Estágio", "senioridade": "Estágio", "modalidade": "Híbrido",
     "local": "Goiânia, GO", "salario": "R$ 1.800 + benefícios", "publicado": "2026-09-17",
     "tags": "Pesquisa, Figma, Entrevistas",
     "descricao": "Você vai apoiar entrevistas com usuários, organizar achados de pesquisa e ajudar a "
                  "traduzir insights em melhorias de produto.",
     "requisitos": ["Cursando Design, Psicologia ou TI", "Boa escrita e organização",
                    "Interesse genuíno em entender pessoas usuárias"]},
]


def popular_banco():
    """Insere empresas e vagas de exemplo. Retorna False se o banco já tiver dados."""
    if Empresa.query.first():
        current_app.logger.info("Seed ignorado: o banco já possui empresas cadastradas.")
        return False

    empresas = {}
    for dados in EMPRESAS:
        empresa = Empresa(**dados)
        db.session.add(empresa)
        empresas[dados["slug"]] = empresa

    for dados in VAGAS:
        dados = dict(dados)
        db.session.add(Vaga(
            codigo=dados["codigo"], titulo=dados["titulo"], empresa=empresas[dados["empresa"]],
            area=dados["area"], tipo=dados["tipo"], senioridade=dados["senioridade"],
            modalidade=dados["modalidade"], local=dados["local"], salario=dados["salario"],
            publicado=date.fromisoformat(dados["publicado"]), tags_texto=dados["tags"],
            descricao=dados["descricao"], requisitos_texto="\n".join(dados["requisitos"]),
        ))

    db.session.commit()
    current_app.logger.info("Seed concluído: %d empresas e %d vagas inseridas.",
                            len(EMPRESAS), len(VAGAS))
    return True
