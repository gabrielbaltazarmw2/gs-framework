# T4: análise RD

Pontos lidos: 63. Curvas (série × cena × frame): 17.

## Séries

| série | papel | pontos | cenas | observação |
|---|---|---|---|---|
| fcgs | tested | 25 | bartender_semitracked, breakdance_untracked, breakfast_semitracked, flowerdance, manwithfruit_tracked |  |
| fcgs_colab | excluded | 5 | breakdance_untracked | série do Colab, só para o apêndice de reprodutibilidade |
| fcgs_t12_mpeg153 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| fcgs_t12_mpeg155 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| fcgs_t12_mpeg156 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm | reference | 4 | breakdance_untracked |  |
| gscs_hm_t12_mpeg153 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm_t12_mpeg155 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm_t12_mpeg156 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| vpcc | reference | 20 | bartender_semitracked, breakfast_semitracked, flowerdance, manwithfruit_tracked |  |

## Coerência

- AVISO fcgs_colab: fonte da taxa reported_summary (esperado só measured_bitstream)
- AVISO fcgs_t12_mpeg153: 2 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)
- AVISO fcgs_t12_mpeg155: 2 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)
- AVISO fcgs_t12_mpeg156: 2 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)
- AVISO gscs_hm_t12_mpeg153: 1 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)
- AVISO gscs_hm_t12_mpeg155: 1 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)
- AVISO gscs_hm_t12_mpeg156: 1 ponto(s) sem metric_threads (avaliados antes de 70a0bfa?)

## Monotonicidade de todas as curvas

Exige PSNR estritamente crescente com a taxa. Vale também para cenas e séries fora da análise.

| série | cena | frame | pontos | métrica | estado |
|---|---|---|---|---|---|
| fcgs | bartender_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | bartender_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | bartender_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | breakdance_untracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | breakdance_untracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | breakdance_untracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | breakfast_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | breakfast_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | breakfast_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | manwithfruit_tracked | frame_0081 | 5 | RGB-PSNR | monotônica |
| fcgs | manwithfruit_tracked | frame_0081 | 5 | YUV-PSNR | monotônica |
| fcgs | manwithfruit_tracked | frame_0081 | 5 | YUV-SSIM | monotônica |
| fcgs_colab | breakdance_untracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs_colab | breakdance_untracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs_colab | breakdance_untracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs_t12_mpeg153 | breakdance_untracked | frame_0000 | 2 | RGB-PSNR | monotônica |
| fcgs_t12_mpeg153 | breakdance_untracked | frame_0000 | 2 | YUV-PSNR | monotônica |
| fcgs_t12_mpeg153 | breakdance_untracked | frame_0000 | 2 | YUV-SSIM | monotônica |
| fcgs_t12_mpeg155 | breakdance_untracked | frame_0000 | 2 | RGB-PSNR | monotônica |
| fcgs_t12_mpeg155 | breakdance_untracked | frame_0000 | 2 | YUV-PSNR | monotônica |
| fcgs_t12_mpeg155 | breakdance_untracked | frame_0000 | 2 | YUV-SSIM | monotônica |
| fcgs_t12_mpeg156 | breakdance_untracked | frame_0000 | 2 | RGB-PSNR | monotônica |
| fcgs_t12_mpeg156 | breakdance_untracked | frame_0000 | 2 | YUV-PSNR | monotônica |
| fcgs_t12_mpeg156 | breakdance_untracked | frame_0000 | 2 | YUV-SSIM | monotônica |
| gscs_hm | breakdance_untracked | frame_0000 | 4 | RGB-PSNR | monotônica |
| gscs_hm | breakdance_untracked | frame_0000 | 4 | YUV-PSNR | monotônica |
| gscs_hm | breakdance_untracked | frame_0000 | 4 | YUV-SSIM | monotônica |
| gscs_hm_t12_mpeg153 | breakdance_untracked | frame_0000 | 1 | RGB-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg153 | breakdance_untracked | frame_0000 | 1 | YUV-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg153 | breakdance_untracked | frame_0000 | 1 | YUV-SSIM | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg155 | breakdance_untracked | frame_0000 | 1 | RGB-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg155 | breakdance_untracked | frame_0000 | 1 | YUV-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg155 | breakdance_untracked | frame_0000 | 1 | YUV-SSIM | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg156 | breakdance_untracked | frame_0000 | 1 | RGB-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg156 | breakdance_untracked | frame_0000 | 1 | YUV-PSNR | NÃO MONOTÔNICA: menos de 2 pontos |
| gscs_hm_t12_mpeg156 | breakdance_untracked | frame_0000 | 1 | YUV-SSIM | NÃO MONOTÔNICA: menos de 2 pontos |
| vpcc | bartender_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | bartender_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | bartender_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | breakfast_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | breakfast_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | breakfast_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | manwithfruit_tracked | frame_0081 | 5 | RGB-PSNR | monotônica |
| vpcc | manwithfruit_tracked | frame_0081 | 5 | YUV-PSNR | monotônica |
| vpcc | manwithfruit_tracked | frame_0081 | 5 | YUV-SSIM | monotônica |

