# T4: análise RD

Pontos lidos: 93. Curvas (série × cena × frame): 23.

## Séries

| série | papel | pontos | cenas | observação |
|---|---|---|---|---|
| fcgs | tested | 40 | bartender_semitracked, breakdance_untracked, breakfast_semitracked, cinema_semitracked, corsair, flowerdance, gymnast, manwithfruit_tracked |  |
| fcgs_colab | excluded | 5 | breakdance_untracked | série do Colab, só para o apêndice de reprodutibilidade |
| fcgs_t12_mpeg153 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| fcgs_t12_mpeg155 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| fcgs_t12_mpeg156 | excluded | 2 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm | reference | 4 | breakdance_untracked |  |
| gscs_hm_t12_mpeg153 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm_t12_mpeg155 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| gscs_hm_t12_mpeg156 | excluded | 1 | breakdance_untracked | registro do teste de versão da métrica (T12) |
| vpcc | reference | 35 | bartender_semitracked, breakfast_semitracked, cinema_semitracked, corsair, flowerdance, gymnast, manwithfruit_tracked |  |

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
| fcgs | cinema_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | cinema_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | cinema_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | corsair | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | corsair | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | corsair | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | RGB-PSNR | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | YUV-PSNR | monotônica |
| fcgs | flowerdance | frame_0000 | 5 | YUV-SSIM | monotônica |
| fcgs | gymnast | frame_0200 | 5 | RGB-PSNR | monotônica |
| fcgs | gymnast | frame_0200 | 5 | YUV-PSNR | monotônica |
| fcgs | gymnast | frame_0200 | 5 | YUV-SSIM | monotônica |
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
| vpcc | cinema_semitracked | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | cinema_semitracked | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | cinema_semitracked | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | corsair | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | corsair | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | corsair | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | RGB-PSNR | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | YUV-PSNR | monotônica |
| vpcc | flowerdance | frame_0000 | 5 | YUV-SSIM | monotônica |
| vpcc | gymnast | frame_0200 | 5 | RGB-PSNR | monotônica |
| vpcc | gymnast | frame_0200 | 5 | YUV-PSNR | monotônica |
| vpcc | gymnast | frame_0200 | 5 | YUV-SSIM | monotônica |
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
- fcgs.n_rate_files (informativo): 38 a 458 arquivo(s) somados por ponto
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
| cinema_semitracked | RGB-PSNR | OK | +75.7421% | +75.7421% | 34.503–45.819 | 39.405–48.635 | 39.405–45.819 | 3/5 · 3/5 | 57% · 69% |  |
| cinema_semitracked | YUV-PSNR | OK | +79.1772% | +79.1772% | 38.655–50.085 | 43.219–52.183 | 43.219–50.085 | 3/5 · 4/5 | 60% · 77% |  |
| cinema_semitracked | YUV-SSIM | OK | +76.8259% | +76.8259% | 0.98138–0.99722 | 0.99142–0.99792 | 0.99142–0.99722 | 3/5 · 4/5 | 37% · 89% |  |
| corsair | RGB-PSNR | SEM_SOBREPOSICAO |  |  | 31.995–42.031 | 30.397–31.203 |  |  |  | não calculável: sem faixa comum de qualidade |
| corsair | YUV-PSNR | SEM_SOBREPOSICAO |  |  | 36.251–46.467 | 35.044–35.902 |  |  |  | não calculável: sem faixa comum de qualidade |
| corsair | YUV-SSIM | SEM_SOBREPOSICAO |  |  | 0.98008–0.99574 | 0.95662–0.96193 |  |  |  | não calculável: sem faixa comum de qualidade |
| flowerdance | RGB-PSNR | POUCA_SOBREPOSICAO | +14.0554% | +14.0554% | 36.875–42.822 | 38.832–52.971 | 38.832–42.822 | 4/5 · 2/5 | 67% · 28% |  |
| flowerdance | YUV-PSNR | POUCA_SOBREPOSICAO | +17.2183% | +17.2183% | 40.667–46.774 | 42.350–56.505 | 42.350–46.774 | 4/5 · 2/5 | 72% · 31% |  |
| flowerdance | YUV-SSIM | POUCA_SOBREPOSICAO | -7.5613% | -7.5613% | 0.99069–0.99697 | 0.99494–0.99948 | 0.99494–0.99697 | 3/5 · 2/5 | 32% · 45% |  |
| gymnast | RGB-PSNR | OK | +25.0119% | +25.0119% | 40.033–46.752 | 41.087–53.881 | 41.087–46.752 | 4/5 · 3/5 | 84% · 44% |  |
| gymnast | YUV-PSNR | OK | +23.2076% | +23.2076% | 44.238–51.178 | 45.412–57.854 | 45.412–51.178 | 4/5 · 3/5 | 83% · 46% |  |
| gymnast | YUV-SSIM | POUCA_SOBREPOSICAO | +4.4182% | +4.4182% | 0.99410–0.99793 | 0.99609–0.99945 | 0.99609–0.99793 | 4/5 · 2/5 | 48% · 55% |  |
| manwithfruit_tracked | RGB-PSNR | OK | +33.0023% | +33.0023% | 46.014–54.301 | 46.234–55.509 | 46.234–54.301 | 4/5 · 4/5 | 97% · 87% |  |
| manwithfruit_tracked | YUV-PSNR | OK | +38.4349% | +38.4349% | 50.280–58.736 | 49.342–59.112 | 50.280–58.736 | 5/5 · 3/5 | 100% · 87% |  |
| manwithfruit_tracked | YUV-SSIM | OK | +24.9143% | +24.9143% | 0.99882–0.99962 | 0.99910–0.99967 | 0.99910–0.99962 | 4/5 · 4/5 | 64% · 92% |  |

