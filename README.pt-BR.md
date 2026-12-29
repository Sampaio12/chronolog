# ChronoLog (pt-BR)

**Controle de tempo local para freelancers e equipes pequenas — projetos, timer, valor por hora, ganhos e relatórios. Sem conta, sem nuvem, sem mensalidade, zero dependências.**

- Projetos com valor/hora e arquivamento; um timer por vez; lançamentos manuais com proteção contra sobreposição
- Estatísticas com ganhos em Decimal (sem erro de ponto flutuante), por projeto e por dia
- Exporta CSV (com proteção contra injeção de fórmula), JSON, Markdown e HTML; importação validada tudo-ou-nada
- Arquivo JSON com escrita atômica, backup `.bak` e guarda contra corrupção (arquivo danificado é preservado, nunca sobrescrito)

```bash
pip install .
chronolog --db trabalho.json project add "Site Novo" --rate 60
chronolog --db trabalho.json demo
python3 -m unittest discover -s tests -v   # 52/52 passando
```

Licença MIT — © 2026 Marcelo Sampaio Rego. Documentação completa em inglês no [README.md](README.md).
