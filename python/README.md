# recargos-y-actualizacion

Actualización (artículo 17-A del CFF, con el INPC) y recargos (artículo 21) de contribuciones pagadas tarde en México.
El INPC (julio de 2018 a octubre de 2026) y las tasas de la Ley de Ingresos (2021 a 2027) vienen como datos con su DOF.
Sólo la biblioteca estándar; Python 3.10 o posterior.

```python
from recargos_y_actualizacion import calcular, factor_de_actualizacion, tasa_de_recargos

calcular(10000, "2026-02-17", "2026-11-20")["a_pagar"]["total"]   # 12358
factor_de_actualizacion("147.026", "143.588")["factor"]           # '1.0239'
tasa_de_recargos(2026)["tasa_de_mora"]                            # '2.07'
```

```sh
recargos-y-actualizacion calcular 10000 2026-02-17 2026-11-20
python -m recargos_y_actualizacion inpc 2026-10
```

Si falta un INPC o una tasa, lo dice; no lo estima. Cálculo a mano paso a paso, fundamento y límites:
[github.com/Cumplida/recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion). Demostración:
[cumplida.github.io/recargos-y-actualizacion](https://cumplida.github.io/recargos-y-actualizacion/). Licencia MIT. Hecho
por [Cumplida](https://cumplida.com).
