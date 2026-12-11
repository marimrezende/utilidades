# Calendário cultural (Radar Cultural Rio)

Calendário só de leitura com shows, teatro, exposições, feiras e grandes musicais no Rio (e os grandes musicais de São Paulo).

- `index.html` é a página. Ela lê os eventos de `events.json`.
- `events.json` é atualizado toda semana, aos domingos, por uma tarefa agendada do Claude que copia os eventos do painel "Radar da Mari".
- `tools/montar_events.py` limpa e filtra os dados antes de gravar o `events.json` (só eventos: shows, teatro, exposições e feiras; sem marcações pessoais, sem o que terminou há mais de 30 dias).

Publicado pelo GitHub Pages a partir da branch `main`, pasta raiz do repositório; esta página fica em `/calendario/`.
