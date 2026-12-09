# Fronteira eficiente

Página estática (`site/index.html`) publicada no GitHub Pages a cada push na `main`, sem build.

É um estudo ilustrativo: planos e classes com nomes genéricos e carteira atual arredondada a 1 p.p.
A página abre com a rodada oficial pré-calculada (Markowitz, Michaud e risk parity). O modo Simular
recalcula Markowitz, mínima variância e risk parity no navegador e permite trocar classes, premissas e
limites, inclusive classes extras de renda fixa local, exterior e alternativos.

`ferramentas/montar_series_extras.py` monta as séries das classes extras a partir de dados públicos
(ANBIMA, Banco Central, B3 e Yahoo Finance) coletados no repositório Dados-mercado.