**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):

| sequência | BD RGB-PSNR | BD YUV-PSNR | BD YUV-SSIM | estado | RGB-PSNR ref · testado · comum (pts) | YUV-PSNR ref · testado · comum (pts) | YUV-SSIM ref · testado · comum (pts) |
|---|---|---|---|---|---|---|---|
| bartender_semitracked | +72.7999% | +76.0813% | +70.6885% | OK | 35.104–45.808 · 39.393–48.688 · 39.393–45.808 [largura 6.415] (3/3 pts) | 39.233–50.140 · 43.382–52.234 · 43.382–50.140 [largura 6.757] (3/4 pts) | 0.98002–0.99697 · 0.99044–0.99773 · 0.99044–0.99697 [largura 0.00653] (3/4 pts) |
| breakfast_semitracked | +43.0299% | +48.3874% | +44.8988% | OK, POUCA_SOBREPOSICAO | 32.963–42.262 · 38.481–46.225 · 38.481–42.262 [largura 3.781] (3/2 pts) | 37.457–46.742 · 42.418–50.355 · 42.418–46.742 [largura 4.324] (3/3 pts) | 0.97675–0.99577 · 0.99100–0.99756 · 0.99100–0.99577 [largura 0.00477] (3/3 pts) |
| cinema_semitracked | +75.7421% | +79.1772% | +76.8259% | OK | 34.503–45.819 · 39.405–48.635 · 39.405–45.819 [largura 6.414] (3/3 pts) | 38.655–50.085 · 43.219–52.183 · 43.219–50.085 [largura 6.866] (3/4 pts) | 0.98138–0.99722 · 0.99142–0.99792 · 0.99142–0.99722 [largura 0.00581] (3/4 pts) |
| corsair | — | — | — | SEM_SOBREPOSICAO | 31.995–42.031 · 30.397–31.203 ·  (–/– pts) | 36.251–46.467 · 35.044–35.902 ·  (–/– pts) | 0.98008–0.99574 · 0.95662–0.96193 ·  (–/– pts) |
| flowerdance | +14.0554% | +17.2183% | -7.5613% | POUCA_SOBREPOSICAO | 36.875–42.822 · 38.832–52.971 · 38.832–42.822 [largura 3.991] (4/2 pts) | 40.667–46.774 · 42.350–56.505 · 42.350–46.774 [largura 4.424] (4/2 pts) | 0.99069–0.99697 · 0.99494–0.99948 · 0.99494–0.99697 [largura 0.00203] (3/2 pts) |
| gymnast | +25.0119% | +23.2076% | +4.4182% | OK, POUCA_SOBREPOSICAO | 40.033–46.752 · 41.087–53.881 · 41.087–46.752 [largura 5.665] (4/3 pts) | 44.238–51.178 · 45.412–57.854 · 45.412–51.178 [largura 5.766] (4/3 pts) | 0.99410–0.99793 · 0.99609–0.99945 · 0.99609–0.99793 [largura 0.00184] (4/2 pts) |
| manwithfruit_tracked | +33.0023% | +38.4349% | +24.9143% | OK | 46.014–54.301 · 46.234–55.509 · 46.234–54.301 [largura 8.067] (4/4 pts) | 50.280–58.736 · 49.342–59.112 · 50.280–58.736 [largura 8.456] (5/3 pts) | 0.99882–0.99962 · 0.99910–0.99967 · 0.99910–0.99962 [largura 0.00052] (4/4 pts) |

