# LastState — posicionamento e árvore de SKUs

**Decisão 2026-11-30 (aprovada nesta execução).** Esta é a fonte autoritativa da
árvore comercial. Substitui a frase antiga em `protocol/FREEZE.md` que dizia que
Relay/Trace são "referência, não SKUs".

## One-liner

> Caixa-preta verificável e vendor-neutral para frotas embarcadas — do HardFault
> à linha de código, offline ou na nuvem.

## ICP

Frotas reguladas e/ou offline: drones/BVLOS, energia, industrial, médico.
Comprador: líder de firmware ou de confiabilidade que precisa de **evidência
verificável** e não pode depender de um vendor único.

## Árvore de SKUs

| SKU | Modelo | Papel | Licença |
|-----|--------|-------|---------|
| **Latch** | open funnel, gratuito para sempre | runtime de captura no dispositivo | Apache-2.0 |
| **Relay** | open funnel, gratuito para sempre | gateway / spool durável | Apache-2.0 |
| **LEP** | padrão aberto | contrato de fio entre device, gateway e cloud | especificação aberta |
| **CLI** | open funnel, gratuito para sempre | ferramenta de developers | Apache-2.0 |
| **Simulator** | open funnel, gratuito para sempre | avaliação sem hardware | Apache-2.0 |
| **Trace Cloud** | **produto de receita** | backend gerenciado, multitenant, SSO, retenção | managed (contrato) |
| **Trace EE self-host** | **licença comercial paga** | mesmas features enterprise, on-prem | licença comercial (evita AGPL) |
| **Serviços** | receita inicial | bring-up, HIL, redteam, pilotos | rate card por engagement |

**Consequências explícitas:**

- LEP é **moat de ecossistema**, não SKU. Não se cobra pelo protocolo.
- Relay e Trace **são produto**, não apenas implementação de referência.
- O funnel aberto (Latch/Relay/LEP/CLI/Simulator) é gratuito **para sempre**:
  é o compromisso público contra rug-pull (ver risco M3).
- CE (AGPL) permanece auto-hospedável; features enterprise (SSO/SAML/OIDC,
  audit log, retenção, multitenancy, quotas) são o limite pago — ver
  `O5` no ledger interno para o gate de licença.
- Serviços entram cedo porque não exigem produto 1.0 nem escala.

## Preço (âncora)

- Device: **$0.10–0.25 por dispositivo/mês** (ancorado no mercado de
  observability de firmware).
- Free tier: funnel aberto, sem quota de ingresso no CE local.
- Trace EE: por contrato.
- Serviços: rate card público.

**Vantagem de unit economics a quantificar:** o envelope LEP é compacto, então
o custo de storage/ingest por falha é menor que um coredump pesado. Publicar o
número assim que houver medição real (não estimativa).

## Mensagem de confiança

Não competir em "observability genérico" (Nordic/Memfault). Competir em
**neutralidade + evidência verificável**: protocolo aberto, self-host, export,
escrow e LTS. Isso também responde ao risco de vendor-viability (ex.: IoT Core).

---

_Nota: `laststate/README.md` tinha alterações locais não commitadas no momento
desta decisão; a propagação completa do texto para esse arquivo fica pendente
até que o WIP seja commitado. Os demais docs já foram atualizados._
