# 🤝 Contribuindo com o Projeto

Obrigado por considerar contribuir com o Albion Online Discord Bot! 🚀  
Este guia ajudar\u00e1 voc\u00ea a come\u00e7ar.

---

## 📋 Regras Básicas

1. **Seja respeitoso e colaborativo** com todos os contribuidores
2. **Descreva claramente** suas mudan\u00e7as em commits e PRs
3. **Mantenha a compatibilidade** com o c\u00f3digo existente
4. **Escreva c\u00f3digo limpo** e coment\u00e1rios quando necess\u00e1rio
5. **Abra issues** antes de enviar grandes mudan\u00e7as

---

## 🔧 Como Contribuir

### 1. Fork o Projeto

```bash
# Clique no bot\u00e3o Fork no GitHub
# Depois clone seu fork
git clone https://github.com/seu-usuario/V17.git
cd V17
```

### 2. Configure o Ambiente

```bash
# Instale as depend\u00eancias
pip install discord-py aiohttp pillow
# ou
uv add discord-py aiohttp pillow

# Configure o token (para testes)
export DISCORD_BOT_TOKEN="seu_token_de_teste"
```

### 3. Crie uma Branch

```bash
# Use nomes descritivos
git checkout -b feature/nome-da-feature
# ou
git checkout -b fix/nome-do-bug
```

### 4. Fa\u00e7a suas Mudan\u00e7as

- Siga o estilo de c\u00f3digo existente
- Adicione coment\u00e1rios para l\u00f3gica complexa
- Atualize documenta\u00e7\u00e3o se necess\u00e1rio
- Teste suas mudan\u00e7as completamente

### 5. Commit suas Mudan\u00e7as

Use mensagens de commit claras e descritivas:

```bash
# Bons exemplos
git commit -m "feat: adiciona comando /regear-history"
git commit -m "fix: corrige erro no /build-price com itens inv\u00e1lidos"
git commit -m "docs: atualiza README com novos comandos"
git commit -m "refactor: reorganiza fun\u00e7\u00f5es de balan\u00e7o"

# Maus exemplos (evite)
git commit -m "atualiza\u00e7\u00e3o"
git commit -m "corrige bug"
git commit -m "WIP"
```

### 6. Push para o GitHub

```bash
git push origin feature/nome-da-feature
```

### 7. Abra um Pull Request

1. V\u00e1 para o reposit\u00f3rio original no GitHub
2. Clique em "Pull Request"
3. Descreva suas mudan\u00e7as detalhadamente
4. Referencie issues relacionadas (#123)

---

## 🧪 Testando suas Mudan\u00e7as

### Testes B\u00e1sicos

1. **Inicie o bot**
```bash
python src/main.py
```

2. **Verifique os logs**
- Bot deve conectar sem erros
- Comandos devem sincronizar (19 comandos)
- Nenhum erro de importa\u00e7\u00e3o

3. **Teste comandos modificados**
- Execute o comando no Discord
- Verifique resposta e comportamento
- Teste casos extremos e entradas inv\u00e1lidas

### Testes de Tradu\u00e7\u00e3o

Se modificou mensagens:

1. Adicione tradu\u00e7\u00f5es em `bot-language/translations.json` para **todos os 9 idiomas**
2. Teste com `/bot-language` selecionando diferentes idiomas
3. Verifique se todas as mensagens aparecem corretamente

---

## 📂 Estrutura do C\u00f3digo

```
src/main.py          # C\u00f3digo principal
├── Config           # Linhas 1-30 (constantes, vari\u00e1veis globais)
├── Translations     # Linhas 95-175 (sistema de tradu\u00e7\u00e3o)
├── Item Loading     # Linhas 274-350 (carregamento de itens)
├── Commands         # Linhas 800+ (comandos slash)
│   ├── /build-price
│   ├── /balance-*
│   ├── /regear-*
│   ├── /cta-*
│   ├── /multa-*
│   └── ...
└── Startup          # Linhas 2740+ (inicializa\u00e7\u00e3o)
```

---

## 🎨 Estilo de C\u00f3digo

### Python

```python
# Bom: Fun\u00e7\u00f5es bem documentadas
def get_balance(user_id: int) -> int:
    \"\"\"
    Retorna o saldo de um usu\u00e1rio.
    
    Args:
        user_id: Discord user ID
        
    Returns:
        Saldo do usu\u00e1rio em moedas
    \"\"\"
    return balances.get(user_id, 0)

# Bom: Tratamento de erros
try:
    await interaction.response.send_message(T("success"))
except Exception as e:
    print(f"❌ Error in command: {e}")
    await interaction.followup.send(f"❌ Erro: {e}", ephemeral=True)
```

### Tradu\u00e7\u00f5es

```python
# Sempre use a fun\u00e7\u00e3o T() para textos vis\u00edveis ao usu\u00e1rio
await interaction.response.send_message(T("item_not_found", query=item_name))

# Nunca use strings hardcoded em ingl\u00eas/portugu\u00eas
await interaction.response.send_message("Item n\u00e3o encontrado")  # ❌ ERRADO
```

---

## ✅ Checklist antes do PR

- [ ] C\u00f3digo testado e funcionando
- [ ] Mensagens traduzidas para todos os 9 idiomas
- [ ] Documenta\u00e7\u00e3o atualizada (se necess\u00e1rio)
- [ ] Commits com mensagens descritivas
- [ ] Nenhum erro de LSP ou Python
- [ ] Bot inicia sem erros
- [ ] Comandos sincronizam corretamente

---

## 🚀 Pr\u00f3ximas Features

Ideias de contribui\u00e7\u00e3o:

- [ ] Sistema de backup de saldos em banco de dados
- [ ] Dashboard web para visualiza\u00e7\u00e3o de estat\u00edsticas
- [ ] Notifica\u00e7\u00f5es autom\u00e1ticas de CTAs
- [ ] Hist\u00f3rico de regears por membro
- [ ] Sistema de conquistas/emblemas
- [ ] An\u00e1lise de pre\u00e7os hist\u00f3ricos

---

## 📞 D\u00favidas?

- Abra uma [issue](https://github.com/jalinrabbeyalbion/V17/issues)
- Pergunte no Discord da guilda
- Entre em contato com os mantenedores

---

## 🙌 Reconhecimento

Todos os contribuidores ser\u00e3o listados na se\u00e7\u00e3o de contribuidores do README.

Obrigado por tornar este projeto melhor! ❤️