**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):

- RGB-PSNR: média válida +43.9403% sobre 6 cena(s) (com AVISO de pouca sobreposição: breakfast_semitracked, flowerdance); como o template daria (sem versões misturadas) +43.9403% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)
- YUV-PSNR: média válida +47.0845% sobre 6 cena(s) (com AVISO de pouca sobreposição: flowerdance); como o template daria (sem versões misturadas) +47.0845% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)
- YUV-SSIM: média válida +35.6974% sobre 6 cena(s) (com AVISO de pouca sobreposição: flowerdance, gymnast); como o template daria (sem versões misturadas) +35.6974% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)

## Comparação teto_geometria: fcgs (testado) × vpcc (referência)

LIMITE CONTRAFACTUAL (regra do central de 08/12, 11:25): FCGS com R' = R_total − R_pos contra o V-PCC intacto; não é um codec.

**LIMITE CONTRAFACTUAL, não é um codec:** a taxa do testado é R' = R_total − R_pos em cada ponto (o stream de posição sai da conta); a referência fica intacta. Mesmo porte e mesmas regras de faixa comum.


**Coerência nas cenas comparadas** (uma configuração por série, D5; uma versão da métrica):

- fcgs.method_version: 31e59a46f7e51505b46a7bbe6e53268ee3155fbf ✓
- fcgs.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- fcgs.rate_source: measured_bitstream ✓
- fcgs.chunk_div: 4 ✓
- fcgs.mem_sched: 2 ✓
- fcgs.sync_shapes: 1 ✓
- fcgs.determ: 1 ✓
- fcgs.n_rate_files (informativo): 38 a 458 arquivo(s) somados por ponto
- vpcc.method_version: f891c019fea86e46bed367532248eb25e2c49503 ✓
- vpcc.tools_version: release_mpeg156 (metrics c58059e8, tools fc83aae3), gcc 15.2.0, cpu_only ✓
- vpcc.rate_source: measured_bitstream ✓
- vpcc.condition: 1F-C2 (WG 7 N1646, D4) ✓
- vpcc.profile: HM Main 10 (HM-18.0) ✓
- vpcc.n_rate_files (informativo): 1 arquivo(s) somados por ponto

Cenas só em uma das séries (fora): breakdance_untracked/frame_0000

