# securityforsec

Plataforma web de OSINT com foco em fontes públicas e verificações defensivas.

## Stack
- Frontend: React + TypeScript + Vite + Tailwind CSS
- API: Python + FastAPI
- Banco: PostgreSQL em produção (SQLite para desenvolvimento)
- Autenticação: JWT + hash Argon2

## Requisitos
- Python 3.11+
- Node.js 20+
- PostgreSQL 15+ (produção)

## Desenvolvimento local

### API
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```
API: http://localhost:8000  
Documentação: http://localhost:8000/docs

### Frontend
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```
Frontend: http://localhost:5173

## Publicação online
A aplicação está preparada para deploy em serviços que aceitem Docker:
1. Crie um PostgreSQL gerenciado e copie a URL de conexão.
2. Defina `DATABASE_URL`, `JWT_SECRET`, `CORS_ORIGINS` e `ADMIN_EMAIL` no ambiente do serviço da API.
3. Publique a pasta `backend` usando `backend/Dockerfile`.
4. Publique a pasta `frontend` como site estático com `VITE_API_URL` apontando para a URL HTTPS da API.
5. Configure o domínio e HTTPS no provedor.

Não publique com `JWT_SECRET=change-me`. Gere um segredo aleatório longo:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Primeiro administrador
Cadastre uma conta usando o e-mail configurado em `ADMIN_EMAIL`. Essa conta recebe a função `admin` automaticamente. Configure esse e-mail antes do primeiro cadastro.

## Ferramentas incluídas
- Consulta DNS (A, AAAA, MX, NS, TXT)
- Informações públicas de IP
- Verificação TLS/SSL de domínio
- Verificação de registros MX de um domínio
- Atalhos para pesquisa OSINT em fontes públicas

As ferramentas não tentam acessar contas, contornar autenticação, explorar vulnerabilidades ou coletar dados privados. Consultas DNS/TLS são limitadas a domínios públicos. Respeite os termos dos serviços consultados.

## Publicar o frontend no Netlify

Este repositório já inclui `netlify.toml`. O Netlify publica somente o frontend React; a API FastAPI e o PostgreSQL precisam ficar hospedados separadamente. O arquivo `render.yaml` prepara a API e o banco no Render.

1. Envie este projeto para um repositório GitHub.
2. No Netlify, escolha **Add new site → Import an existing project** e conecte o repositório.
3. O Netlify detectará o `netlify.toml`: base `frontend`, comando `npm install && npm run build`, pasta publicada `dist`.
4. Antes de publicar, abra **Site configuration → Environment variables** e crie `VITE_API_URL` com a URL HTTPS pública da API (ex.: `https://securityforsec-api.onrender.com`). Não coloque `/` no final.
5. Publique o site. O fallback SPA já está configurado no `netlify.toml`.

### Hospedar API + banco no Render

1. No Render, escolha **New → Blueprint** e selecione o mesmo repositório.
2. O Render lerá `render.yaml` e criará o serviço Docker da API e o PostgreSQL. Confirme a criação.
3. Quando o Render pedir os valores `ADMIN_EMAIL` e `CORS_ORIGINS`, informe o e-mail que será administrador e a URL do site Netlify, por exemplo `https://seu-site.netlify.app`.
4. Copie a URL pública HTTPS do serviço da API e configure-a no Netlify como `VITE_API_URL`.
5. Faça novo deploy do frontend no Netlify para incorporar a variável.

O primeiro cadastro feito com o endereço definido em `ADMIN_EMAIL` recebe a função de administrador. Guarde as credenciais com segurança. Nunca coloque `JWT_SECRET` no Netlify: ele pertence somente ao ambiente privado da API.
