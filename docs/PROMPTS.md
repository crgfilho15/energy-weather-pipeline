# Starter prompts (copy into Claude Code, in Portuguese)

## Session 1: review what exists
Use plan mode. Leia README, src/, sql/, config/, docker-compose.yml e requirements.txt, rode `git log --oneline`, e me diga: o que existe, o que funciona, o que falta para a Fase 0 do docs/ROADMAP.md. Nao altere nada ainda. Depois proponha a estrutura de pastas do CLAUDE.md e espere minha aprovacao.

## Session 2: make the stack run
Rode `docker compose up` e me diga o que falha. Proponha correcoes minimas, uma por vez, e espere minha aprovacao antes de cada mudanca em src/ ou sql/.

## Session 3: model with a seasonal-naive baseline
Implemente em src/forecasting o split temporal, o baseline sazonal ingenuo e um modelo. Escreva primeiro um teste de vazamento. Reporte MAE e RMSE.

## Session 4: API
Crie src/api com /health e /predict (Pydantic), com testes, seguindo .claude/rules/api.md.

## Before each commit
Use o subagente reviewer no diff atual.

## When the context gets long
Use /compact e mantenha: fase atual, decisoes tomadas, proximo passo.
