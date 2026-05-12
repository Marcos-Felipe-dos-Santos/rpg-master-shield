# Walkthrough — Campanha Pirata "Marés de Cinzas"

Guia passo-a-passo para testar todas as funcionalidades do RPG Master Shield usando uma campanha pirata de exemplo.

---

## Pré-requisitos

```bash
# Terminal 1 — Backend
cd backend
.venv\Scripts\activate
uvicorn app.main:app --port 8000

# Terminal 2 — Frontend
cd frontend
npm run dev
```

Acesse http://localhost:5173

---

## Atalho: Seed automático

Para popular a campanha demo automaticamente:

```bash
cd backend
.venv\Scripts\activate
python -m app.scripts.seed_demo
```

Depois abra o app e selecione **Marés de Cinzas**.

---

## Passo-a-passo manual

### 1. Criar campanha

1. Abra http://localhost:5173
2. Clique **+ Nova Campanha**
3. Nome: `Marés de Cinzas`
4. Descrição: `Campanha pirata no Mar de Cinzas`
5. Clique **Criar**
6. A campanha aparece na lista. Clique nela para abrir.

**Validação:** A campanha aparece na lista e ao clicar abre o dashboard com sidebar.

---

### 2. Criar notas com wiki-links

#### Nota 1 — Clayhost
1. Na aba **📝 Notas**, digite `Clayhost` no campo "Nova nota..."
2. Clique **Criar**
3. Clique na nota → **✏️ Editar**
4. Cole o conteúdo:
```
Porto principal do Mar de Cinzas. Controlado pelo Conselho dos Capitães.

Locais importantes:
- [[Mercado Negro de Clayhost]]
- Porto velho
- Taverna do Kraken

NPCs conhecidos:
- [[Doran Velas-Negras]]
- Mestra Yelena (curandeira)
```
5. Clique **💾 Salvar**

**Validação:** Os links `[[Mercado Negro de Clayhost]]` e `[[Doran Velas-Negras]]` aparecem destacados em dourado na seção "Links nesta nota".

#### Nota 2 — Mercado Negro de Clayhost
1. Crie nova nota: `Mercado Negro de Clayhost`
2. Edite com:
```
Rede de contrabando que opera nos becos de [[Clayhost]].

O que se encontra:
- Poções proibidas
- Mapas de naufrágios
- Informações sobre rotas mercantes

Rumor: a loja de poções é fachada para algo maior.
```
3. Salve.

**Validação:** Link para `[[Clayhost]]` aparece na seção de links.

#### Nota 3 — Doran Velas-Negras
1. Crie nova nota: `Doran Velas-Negras`
2. Edite com:
```
Capitão pirata veterano de [[Clayhost]]. Conhecido por nunca perder uma aposta.

- Navio: A Lâmina Salgada
- Tripulação: ~30 marinheiros
- Reputação: temido mas justo

Segredo: sabe a localização de um tesouro antigo.
```
3. Salve.

---

### 3. Verificar backlinks

1. Clique na nota **Clayhost**
2. Na parte inferior, deve aparecer a seção **← Backlinks** contendo:
   - `Mercado Negro de Clayhost`
   - `Doran Velas-Negras`

**Validação:** Ambas as notas que referenciam `[[Clayhost]]` aparecem como backlinks.

---

### 4. Criar pin no mapa

1. Vá para a aba **🗺️ Mapa**
2. Clique em qualquer posição do mapa (canvas com grid de pontos)
3. Um marcador pulsante amarelo aparece
4. Digite nome: `Clayhost`
5. Selecione tipo: **🏰 Cidade**
6. Clique **Criar**

**Validação:** Um pin azul aparece no mapa. Ao passar o mouse, mostra "Clayhost (city)".

---

### 5. Criar sessão

1. Vá para a aba **🎭 Sessão**
2. No campo "Nova sessão...", digite: `Sessão 03 - Rua de Comércio`
3. Clique **Criar**
4. A sessão aparece na lista como `#1 Sessão 03 - Rua de Comércio (planned)`

**Validação:** A sessão aparece com status "planned". Os contadores no topo mostram 1 sessão.

---

### 6. Criar segredo

1. Vá para a aba **🔒 Segredos**
2. Título: `Loja de poções é fachada`
3. Conteúdo: `A loja de poções do Mercado Negro é controlada pelo culto do Leviatã.`
4. Clique **+ Criar Segredo**
5. O segredo aparece com status **🔒 Oculto**
6. Clique em **👂 Rumor** para mudar o status

**Validação:** O segredo muda para status "Rumor" e aparece com cor amarela.

---

### 7. Criar cena

1. Vá para a aba **🎬 Cenas**
2. Título: `Contato do mercado negro`
3. Localização: `Clayhost - Beco do Kraken`
4. Descrição: `Os jogadores encontram um informante no beco atrás da taverna.`
5. Clique **+ Criar Cena**

**Validação:** A cena aparece com status "📋 Preparada" e mostra a localização.

---

### 8. Rolar dados

1. Vá para a aba **🎲 Dados**
2. No campo de expressão, digite: `1d20+5`
3. Clique **🎲 Rolar**
4. O resultado aparece em destaque (número grande dourado)
5. O histórico mostra a rolagem

