# Modo silencioso (regra do Neto, 04/12/2026)

Vale para TODAS as tarefas que avisam o Neto pelo bot do Telegram (chat_id 1008078957).

1. Antes de mandar qualquer aviso ao Neto, leia `dados/modo_silencioso.json` (do clone). Se HOJE (fuso America/Sao_Paulo) estiver dentro de algum período (`inicio` ≤ hoje ≤ `fim`, datas inclusive), o modo silencioso está LIGADO.
2. Com o modo LIGADO:
   - As tarefas continuam fazendo o trabalho normalmente (site, dashboard, registros, planilha, mensagens já autorizadas para outras pessoas, como os lembretes ao Levi).
   - NÃO mande ao Neto avisos que não são urgentes (novidades de repertório, perguntas de tom, resumos, relatórios, confirmações de envio). Em vez disso, GUARDE o texto do aviso no dashboard: documento `avisos/pendentes` do artifact 3858bb77-c142-48ff-8d11-398ba38d4772 (db_get; depois db_write `set` se não existir, ou `update` com ifVersion, acrescentando à lista `itens` um objeto {"em": "<AAAA-MM-DD HH:MM>", "tarefa": "<nome curto>", "texto": "<aviso>"}).
   - Só mande na hora o que é URGENTE: algo que exige ação do Neto antes de um culto que acontece em até 2 dias (ex.: repertório do culto sem conseguir publicar, registro do culto falhou) — e mesmo assim numa mensagem curta.
3. Com o modo DESLIGADO: se `avisos/pendentes` tiver itens, mande ao Neto UMA mensagem "📬 Enquanto você estava fora:" com os itens resumidos (um por linha, com a data), e depois esvazie a lista (`update` com `itens: []` e ifVersion). Depois siga com o aviso normal da tarefa, se houver.
4. Nunca coloque o conteúdo dos avisos no repositório (é público).