## Comparação principal_1F-C2: fcgs (testado) × vpcc (referência)

PRELIMINAR até a validação no Excel com macros (decisão de 27/11).

**Coerência nas cenas comparadas** (uma configuração por série, D5; uma versão da métrica):

- fcgs.method_version: 31e59a46f7e51505b46a7bbe6e53268ee3155fbf ✓
- fcgs.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- fcgs.rate_source: measured_bitstream ✓
- fcgs.chunk_div: 4 ✓
- fcgs.mem_sched: 2 ✓
- fcgs.sync_shapes: 1 ✓
- fcgs.determ: 1 ✓
- fcgs.n_rate_files (informativo): 38 a 430 arquivo(s) somados por ponto
- vpcc.method_version: f891c019fea86e46bed367532248eb25e2c49503 ✓
- vpcc.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- vpcc.rate_source: measured_bitstream ✓
- vpcc.condition: 1F-C2 (WG 7 N1646, D4) ✓
- vpcc.profile: HM Main 10 (HM-18.0) ✓
- vpcc.n_rate_files (informativo): 1 arquivo(s) somados por ponto

Cenas só em uma das séries (fora): breakdance_untracked/frame_0000

| cena | métrica | estado | BD-rate (template) | BD-rate (scipy) | faixa ref | faixa testado | faixa comum | pontos na faixa ref/test | fração da faixa ref/test | observações |
|---|---|---|---|---|---|---|---|---|---|---|
| bartender_semitracked | RGB-PSNR | OK | +72.7999% | +72.7999% | 35.104–45.808 | 39.393–48.688 | 39.393–45.808 | 3/5 · 3/5 | 60% · 69% |  |
| bartender_semitracked | YUV-PSNR | OK | +76.0813% | +76.0813% | 39.233–50.140 | 43.382–52.234 | 43.382–50.140 | 3/5 · 4/5 | 62% · 76% |  |
| bartender_semitracked | YUV-SSIM | OK | +70.6885% | +70.6885% | 0.98002–0.99697 | 0.99044–0.99773 | 0.99044–0.99697 | 3/5 · 4/5 | 39% · 90% |  |
| breakfast_semitracked | RGB-PSNR | POUCA_SOBREPOSICAO | +43.0299% | +43.0299% | 32.963–42.262 | 38.481–46.225 | 38.481–42.262 | 3/5 · 2/5 | 41% · 49% |  |
| breakfast_semitracked | YUV-PSNR | OK | +48.3874% | +48.3874% | 37.457–46.742 | 42.418–50.355 | 42.418–46.742 | 3/5 · 3/5 | 47% · 54% |  |
| breakfast_semitracked | YUV-SSIM | OK | +44.8988% | +44.8988% | 0.97675–0.99577 | 0.99100–0.99756 | 0.99100–0.99577 | 3/5 · 3/5 | 25% · 73% |  |
| flowerdance | RGB-PSNR | POUCA_SOBREPOSICAO | +14.0554% | +14.0554% | 36.875–42.822 | 38.832–52.971 | 38.832–42.822 | 4/5 · 2/5 | 67% · 28% |  |
| flowerdance | YUV-PSNR | POUCA_SOBREPOSICAO | +17.2183% | +17.2183% | 40.667–46.774 | 42.350–56.505 | 42.350–46.774 | 4/5 · 2/5 | 72% · 31% |  |
| flowerdance | YUV-SSIM | POUCA_SOBREPOSICAO | -7.5613% | -7.5613% | 0.99069–0.99697 | 0.99494–0.99948 | 0.99494–0.99697 | 3/5 · 2/5 | 32% · 45% |  |
| manwithfruit_tracked | RGB-PSNR | OK | +33.0023% | +33.0023% | 46.014–54.301 | 46.234–55.509 | 46.234–54.301 | 4/5 · 4/5 | 97% · 87% |  |
| manwithfruit_tracked | YUV-PSNR | OK | +38.4349% | +38.4349% | 50.280–58.736 | 49.342–59.112 | 50.280–58.736 | 5/5 · 3/5 | 100% · 87% |  |
| manwithfruit_tracked | YUV-SSIM | OK | +24.9143% | +24.9143% | 0.99882–0.99962 | 0.99910–0.99967 | 0.99910–0.99962 | 4/5 · 4/5 | 64% · 92% |  |

**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):