| cena | métrica | estado | BD-rate (template) | BD-rate (scipy) | faixa ref | faixa testado | faixa comum | pontos na faixa ref/test | fração da faixa ref/test | observações |
|---|---|---|---|---|---|---|---|---|---|---|
| bartender_semitracked | RGB-PSNR | OK | +45.9279% | +45.9279% | 35.104–45.808 | 39.393–48.688 | 39.393–45.808 | 3/5 · 3/5 | 60% · 69% |  |
| bartender_semitracked | YUV-PSNR | OK | +49.5625% | +49.5625% | 39.233–50.140 | 43.382–52.234 | 43.382–50.140 | 3/5 · 4/5 | 62% · 76% |  |
| bartender_semitracked | YUV-SSIM | OK | +43.7402% | +43.7402% | 0.98002–0.99697 | 0.99044–0.99773 | 0.99044–0.99697 | 3/5 · 4/5 | 39% · 90% |  |
| breakfast_semitracked | RGB-PSNR | POUCA_SOBREPOSICAO | +23.4169% | +23.4169% | 32.963–42.262 | 38.481–46.225 | 38.481–42.262 | 3/5 · 2/5 | 41% · 49% |  |
| breakfast_semitracked | YUV-PSNR | OK | +28.2884% | +28.2884% | 37.457–46.742 | 42.418–50.355 | 42.418–46.742 | 3/5 · 3/5 | 47% · 54% |  |
| breakfast_semitracked | YUV-SSIM | OK | +25.2112% | +25.2112% | 0.97675–0.99577 | 0.99100–0.99756 | 0.99100–0.99577 | 3/5 · 3/5 | 25% · 73% |  |
| cinema_semitracked | RGB-PSNR | OK | +47.6996% | +47.6996% | 34.503–45.819 | 39.405–48.635 | 39.405–45.819 | 3/5 · 3/5 | 57% · 69% |  |
| cinema_semitracked | YUV-PSNR | OK | +51.2399% | +51.2399% | 38.655–50.085 | 43.219–52.183 | 43.219–50.085 | 3/5 · 4/5 | 60% · 77% |  |
| cinema_semitracked | YUV-SSIM | OK | +47.8871% | +47.8871% | 0.98138–0.99722 | 0.99142–0.99792 | 0.99142–0.99722 | 3/5 · 4/5 | 37% · 89% |  |
| corsair | RGB-PSNR | SEM_SOBREPOSICAO |  |  | 31.995–42.031 | 30.397–31.203 |  |  |  | não calculável: sem faixa comum de qualidade |
| corsair | YUV-PSNR | SEM_SOBREPOSICAO |  |  | 36.251–46.467 | 35.044–35.902 |  |  |  | não calculável: sem faixa comum de qualidade |
| corsair | YUV-SSIM | SEM_SOBREPOSICAO |  |  | 0.98008–0.99574 | 0.95662–0.96193 |  |  |  | não calculável: sem faixa comum de qualidade |
| flowerdance | RGB-PSNR | POUCA_SOBREPOSICAO | -7.6421% | -7.6421% | 36.875–42.822 | 38.832–52.971 | 38.832–42.822 | 4/5 · 2/5 | 67% · 28% |  |
| flowerdance | YUV-PSNR | POUCA_SOBREPOSICAO | -4.7664% | -4.7664% | 40.667–46.774 | 42.350–56.505 | 42.350–46.774 | 4/5 · 2/5 | 72% · 31% |  |
| flowerdance | YUV-SSIM | POUCA_SOBREPOSICAO | -25.5688% | -25.5688% | 0.99069–0.99697 | 0.99494–0.99948 | 0.99494–0.99697 | 3/5 · 2/5 | 32% · 45% |  |
| gymnast | RGB-PSNR | OK | -0.0887% | -0.0887% | 40.033–46.752 | 41.087–53.881 | 41.087–46.752 | 4/5 · 3/5 | 84% · 44% |  |
| gymnast | YUV-PSNR | OK | -1.3741% | -1.3741% | 44.238–51.178 | 45.412–57.854 | 45.412–51.178 | 4/5 · 3/5 | 83% · 46% |  |
| gymnast | YUV-SSIM | POUCA_SOBREPOSICAO | -17.5855% | -17.5855% | 0.99410–0.99793 | 0.99609–0.99945 | 0.99609–0.99793 | 4/5 · 2/5 | 48% · 55% |  |
| manwithfruit_tracked | RGB-PSNR | OK | +1.9481% | +1.9481% | 46.014–54.301 | 46.234–55.509 | 46.234–54.301 | 4/5 · 4/5 | 97% · 87% |  |
| manwithfruit_tracked | YUV-PSNR | OK | +7.5951% | +7.5951% | 50.280–58.736 | 49.342–59.112 | 50.280–58.736 | 5/5 · 3/5 | 100% · 87% |  |
| manwithfruit_tracked | YUV-SSIM | OK | -6.1245% | -6.1245% | 0.99882–0.99962 | 0.99910–0.99967 | 0.99910–0.99962 | 4/5 · 4/5 | 64% · 92% |  |

**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):

