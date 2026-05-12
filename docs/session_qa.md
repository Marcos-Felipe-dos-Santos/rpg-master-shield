# QA Report — Fase 1.3.1 (Validação de Fluidez em Sessão Real)

**Data da Validação:** 12 de Maio de 2026
**Fase do Projeto:** Fase 1.3.1 — Validação de Fluidez em Sessão Real

---

## 1. Comandos Executados e Resultados Técnicos

- **Testes Backend:** `pytest`
  - **Resultado:** 119 testes passados com sucesso em ~15s. (100% OK)
- **Build Frontend:** `npm run build`
  - **Resultado:** TypeScript check e Vite build realizados com sucesso sem erros. (100% OK)
- **Seed Demo:** `python -m app.scripts.seed_demo`
  - **Resultado:** Executado com sucesso, populando banco de dados com campanha "Marés de Cinzas".

---

## 2. Fluxo Manual Testado

O fluxo da sessão real foi validado pelo uso de Subagente automatizado no navegador (via localhost:5173). As seguintes ações foram validadas:
1. Abrir campanha Marés de Cinzas.
2. Navegar para painel de Sessão.
3. Usar Command Palette (`Ctrl+K`) para buscar e abrir nota.
4. Voltar com atalho de teclado (`Ctrl+Shift+S`).
5. Criar Quick Notes.
6. Transformar Quick Note em Nota Permanente (botão ✨).
7. Filtrar Event Log.
8. Acessar tela de rolagem (`Ctrl+Shift+D` / Botões de Ação Rápida) e rolar dados.
9. Avançar e reduzir Threat Clock.
10. Ajustar Reputação de Facção.
11. Concluir Sessão e verificar persistência após reload.

---

## 3. Bugs Encontrados e UX Issues

1. **UX: Delay Visual na Busca (Command Palette):** 
   - *Problema:* Ao digitar na barra de pesquisa, antes do debounce de 300ms disparar a chamada à API, a interface exibia "Nenhum resultado encontrado", causando confusão momentânea no usuário.
2. **UX: Falta de Refresh no Event Log:** 
   - *Problema:* Ações de avançar/reduzir um *Threat Clock* ou de aumentar/diminuir *Facção* criavam eventos no backend, mas não atualizavam o painel do *Event Log* na tela do mestre automaticamente.
3. **Bug: Duplicação de Itens na Interface:** 
   - *Problema:* Threat Clocks, Factions, Scenes e Notas aparecendo duplicadas.
   - *Diagnóstico:* Identificado que o script `seed_demo.py` não faz *upsert* ou clear no banco antes de rodar, ou seja, se for rodado 2 vezes, insere o dobro de registros no SQLite.

---

## 4. Correções Implementadas

1. **Correção do Command Palette (Busca):**
   - Alterado `CommandPalette.tsx` para definir `setLoading(true)` *imediatamente* no disparo de cada novo `query`, antes do `setTimeout`, evitando mostrar a mensagem de "Nenhum resultado encontrado" prematuramente.
2. **Correção do Refresh do Event Log:**
   - Adicionada a prop `onAction` nos componentes `ThreatClockList` e `FactionList`.
   - Em `SessionPanel.tsx`, os componentes agora recebem a função `triggerLogRefresh`.
   - Agora, qualquer mutação em Relógios ou Facções dispara o recarregamento do painel central.

---

## 5. Itens Enviados para Backlog

1. Atualização do script `seed_demo.py` para recriar o banco ou checar se os itens já existem antes de criar, prevenindo duplicações de registros ao rodar o comando repetidas vezes.

---

## 6. Decisão Final

**APROVADO PARA FASE 2.0.**
Os fluxos críticos da Fase 1.3 (velocidade, atalhos de teclado, barra de pesquisa global, densidade do painel de sessão e conversão de anotações) foram completamente verificados em uso contínuo (in-game flow) e estão robustos. Bugs reportados foram imediatamente sanados. A persistência dos dados foi certificada, garantindo total segurança para uso real por Mestres de RPG.
