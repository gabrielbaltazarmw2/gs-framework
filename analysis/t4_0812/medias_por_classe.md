# Médias de BD-rate por classe (principal_1F-C2: fcgs × vpcc)

Média aritmética dos BD-rates por sequência (porte do bdRateExtend), por classe, como o Summary do WG7N1646. Fonte: analysis/t4_0812/results.csv. Positivo: fcgs gasta mais bytes que vpcc na mesma qualidade.

| classe | RGB-PSNR | YUV-PSNR | YUV-SSIM | sequências |
|---|---|---|---|---|
| forward-facing | +63.86% (n=3) | +67.88% (n=3) | +64.14% (n=3) | bartender_semitracked breakfast_semitracked cinema_semitracked |
| object-centric | +24.02% (n=3) | +26.29% (n=3) | +7.26% (n=3) | flowerdance gymnast manwithfruit_tracked |

Fora das médias, pelos critérios de 07/12 (curva não monotônica ou sem faixa comum) ou por versões misturadas: corsair RGB-PSNR (SEM_SOBREPOSICAO); corsair YUV-PSNR (SEM_SOBREPOSICAO); corsair YUV-SSIM (SEM_SOBREPOSICAO). Qualquer outra exclusão exige revisão declarada.

Sensibilidade sem corsair: não há linha separada, porque corsair já está fora das médias (sem faixa comum de qualidade, critério de 07/12). Causa provável: teto de qualidade do FCGS por quantização da caixa da geometria (achado da T8).

Entram na média com AVISO de pouca sobreposição: breakfast_semitracked:RGB-PSNR flowerdance:RGB-PSNR flowerdance:YUV-PSNR flowerdance:YUV-SSIM gymnast:YUV-SSIM.