| sequência | BD RGB-PSNR | BD YUV-PSNR | BD YUV-SSIM | estado | RGB-PSNR ref · testado · comum (pts) | YUV-PSNR ref · testado · comum (pts) | YUV-SSIM ref · testado · comum (pts) |
|---|---|---|---|---|---|---|---|
| bartender_semitracked | +45.9279% | +49.5625% | +43.7402% | OK | 35.104–45.808 · 39.393–48.688 · 39.393–45.808 [largura 6.415] (3/3 pts) | 39.233–50.140 · 43.382–52.234 · 43.382–50.140 [largura 6.757] (3/4 pts) | 0.98002–0.99697 · 0.99044–0.99773 · 0.99044–0.99697 [largura 0.00653] (3/4 pts) |
| breakfast_semitracked | +23.4169% | +28.2884% | +25.2112% | OK, POUCA_SOBREPOSICAO | 32.963–42.262 · 38.481–46.225 · 38.481–42.262 [largura 3.781] (3/2 pts) | 37.457–46.742 · 42.418–50.355 · 42.418–46.742 [largura 4.324] (3/3 pts) | 0.97675–0.99577 · 0.99100–0.99756 · 0.99100–0.99577 [largura 0.00477] (3/3 pts) |
| cinema_semitracked | +47.6996% | +51.2399% | +47.8871% | OK | 34.503–45.819 · 39.405–48.635 · 39.405–45.819 [largura 6.414] (3/3 pts) | 38.655–50.085 · 43.219–52.183 · 43.219–50.085 [largura 6.866] (3/4 pts) | 0.98138–0.99722 · 0.99142–0.99792 · 0.99142–0.99722 [largura 0.00581] (3/4 pts) |
| corsair | — | — | — | SEM_SOBREPOSICAO | 31.995–42.031 · 30.397–31.203 ·  (–/– pts) | 36.251–46.467 · 35.044–35.902 ·  (–/– pts) | 0.98008–0.99574 · 0.95662–0.96193 ·  (–/– pts) |
| flowerdance | -7.6421% | -4.7664% | -25.5688% | POUCA_SOBREPOSICAO | 36.875–42.822 · 38.832–52.971 · 38.832–42.822 [largura 3.991] (4/2 pts) | 40.667–46.774 · 42.350–56.505 · 42.350–46.774 [largura 4.424] (4/2 pts) | 0.99069–0.99697 · 0.99494–0.99948 · 0.99494–0.99697 [largura 0.00203] (3/2 pts) |
| gymnast | -0.0887% | -1.3741% | -17.5855% | OK, POUCA_SOBREPOSICAO | 40.033–46.752 · 41.087–53.881 · 41.087–46.752 [largura 5.665] (4/3 pts) | 44.238–51.178 · 45.412–57.854 · 45.412–51.178 [largura 5.766] (4/3 pts) | 0.99410–0.99793 · 0.99609–0.99945 · 0.99609–0.99793 [largura 0.00184] (4/2 pts) |
| manwithfruit_tracked | +1.9481% | +7.5951% | -6.1245% | OK | 46.014–54.301 · 46.234–55.509 · 46.234–54.301 [largura 8.067] (4/4 pts) | 50.280–58.736 · 49.342–59.112 · 50.280–58.736 [largura 8.456] (5/3 pts) | 0.99882–0.99962 · 0.99910–0.99967 · 0.99910–0.99962 [largura 0.00052] (4/4 pts) |

**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):

- RGB-PSNR: média válida +18.5436% sobre 6 cena(s) (com AVISO de pouca sobreposição: breakfast_semitracked, flowerdance); como o template daria (sem versões misturadas) +18.5436% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)
- YUV-PSNR: média válida +21.7576% sobre 6 cena(s) (com AVISO de pouca sobreposição: flowerdance); como o template daria (sem versões misturadas) +21.7576% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)
- YUV-SSIM: média válida +11.2600% sobre 6 cena(s) (com AVISO de pouca sobreposição: flowerdance, gymnast); como o template daria (sem versões misturadas) +11.2600% sobre 6 cena(s); fora da média válida (critérios de 07/12 e versão única da métrica): corsair (SEM_SOBREPOSICAO)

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

