# O relevo do voto

Site interativo sobre a geografia do 2º turno das eleições presidenciais no Brasil, de 1989 a 2026, por unidade da federação. Cada estado ergue uma coluna do tamanho do saldo de votos entre o candidato do PT e o adversário.

O arquivo `index.html` é autocontido: traz os dados e a biblioteca 3D embutidos e funciona sem internet. Para usar localmente, baixe o arquivo e abra com duplo clique.

## Técnicas de visualização

- **Relevo 3D**: colunas com altura proporcional ao saldo de votos, aos votos de cada lado ou à mudança em relação à eleição anterior.
- **Coroplético**: cor pela margem no 2º turno, em pontos percentuais.
- **Dorling**: círculos com área proporcional ao eleitorado apto.
- **Prismas 3D**: estados extrudados; cor e altura pela margem, com animação da série.

## Dados e método

- Fonte: Tribunal Superior Eleitoral (TSE), resultados do 2º turno por UF. Votos do exterior não incluídos.
- Saldo = votos do candidato do PT menos votos do adversário. O agrupamento "candidato do PT x adversário" é uma escolha analítica; os adversários mudam a cada eleição.
- 1994 e 1998 foram decididas no 1º turno e não fazem parte da série de 2º turno.
- Os dados são agregados por UF. As associações observadas não indicam comportamento individual de eleitores.

## Estrutura

- `index.html`: o site completo, versão offline.
- `dados/dados.json`: dados por UF e eleição usados no site.
- `scripts/dados_site.py`: script que gera `dados.json` a partir da base do projeto.

## Tecnologia

deck.gl 9.4.1 (MIT License, vis.gl), embutido no `index.html`.

## Autor

Luiz Antonio de Almeida Melo. ORCID: 0009-0003-7012-7613.
