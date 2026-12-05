# Diário de Momentos

> Um diário pessoal para registrar os momentos do dia, marcar quem estava com você e acompanhar a sua rotina de escrita com gráficos.

**Acesse online:** https://devrafcks.pythonanywhere.com

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.1-092E20?logo=django&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-CDN-06B6D4?logo=tailwindcss&logoColor=white)
![Tabler Icons](https://img.shields.io/badge/Tabler_Icons-webfont-206BC4?logo=tabler&logoColor=white)
![Chart.js](https://img.shields.io/badge/Chart.js-4-FF6384?logo=chartdotjs&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![PythonAnywhere](https://img.shields.io/badge/Deploy-PythonAnywhere-1D9FD7?logo=python&logoColor=white)

![Painel do Diário de Momentos](docs/painel.png)

## Funcionalidades

- **Painel com indicadores:** total de anotações, anotações do mês, pessoas e tags.
- **Gráficos (Chart.js):** anotações por mês nos últimos 12 meses e a distribuição de anotações por pessoa.
- **Anotações:** listagem em cards com busca por título ou texto, filtros por tag e por pessoa, e paginação.
- **Escrever:** formulário com tags livres (sugestões das tags já usadas) e seleção das pessoas que estavam com você.
- **Pessoas:** cadastro com foto opcional e contagem de momentos por pessoa; clicar em uma pessoa filtra as anotações dela.
- **Visão por dia:** todas as anotações de uma data, com opção de excluir as do dia (com confirmação).
- **Feedback:** mensagens de sucesso e erro após cada ação.
- **Visual:** paleta azul e roxa original do projeto, fundo com grade e gradiente, cards com a imagem de ondas e ícones do Tabler Icons.
- **Tema claro e escuro:** segue o sistema e pode ser alternado no menu.
- **Responsivo:** funciona bem no celular e no desktop.
- **Dados de demonstração:** comando `seed_demo` que popula o diário com 10 pessoas fictícias (com foto) e 48 momentos espalhados pelo último ano.

![Lista de anotações com busca e filtros](docs/anotacoes.png)

![Pessoas com foto e contagem de momentos](docs/pessoas.png)

## Tecnologias

| Camada | Ferramenta |
| --- | --- |
| Backend | Python 3.10+ e Django 5.1 |
| Banco de dados | SQLite |
| Interface | Templates do Django, Tailwind CSS (CDN), Tabler Icons, fontes Sora e Inter |
| Gráficos | Chart.js 4 |
| Arquivos estáticos | `collectstatic` + WhiteNoise / mapeamento estático do servidor |

## Como rodar localmente

```bash
git clone https://github.com/devrafcks/Diario-de-momentos.git
cd Diario-de-momentos

python -m venv venv
source venv/bin/activate        # no Windows: venv\Scripts\activate

pip install Django==5.1.4 pillow whitenoise

python manage.py migrate
python manage.py seed_demo      # opcional: recria os dados de demonstração
python manage.py runserver
```

Abra http://127.0.0.1:8000.

> O `seed_demo` **apaga** as anotações, pessoas e tags existentes antes de criar os dados de exemplo. Opções: `--total 60` (quantidade de anotações) e `--seed 7` (outra combinação aleatória).

O repositório já inclui um `db.sqlite3` com os dados de demonstração e as fotos das pessoas em `media/foto/demo/` (retratos de uso livre do [randomuser.me](https://randomuser.me)), então o projeto abre com conteúdo logo após o clone.

### Variáveis de ambiente

| Variável | Padrão | Descrição |
| --- | --- | --- |
| `SECRET_KEY` | chave de desenvolvimento | Defina uma chave própria em produção |
| `DEBUG` | `True` | Use `False` em produção |

## Deploy

A versão online roda no plano gratuito do [PythonAnywhere](https://www.pythonanywhere.com):

1. Clone o repositório em `/home/<usuario>/Diario-de-momentos` e crie um virtualenv com as dependências.
2. Crie um web app (configuração manual, Python 3.10) apontando para o virtualenv.
3. No arquivo WSGI, defina `DJANGO_SETTINGS_MODULE=core.settings`, `SECRET_KEY` e `DEBUG=False`.
4. Rode `python manage.py migrate` e `python manage.py collectstatic`.
5. Mapeie `/static/` para `staticfiles/` e `/media/` para `media/` na aba Web e recarregue o app.

Para atualizar: `git pull`, `collectstatic` e reload. No plano gratuito, o app precisa ser renovado a cada 3 meses pelo botão na aba Web.

## Estrutura

```
core/       configurações, URLs e WSGI do projeto
diario/     app principal: models, views, templates e comando seed_demo
templates/  layout base e arquivos estáticos
docs/       capturas de tela
```

## Autor

**Rafael Henrique Blanco** · [github.com/devrafcks](https://github.com/devrafcks)
