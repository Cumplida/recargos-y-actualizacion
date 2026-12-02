# recargos-y-actualizacion

Actualización (artículo 17-A del CFF, con el INPC) y recargos (artículo 21) de contribuciones pagadas tarde en México.
El INPC (julio de 2018 a octubre de 2026) y las tasas de la Ley de Ingresos (2021 a 2027) vienen como datos con su DOF.
Sin dependencias; ESM con tipos de TypeScript; Node 18 o posterior y navegadores.

```js
import { calcular, factorDeActualizacion, tasaDeRecargos } from 'recargos-y-actualizacion';

calcular({ monto: 10000, fechaLimite: '2026-02-17', fechaDePago: '2026-11-20' }).aPagar.total; // 12358
factorDeActualizacion('147.026', '143.588').factor;                                         // '1.0239'
tasaDeRecargos(2026).tasaDeMora;                                                             // '2.07'
```

```sh
npx recargos-y-actualizacion calcular 10000 2026-02-17 2026-11-20
```

Si falta un INPC o una tasa, lo dice; no lo estima. Cálculo a mano paso a paso, fundamento y límites:
[github.com/Cumplida/recargos-y-actualizacion](https://github.com/Cumplida/recargos-y-actualizacion). Demostración:
[cumplida.github.io/recargos-y-actualizacion](https://cumplida.github.io/recargos-y-actualizacion/). Licencia MIT. Hecho
por [Cumplida](https://cumplida.com).