| sequência | BD RGB-PSNR | BD YUV-PSNR | BD YUV-SSIM | estado | RGB-PSNR ref · testado · comum (pts) | YUV-PSNR ref · testado · comum (pts) | YUV-SSIM ref · testado · comum (pts) |
|---|---|---|---|---|---|---|---|
| bartender_semitracked | +72.7999% | +76.0813% | +70.6885% | OK | 35.104–45.808 · 39.393–48.688 · 39.393–45.808 (3/3 pts) | 39.233–50.140 · 43.382–52.234 · 43.382–50.140 (3/4 pts) | 0.98002–0.99697 · 0.99044–0.99773 · 0.99044–0.99697 (3/4 pts) |
| breakfast_semitracked | +43.0299% | +48.3874% | +44.8988% | OK, POUCA_SOBREPOSICAO | 32.963–42.262 · 38.481–46.225 · 38.481–42.262 (3/2 pts) | 37.457–46.742 · 42.418–50.355 · 42.418–46.742 (3/3 pts) | 0.97675–0.99577 · 0.99100–0.99756 · 0.99100–0.99577 (3/3 pts) |
| flowerdance | +14.0554% | +17.2183% | -7.5613% | POUCA_SOBREPOSICAO | 36.875–42.822 · 38.832–52.971 · 38.832–42.822 (4/2 pts) | 40.667–46.774 · 42.350–56.505 · 42.350–46.774 (4/2 pts) | 0.99069–0.99697 · 0.99494–0.99948 · 0.99494–0.99697 (3/2 pts) |
| manwithfruit_tracked | +33.0023% | +38.4349% | +24.9143% | OK | 46.014–54.301 · 46.234–55.509 · 46.234–54.301 (4/4 pts) | 50.280–58.736 · 49.342–59.112 · 50.280–58.736 (5/3 pts) | 0.99882–0.99962 · 0.99910–0.99967 · 0.99910–0.99962 (4/4 pts) |

**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):

- RGB-PSNR: média válida +40.7219% sobre 4 cena(s) (com AVISO de pouca sobreposição: breakfast_semitracked, flowerdance); como o template daria (sem versões misturadas) +40.7219% sobre 4 cena(s)
- YUV-PSNR: média válida +45.0305% sobre 4 cena(s) (com AVISO de pouca sobreposição: flowerdance); como o template daria (sem versões misturadas) +45.0305% sobre 4 cena(s)
- YUV-SSIM: média válida +33.2351% sobre 4 cena(s) (com AVISO de pouca sobreposição: flowerdance); como o template daria (sem versões misturadas) +33.2351% sobre 4 cena(s)

## Comparação teste_pipeline: fcgs (testado) × gscs_hm (referência)

valida o pipeline; não é resultado da tese.

**Coerência nas cenas comparadas** (uma configuração por série, D5; uma versão da métrica):

- fcgs.method_version: 31e59a46f7e51505b46a7bbe6e53268ee3155fbf ✓
- fcgs.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- fcgs.rate_source: measured_bitstream ✓
- fcgs.chunk_div: 4 ✓
- fcgs.mem_sched: 2 ✓
- fcgs.sync_shapes: 1 ✓
- fcgs.determ: 1 ✓
- fcgs.n_rate_files (informativo): 172 a 228 arquivo(s) somados por ponto
- gscs_hm.method_version: gscodec_studio 12a0bcce ✓
- gscs_hm.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- gscs_hm.rate_source: measured_bitstream ✓
- gscs_hm.n_rate_files (informativo): 23 arquivo(s) somados por ponto

Cenas só em uma das séries (fora): bartender_semitracked/frame_0000, breakfast_semitracked/frame_0000, flowerdance/frame_0000, manwithfruit_tracked/frame_0081

| cena | métrica | estado | BD-rate (template) | BD-rate (scipy) | faixa ref | faixa testado | faixa comum | pontos na faixa ref/test | fração da faixa ref/test | observações |
|---|---|---|---|---|---|---|---|---|---|---|
| breakdance_untracked | RGB-PSNR | OK | -17.6700% | -17.6700% | 28.515–41.872 | 33.755–42.506 | 33.755–41.872 | 3/4 · 4/5 | 61% · 93% |  |
| breakdance_untracked | YUV-PSNR | OK | -18.8880% | -18.8880% | 32.984–46.112 | 38.080–46.843 | 38.080–46.112 | 3/4 · 4/5 | 61% · 92% |  |
| breakdance_untracked | YUV-SSIM | OK | -20.0535% | -20.0535% | 0.95615–0.99523 | 0.97912–0.99606 | 0.97912–0.99523 | 3/4 · 4/5 | 41% · 95% |  |

**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):

| sequência | BD RGB-PSNR | BD YUV-PSNR | BD YUV-SSIM | estado | RGB-PSNR ref · testado · comum (pts) | YUV-PSNR ref · testado · comum (pts) | YUV-SSIM ref · testado · comum (pts) |
|---|---|---|---|---|---|---|---|
| breakdance_untracked | -17.6700% | -18.8880% | -20.0535% | OK | 28.515–41.872 · 33.755–42.506 · 33.755–41.872 (3/4 pts) | 32.984–46.112 · 38.080–46.843 · 38.080–46.112 (3/4 pts) | 0.95615–0.99523 · 0.97912–0.99606 · 0.97912–0.99523 (3/4 pts) |

**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):

- RGB-PSNR: média válida -17.6700% sobre 1 cena(s); como o template daria (sem versões misturadas) -17.6700% sobre 1 cena(s)
- YUV-PSNR: média válida -18.8880% sobre 1 cena(s); como o template daria (sem versões misturadas) -18.8880% sobre 1 cena(s)
- YUV-SSIM: média válida -20.0535% sobre 1 cena(s); como o template daria (sem versões misturadas) -20.0535% sobre 1 cena(s)