Cenas só em uma das séries (fora): bartender_semitracked/frame_0000, breakfast_semitracked/frame_0000, cinema_semitracked/frame_0000, corsair/frame_0000, flowerdance/frame_0000, gymnast/frame_0200, manwithfruit_tracked/frame_0081

| cena | métrica | estado | BD-rate (template) | BD-rate (scipy) | faixa ref | faixa testado | faixa comum | pontos na faixa ref/test | fração da faixa ref/test | observações |
|---|---|---|---|---|---|---|---|---|---|---|
| breakdance_untracked | RGB-PSNR | OK | -17.6700% | -17.6700% | 28.515–41.872 | 33.755–42.506 | 33.755–41.872 | 3/4 · 4/5 | 61% · 93% |  |
| breakdance_untracked | YUV-PSNR | OK | -18.8880% | -18.8880% | 32.984–46.112 | 38.080–46.843 | 38.080–46.112 | 3/4 · 4/5 | 61% · 92% |  |
| breakdance_untracked | YUV-SSIM | OK | -20.0535% | -20.0535% | 0.95615–0.99523 | 0.97912–0.99606 | 0.97912–0.99523 | 3/4 · 4/5 | 41% · 95% |  |

**Resumo: sequência × BD-rate** (porte do template; faixas = mínimo–máximo de cada curva, PSNR em dB e SSIM sem unidade; pts = pontos ref/testado dentro da faixa comum):

| sequência | BD RGB-PSNR | BD YUV-PSNR | BD YUV-SSIM | estado | RGB-PSNR ref · testado · comum (pts) | YUV-PSNR ref · testado · comum (pts) | YUV-SSIM ref · testado · comum (pts) |
|---|---|---|---|---|---|---|---|
| breakdance_untracked | -17.6700% | -18.8880% | -20.0535% | OK | 28.515–41.872 · 33.755–42.506 · 33.755–41.872 [largura 8.117] (3/4 pts) | 32.984–46.112 · 38.080–46.843 · 38.080–46.112 [largura 8.032] (3/4 pts) | 0.95615–0.99523 · 0.97912–0.99606 · 0.97912–0.99523 [largura 0.01611] (3/4 pts) |

**Médias entre cenas** (média aritmética, como o Summary; cenas excluídas fora):

- RGB-PSNR: média válida -17.6700% sobre 1 cena(s); como o template daria (sem versões misturadas) -17.6700% sobre 1 cena(s); nenhuma sequência fora da média
- YUV-PSNR: média válida -18.8880% sobre 1 cena(s); como o template daria (sem versões misturadas) -18.8880% sobre 1 cena(s); nenhuma sequência fora da média
- YUV-SSIM: média válida -20.0535% sobre 1 cena(s); como o template daria (sem versões misturadas) -20.0535% sobre 1 cena(s); nenhuma sequência fora da média

## Taxa de posição (R_pos) e de atributos (R_attr = R_total − R_pos)

R_pos = soma dos streams de posição do ponto (no FCGS, os xyz_gpcc.bin, um por passo); o cabeçalho de 3 B fica em R_attr. Fonte: --pos-csv (CSV da T8, com R_total conferido contra o rate_bytes do results.csv) ou a medida do collect.py (soma de bitstream/ conferida com o metrics.json).

| série | sequência | passos (arquivos de posição) | R_pos (B) | igual nos λ? | R_pos/R_total em 1e-4 | R_pos/R_total em 16e-4 | soma conferida |
|---|---|---|---|---|---|---|---|
| fcgs | bartender_semitracked | 1 | 1987373 | sim ✓ | 10.01% | 19.65% | ✓ |
| fcgs | breakdance_untracked | 1 | 1141290 | sim ✓ | 7.91% | 14.95% | ✓ |
| fcgs | breakfast_semitracked | 1 | 1075985 | sim ✓ | 8.45% | 16.03% | ✓ |
| fcgs | cinema_semitracked | 1 | 1744624 | sim ✓ | 10.47% | 20.18% | ✓ |
| fcgs | corsair | 1 | 856042 | sim ✓ | 2.71% | 5.40% | ✓ |
| fcgs | flowerdance | 1 | 366237 | sim ✓ | 10.56% | 22.02% | ✓ |
| fcgs | gymnast | 1 | 359773 | sim ✓ | 11.78% | 24.85% | ✓ |
| fcgs | manwithfruit_tracked | 1 | 146743 | sim ✓ | 16.58% | 28.57% | ✓ |
| fcgs_t12_mpeg153 | breakdance_untracked | 1 | 1141290 | sim ✓ | 7.91% | 14.96% | ✓ |
| fcgs_t12_mpeg155 | breakdance_untracked | 1 | 1141290 | sim ✓ | 7.91% | 14.96% | ✓ |
| fcgs_t12_mpeg156 | breakdance_untracked | 1 | 1141290 | sim ✓ | 7.91% | 14.96% | ✓ |

