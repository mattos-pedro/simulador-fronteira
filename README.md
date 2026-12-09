# Simulador de Carteira — Fundação Libertas (Vite)

Projeto React + Vite pronto para build e publicação no GitHub Pages.

## Estrutura

```
simulador-libertas-vite-ajustado/
├── index.html
├── package.json
├── vite.config.js
├── build.bat
├── build.sh
├── src/
│   ├── main.jsx
│   └── App.jsx
└── .github/
    └── workflows/
        └── deploy.yml
```

## Rodar localmente

```bash
npm install
npm run dev
```

## Gerar build

```bash
npm run build
npm run preview
```

## Publicar no GitHub Pages

1. Crie um repositório chamado `simulador-libertas`
2. Envie todos os arquivos deste projeto para a branch `main`
3. No GitHub, vá em **Settings > Pages**
4. Em **Build and deployment**, escolha **GitHub Actions**
5. A workflow fará o deploy automaticamente a cada `push` na `main`

## Observações

- `vite.config.js` já está com `base: '/simulador-libertas/'`
- Se o nome do repositório mudar, ajuste esse `base`
- O app não usa backend; é um front-end estático

## Fronteira eficiente (página estática)

`public/fronteira/index.html` é publicada junto com o simulador em `/simulador-libertas/fronteira/`.
É um estudo ilustrativo: planos e classes com nomes genéricos e carteira atual arredondada a 1 p.p.
A página abre com a rodada oficial pré-calculada; o modo Simular recalcula Markowitz, mínima variância
e risk parity no navegador e permite trocar classes (inclusive extras de exterior, ouro, IMA-B 5+, IRF-M
e crédito de infraestrutura), premissas e limites.

`ferramentas/montar_series_extras.py` monta as séries das classes extras a partir de dados públicos
(ANBIMA, Banco Central, B3 e Yahoo Finance) coletados no repositório Dados-mercado.
