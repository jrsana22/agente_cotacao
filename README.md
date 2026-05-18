# Agente Cotação APVS

Sub-workflow n8n para geração automática de cotações APVS via WhatsApp.

## Estrutura

```
agente_cotacao/
├── proxy/
│   ├── apvs_proxy.py        # Proxy Python (roda no VPS porta 9876)
│   └── apvs-proxy.service   # Systemd service para o proxy
└── workflow/
    └── apvs_cotacao.json    # Workflow n8n (exportar do n8n e salvar aqui)
```

## Proxy

O proxy é necessário porque o n8n rejeita o header `Authorization` ao chamar a API da APVS.
Ele roda no VPS na porta 9876 e repassa as chamadas usando `curl`.

### Instalação no VPS

```bash
cp apvs_proxy.py /tmp/apvs_proxy.py
cp apvs-proxy.service /etc/systemd/system/apvs-proxy.service
systemctl daemon-reload
systemctl enable apvs-proxy
systemctl start apvs-proxy
```

### Rotas do proxy

| Rota | Destino APVS |
|------|-------------|
| POST `/` | `proposals/init` |
| GET `/fipe/{placa}` | `tscorp/fipe-for-plate/{placa}` |
| POST `/step1/{code}` | `proposals/step1/{code}/code-fipe` |
| GET/POST `/api/{path}` | qualquer endpoint APVS |

## Workflow n8n

- **Webhook:** `https://webhook.dev.solucoesdeia.com/webhook/apvs-cotacao`
- **Parâmetros:** `placa`, `nome`, `estado`, `cidade`, `blindado`, `importado`, `uso`, `telefone`

### Fluxo
1. Recebe dados do agente principal
2. Envia "Prontinho!" imediatamente ao lead
3. Login APVS → Init Proposal → Consulta FIPE → Steps 1/2/3
4. Gera link de cotação → PDF via api2pdf
5. Envia link + PDF + follow-up via UAZapi
6. Notifica humano responsável

## Pendências
- [ ] Multi-tenant: substituir Credenciais fixas por query Supabase com tenant_id
- [ ] Salvar detalhes da cotação no CRM ao final
- [ ] Mover para servidor separado do servidor principal