## BD-rate real (principal_1F-C2) × teto da geometria (teto_geometria)

Teto = limite contrafactual (FCGS sem o stream de posição contra o V-PCC intacto), não um codec. Ele mede só o custo de TAXA da posição. Leitura: teto negativo → o custo de taxa da posição explica a perda; teto positivo → o custo de taxa da posição não a explica. A perda por DISTORÇÃO da geometria (por exemplo, o teto de qualidade por quantização da caixa visto na corsair, T8) não aparece no teto: teto positivo não quer dizer que a geometria não explica a perda. ⇄ = o sinal muda do real para o teto.

| sequência | classe | RGB-PSNR real → teto | YUV-PSNR real → teto | YUV-SSIM real → teto | faixa comum RGB-PSNR: largura (pts V-PCC/FCGS) |
|---|---|---|---|---|---|
| bartender_semitracked | forward_facing | +72.7999% → +45.9279% | +76.0813% → +49.5625% | +70.6885% → +43.7402% | 6.415 dB (3/3) |
| breakfast_semitracked | forward_facing | +43.0299% → +23.4169% | +48.3874% → +28.2884% | +44.8988% → +25.2112% | 3.781 dB (3/2) |
| cinema_semitracked | forward_facing | +75.7421% → +47.6996% | +79.1772% → +51.2399% | +76.8259% → +47.8871% | 6.414 dB (3/3) |
| corsair | object_centric | SEM_SOBREPOSICAO → SEM_SOBREPOSICAO | SEM_SOBREPOSICAO → SEM_SOBREPOSICAO | SEM_SOBREPOSICAO → SEM_SOBREPOSICAO | sem faixa comum |
| flowerdance | object_centric | +14.0554% → -7.6421% ⇄ | +17.2183% → -4.7664% ⇄ | -7.5613% → -25.5688% | 3.991 dB (4/2) |
| gymnast | object_centric | +25.0119% → -0.0887% ⇄ | +23.2076% → -1.3741% ⇄ | +4.4182% → -17.5855% ⇄ | 5.665 dB (4/3) |
| manwithfruit_tracked | object_centric | +33.0023% → +1.9481% | +38.4349% → +7.5951% | +24.9143% → -6.1245% ⇄ | 8.067 dB (4/4) |

**Médias por classe** (média aritmética, como o Summary; só sequências com os dois valores). Fora da média, pelos critérios de 07/12 (curva não monotônica ou sem faixa comum) ou por versões misturadas: corsair (psnr_rgb_avg: real SEM_SOBREPOSICAO, teto SEM_SOBREPOSICAO); corsair (psnr_yuv_avg: real SEM_SOBREPOSICAO, teto SEM_SOBREPOSICAO); corsair (ssim_avg: real SEM_SOBREPOSICAO, teto SEM_SOBREPOSICAO). Qualquer outra exclusão exige revisão declarada.

| classe | RGB-PSNR real → teto | YUV-PSNR real → teto | YUV-SSIM real → teto |
|---|---|---|---|
| forward_facing | +63.86% → +39.01% (n=3) | +67.88% → +43.03% (n=3) | +64.14% → +38.95% (n=3) |
| object_centric | +24.02% → -1.93% (n=3) ⇄ | +26.29% → +0.48% (n=3) | +7.26% → -16.43% (n=3) ⇄ |

Sensibilidade sem corsair: não há linha separada, porque corsair já está fora de todas as médias (sem faixa comum de qualidade, critério de 07/12). Causa provável: teto de qualidade do FCGS por quantização da caixa da geometria (achado da T8).