**Testes adicionais:**
- Clique nos botões rápidos (d4, d6, d8, d10, d12, d20, d100)
- Mude para **Vantagem** e role d20
- Tente digitar `abc` e role → deve mostrar mensagem de erro

**Validação:** Resultados corretos, histórico atualiza, erros mostram mensagem clara.

---

### 9. Criar tabela rápida de rumores

1. Vá para a aba **📊 Tabelas**
2. Nome: `Rumores da Taverna`
3. No campo de entradas, digite (uma por linha):
```
Um navio fantasma foi visto perto do Recife dos Ossos.
O Conselho dos Capitães vai se reunir em lua cheia.
Dizem que Doran encontrou um mapa para a Ilha do Leviatã.
A guarda portuária está subornada. Qualquer um pode entrar.
Um kraken foi avistado na Baía das Lâminas.
Nada de interessante hoje. O rum está bom, pelo menos.
```
4. Clique **+ Criar Tabela**

---

### 10. Rolar na tabela

1. Na tabela "Rumores da Taverna", clique **🎲 Rolar**
2. Um resultado aleatório aparece em destaque

**Validação:** O resultado é uma das 6 entradas da tabela.

---

### 11. Escudo do Mestre e Sessão Ativa

1. Volte para a aba **🎭 Sessão**. Agora você deve ver o Dashboard completo (Escudo do Mestre) com 3 colunas.
2. Na coluna **Acontecendo Agora** (Event Log), digite `Os jogadores encontram o informante.` e clique em **Log**.
3. Na coluna **Acontecendo Agora**, na aba Quick Notes (Notas da Sessão), digite `Nome do NPC: Bartolomeu` e clique em **Salvar (Ctrl+Enter)**.
   *A nota deve aparecer na lista e registrar um evento automático no Event Log.*
4. Na coluna da direita, em **⏱️ Threat Clocks**, crie um relógio: `Ataque do Leviatã` com tamanho `6`.
5. Avance o relógio clicando no `+`. A cor deve preencher um bloco e um evento deve aparecer no Log de Eventos.
6. Na coluna da direita, em **🏴 Facções**, crie `Irmandade Escarlate`.
7. Clique em `+` na Irmandade Escarlate para aumentar a reputação (+1). A cor deve ficar verde e registrar no Event Log.

**Validação:** O dashboard de 3 colunas funciona de forma unificada, Quick Notes e botões de Clocks/Facções afetam instantaneamente o Event Log sem recarregar a página.

---

### 12. Busca, Atalhos e Transformação (Fase 1.3)

1. Pressione `Ctrl+K`. A Command Palette (Busca Global) deve abrir no centro da tela.
2. Comece a digitar `Mercado`. Os resultados devem aparecer mostrando "Mercado Negro de Clayhost".
3. Clique no resultado e a aba de Notas deve se abrir com a nota selecionada (ou a lista no mínimo mudará a aba para notas).
4. Pressione `Ctrl+Shift+D` para pular direto para a aba de Dados. Pressione `Ctrl+Shift+S` para voltar para a aba de Sessão.
5. Na aba de Sessão, em "Notas da Sessão", você deve ter a nota do NPC Bartolomeu que criou antes. Passe o mouse sobre ela e clique no ícone "✨".
6. O Log de Eventos registrará "Nota convertida: Nome do NPC: Bartolomeu".
7. Vá para a aba **📝 Notas** (ou use a Command Palette para buscar Bartolomeu) e verifique que uma nova nota foi criada permanentemente.
8. No Log de Eventos da Sessão, brinque com os filtros de limite (ex. 30, 50) e filtro de categoria (ex. Notas, Cenas).

**Validação:** A busca funciona instantaneamente, os atalhos de navegação otimizam o fluxo, e transformar Quick Notes em Notas permanentes é suave.

---

## Checklist de validação final

| # | Item | Esperado | OK? |
|---|------|----------|-----|
| 1 | Campanha aparece na lista | Sim | ☐ |
| 2 | 3 notas criadas | Sim | ☐ |
| 3 | Wiki-links detectados | Dourado na nota | ☐ |
| 4 | Backlinks de Clayhost | 2 backlinks | ☐ |
| 5 | Pin no mapa | Visível com hover | ☐ |
| 6 | Sessão criada | Status planned | ☐ |
| 7 | Segredo com status | Transição funciona | ☐ |
| 8 | Cena preparada | Com localização | ☐ |
| 9 | Rolagem 1d20+5 | Resultado 6–25 | ☐ |
| 10 | Input inválido rejeitado | Mensagem de erro | ☐ |
| 11 | Tabela criada | 6 entradas | ☐ |
| 12 | Roll na tabela | Resultado aleatório | ☐ |
| 13 | Escudo do Mestre ativado | 3 colunas visíveis | ☐ |
| 14 | Log / Nota Rápida criados | Event Log atualiza | ☐ |
| 15 | Threat Clock avançado | Cor + Log | ☐ |
| 16 | Facção criada e +1 Rep | Verde + Log | ☐ |
| 17 | Reiniciar backend | Dados persistem | ☐ |
| 18 | Criar 2ª campanha | Dados isolados | ☐ |
| 19 | Notas com acentos | Título preservado | ☐ |
| 20 | Busca Ctrl+K | Localiza entidades | ☐ |
| 21 | Transformar Quick Note | Vira nota, log criado | ☐ |
| 22 | Filtros do Event Log | Filta localmente | ☐ |
