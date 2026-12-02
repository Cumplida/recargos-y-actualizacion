<!-- cumplida:cabecera -->
<p align="center">
  <a href="https://cumplida.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/marca/logo-oscuro.svg">
      <img src=".github/marca/logo-claro.svg" alt="Cumplida" width="176">
    </picture>
  </a>
</p>

<h1 align="center">recargos-y-actualizacion</h1>

<p align="center">Calcula la actualización y los recargos de una contribución (CFF 17-A y 21) con el INPC y las tasas oficiales. JavaScript y Python.</p>

<p align="center">
  <a href="https://github.com/Cumplida/recargos-y-actualizacion/actions/workflows/ci.yml"><img alt="Pruebas" src="https://img.shields.io/github/actions/workflow/status/Cumplida/recargos-y-actualizacion/ci.yml?branch=main&label=pruebas&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
  <a href="https://github.com/Cumplida/recargos-y-actualizacion/blob/main/LICENSE"><img alt="Licencia" src="https://img.shields.io/badge/licencia-MIT-1a2b4a?style=flat-square&labelColor=67645c"></a>
  <a href="https://github.com/Cumplida/recargos-y-actualizacion/blob/main/CHANGELOG.md"><img alt="Versión" src="https://img.shields.io/github/package-json/v/Cumplida/recargos-y-actualizacion?filename=js%2Fpackage.json&label=versi%C3%B3n&style=flat-square&labelColor=67645c&color=1a2b4a"></a>
</p>

<p align="center">
  <a href="https://cumplida.github.io/recargos-y-actualizacion/">Demostración en línea</a> ·
  <a href="#fundamento-legal">Fundamento legal</a> ·
  <a href="#cómo-citar">Cómo citar</a>
</p>
<!-- /cumplida:cabecera -->

## Para qué sirve y para quién

Calcula la actualización (artículo 17-A del Código Fiscal de la Federación, con el INPC) y los recargos (artículo 21)
de una contribución que se paga después de su fecha límite, con el INPC y las tasas de la Ley de Ingresos como datos con
su publicación en el DOF. Para el contador que presenta una declaración extemporánea o complementaria y para quien
programa un sistema que lo hace.

## Uso en cinco líneas

```js
import { calcular } from 'recargos-y-actualizacion';
const r = calcular({ monto: 10000, fechaLimite: '2026-02-17', fechaDePago: '2026-11-20' });
r.factor;        // '1.0239'
r.recargos;      // 2119.47
r.aPagar;        // { contribucion: 10000, actualizacion: 239, recargos: 2119, total: 12358 }
```

### Instalación

Los paquetes todavía no se publican en npm ni en PyPI. Mientras tanto se instalan desde este repositorio:

```sh
git clone https://github.com/Cumplida/recargos-y-actualizacion.git && npm install ./recargos-y-actualizacion/js   # JavaScript
pip install "git+https://github.com/Cumplida/recargos-y-actualizacion.git#subdirectory=python"                    # Python
```

JavaScript corre en Node 18 o posterior y en el navegador, sin dependencias. Python (3.10 o posterior) usa sólo la
biblioteca estándar.

### Python

```python
from recargos_y_actualizacion import calcular

calcular(10000, "2026-02-17", "2026-11-20")["a_pagar"]["total"]   # 12358
```

### Línea de comandos

```sh
npx recargos-y-actualizacion calcular 10000 2026-02-17 2026-11-20
python -m recargos_y_actualizacion inpc 2026-10        # el INPC y su nota del DOF
npx recargos-y-actualizacion tasa 2026                  # prórroga 1.38 %, mora 2.07 %
```

Cada resultado trae el INPC usado con su DOF, la tasa de cada año con su ley, el detalle mes por mes y los `avisos`
(INPC aún no publicado, tope de cinco años, factor menor a 1). Si falta un dato, lo dice: no lo estima. Puede pasar un
INPC o una tasa que no estén en los datos (`inpc: { '2026-11': '…' }`, `tasasDeProrroga: { 2020: '…' }`).

## Demostración en línea

[cumplida.github.io/recargos-y-actualizacion](https://cumplida.github.io/recargos-y-actualizacion/): escriba el monto,
la fecha límite y la fecha de pago, y vea el factor, los recargos y el total, con la fuente de cada dato. Todo corre en
su navegador.

## Un cálculo hecho a mano

Un pago provisional de ISR de enero de 2026 por **$10,000**, con fecha límite el **17 de febrero de 2026**, se paga el
**20 de noviembre de 2026**.

**1. Factor de actualización (CFF 17-A).** El periodo va de febrero (mes en que debió pagarse) a noviembre de 2026 (mes
del pago). Se divide el INPC del mes anterior al más reciente (octubre de 2026: 147.026, DOF del 10 de noviembre de
2026) entre el del mes anterior al más antiguo (enero de 2026: 143.588, DOF del 10 de febrero de 2026):

147.026 ÷ 143.588 = 1.023943… → hasta el diezmilésimo: **1.0239**

**2. Contribución actualizada.** 10,000 × 1.0239 = **$10,239.00**; la actualización es **$239.00**.

**3. Meses de recargos (CFF 21).** «Por cada mes o fracción» desde el día del vencimiento: del 18 de febrero al 17 de
marzo es el primero, y así hasta el noveno, que termina el 17 de noviembre; el pago del 20 de noviembre cae en la
fracción del décimo. Son **10 meses**.

**4. Tasa.** La Ley de Ingresos de la Federación para 2026 (artículo 11, fracción I) fija 1.38 % mensual en prórroga;
el artículo 21 la incrementa en 50 %: 1.38 × 1.5 = **2.07 %** por mes de mora. Los diez meses caen en 2026:
10 × 2.07 = **20.70 %**.

**5. Recargos.** 10,239.00 × 20.70 % = **$2,119.47** (sobre el monto actualizado).

**6. A pagar.** El artículo 20 ajusta a pesos (de 1 a 50 centavos, hacia abajo; de 51 a 99, hacia arriba): contribución
10,000 + actualización 239 + recargos 2,119 = **$12,358**.

Es el primer caso de [`casos.json`](casos.json), que las dos implementaciones corren en cada cambio.

## Datos

| Archivo | Qué trae | Fuente |
| --- | --- | --- |
| [`datos/inpc.json`](datos/inpc.json) | INPC mensual de julio de 2018 a octubre de 2026, base segunda quincena de julio de 2018 = 100, con tres decimales | INEGI, publicado en el DOF; cada mes con su nota. Los 100 valores se cotejaron el 1 de diciembre de 2026 contra el texto de su nota en dof.gob.mx |
| [`datos/tasas-de-recargos.json`](datos/tasas-de-recargos.json) | Tasa mensual de prórroga de 2021 a 2027 (0.98 % de 2021 a 2025; 1.38 % en 2026 y 2027) | Ley de Ingresos de la Federación de cada año, fracción I del artículo de recargos, con su DOF |

La tasa de mora no se guarda: se calcula con la regla del artículo 21 (más 50 %, a centésimos; la milésima de 5 o más
sube).

## Fundamento legal

Textos leídos el 1 de diciembre de 2026 en la [Biblioteca fiscal de Cumplida](https://github.com/Cumplida/biblioteca-fiscal-mcp)
(edición abierta, `https://mcp.cumplida.com/mcp`, herramienta `leer_disposicion`):

- **CFF, artículo 17-A** (texto de la compilación vigente, última reforma DOF del 9 de abril de 2026). Primer párrafo:
  el factor se obtiene «dividiendo el Índice Nacional de Precios al Consumidor del mes anterior al más reciente del
  periodo entre el citado índice correspondiente al mes anterior al más antiguo de dicho periodo», sin actualizar por
  fracciones de mes. Segundo párrafo: si el INPC del mes anterior al más reciente no se ha publicado, se aplica el
  último publicado. Quinto párrafo: si el resultado es menor a 1, el factor es 1. Último párrafo: los factores «deberán
  calcularse hasta el diezmilésimo».
- **CFF, artículo 21**, texto vigente desde el 1 de enero de 2022 (DOF del 12 de noviembre de 2021). Actualización
  desde el mes en que debió pagarse; recargos sobre el monto actualizado, sumando la tasa de cada mes; tasa de mora
  igual a la que fija la ley más 50 %, a centésimos; «se causarán hasta por cinco años», salvo los casos del artículo
  67; «por cada mes o fracción que transcurra a partir del día en que debió hacerse el pago».
- **CFF, artículo 20**: el ajuste a pesos para efectuar el pago.
- **Ley de Ingresos de la Federación** de 2021 a 2025 (artículo 8, fracción I: 0.98 %) y de 2026 y 2027 (artículo 11,
  fracción I: 1.38 %, DOF del 7 de noviembre de 2025 y del 13 de noviembre de 2026).

## Decisiones que conviene conocer

- **Truncar en el cuarto decimal.** El artículo dice «hasta el diezmilésimo» y no dice si se redondea. Esta biblioteca
  trunca, que es la lectura usual; con `redondeo: 'redondear'` redondea. La diferencia es de un diezmilésimo en el
  factor: en $10,000, a lo más un peso.
- **A qué año pertenece cada mes de mora.** Cada mes va del día siguiente al vencimiento (o al aniversario mensual) al
  mismo día del mes siguiente, y toma la tasa del año en que **empieza**. Sólo importa cuando la tasa cambia de un año a
  otro (de 1.47 % en 2025 a 2.07 % en 2026); el detalle mes por mes viene en el resultado para revisarlo.
- **Tope de cinco años.** Se cuentan los primeros 60 meses desde el vencimiento, que es cuando dejan de causarse.
  Con `topeDeCincoAnios: false` se calculan todos (casos del artículo 67) y se avisa.
- **Redondeo de centavos.** El monto actualizado y los recargos se redondean al centavo; el ajuste a pesos del artículo
  20 se hace por concepto, como se captura en una declaración.

## Límites

- No determina la fecha límite: la da la ley de cada contribución (y, si cayó en inhábil, el artículo 12 del CFF;
  para eso está [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales)).
- No calcula multas, recargos de pagos a plazos o diferidos (artículo 66 y fracción II de la Ley de Ingresos), ni
  reducciones o condonaciones.
- No calcula pagos parciales: si se pagó una parte, calcule sobre la diferencia (artículo 21, cuarto párrafo).
- INPC sólo desde julio de 2018 (la base actual) y tasas desde 2021. Para fechas anteriores, pase los datos con su
  fuente.
- El INPC de noviembre de 2026 no estaba publicado al corte; el cálculo usa el último publicado y lo avisa, como manda
  el artículo 17-A.

## Cómo citar

> Cumplida (2026). *recargos-y-actualizacion: actualización y recargos de contribuciones (CFF 17-A y 21)* (versión
> 0.1.0). https://github.com/Cumplida/recargos-y-actualizacion

También en [`CITATION.cff`](CITATION.cff).

## Desarrollo

```sh
cd js && node --test
cd python && python -m unittest discover -s tests
python3 herramientas/sincronizar.py   # después de editar datos/: los copia a los paquetes y a docs/lib
```

Las dos versiones corren la misma batería, [`casos.json`](casos.json). Cómo contribuir:
[`CONTRIBUTING.md`](CONTRIBUTING.md). Soporte: [`SUPPORT.md`](SUPPORT.md). Seguridad: [`SECURITY.md`](SECURITY.md).

## English summary

`recargos-y-actualizacion` computes the inflation adjustment (article 17-A of Mexico's Federal Tax Code, using the
consumer price index INPC) and late-payment surcharges (article 21: monthly rate per month or fraction, the annual
Revenue Law rate plus 50 %, capped at five years) for taxes paid after their due date. INPC values (July 2018 – October
2026, each checked against its official gazette notice) and surcharge rates (2021–2027) ship as data with their
sources; missing data is reported, never estimated. Includes a step-by-step worked example. Zero dependencies; npm
package (ESM + types), Python package (standard library), CLI and an in-browser demo at
[cumplida.github.io/recargos-y-actualizacion](https://cumplida.github.io/recargos-y-actualizacion/). The packages are
not yet on npm or PyPI; install them from this repository. MIT licensed. Made by [Cumplida](https://cumplida.com).

<!-- cumplida:pie -->
---

## Sobre Cumplida

Cumplida es software de auditoría y cumplimiento fiscal para despachos contables de México. Con la e.firma de cada cliente descarga del SAT sus CFDI y declaraciones y los concilia todos los días para decirle al despacho qué falta, qué no cuadra y qué riesgo tiene.

[cumplida.com](https://cumplida.com) · [Biblioteca fiscal](https://cumplida.com/biblioteca) · [Calculadora de recargos y actualización](https://cumplida.com/herramientas/recargos-y-actualizacion) · [Todas las herramientas abiertas](https://github.com/Cumplida) · [hola@cumplida.com](mailto:hola@cumplida.com)

### Otras herramientas abiertas de Cumplida

| Repositorio | Qué hace | Para quién |
| --- | --- | --- |
| [biblioteca-fiscal-mcp](https://github.com/Cumplida/biblioteca-fiscal-mcp) | Ley fiscal y jurisprudencia de México por MCP, vigentes a una fecha y listas para citar. Sin cuenta, sólo lectura. | Asistentes de inteligencia artificial |
| [rfc-mx](https://github.com/Cumplida/rfc-mx) | Valida RFC y CURP con su dígito verificador y explica por qué no son válidos. JavaScript, Python y línea de comandos. | Contadores y fiscalistas · Quienes programan |
| [dias-habiles-fiscales](https://github.com/Cumplida/dias-habiles-fiscales) | Cuenta plazos fiscales en días hábiles conforme al artículo 12 del CFF, con los días inhábiles del SAT. JavaScript y Python. | Contadores y fiscalistas · Quienes programan |
| [calculadoras-de-nomina-mx](https://github.com/Cumplida/calculadoras-de-nomina-mx) | Calculadoras de nómina en línea y biblioteca de JavaScript y Python: ISR de sueldos con subsidio, aguinaldo, prima vacacional, PTU, finiquito y liquidación, y cuotas del IMSS e INFONAVIT. | Contadores y fiscalistas · Quienes programan |
| [datos-fiscales-mx](https://github.com/Cumplida/datos-fiscales-mx) | Datos fiscales de fuente oficial en JSON, CSV y Excel: tarifas del ISR y del RESICO, UMA, salarios mínimos, INPC, recargos, cuotas del IMSS y el calendario fiscal 2027. | Contadores y fiscalistas · Quienes programan |
| [herramientas-fiscales-mcp](https://github.com/Cumplida/herramientas-fiscales-mcp) | Servidor MCP local para su asistente de inteligencia artificial: valida RFC y CURP, cuenta plazos en días hábiles, calcula recargos, lee CFDI, cruza el 69-B y calcula ISR de sueldos, aguinaldo y finiquito, con su fundamento. | Asistentes de inteligencia artificial |
| [skills-fiscales-mx](https://github.com/Cumplida/skills-fiscales-mx) | Skills para Claude: consulta de ley fiscal con la versión vigente a la fecha del hecho, explicar un CFDI, contar un plazo fiscal y revisar proveedores en el 69-B. | Asistentes de inteligencia artificial |
| [listas-69b-mx](https://github.com/Cumplida/listas-69b-mx) | Las listas de los artículos 69 y 69-B del CFF publicadas por el SAT, normalizadas y con historial. | Contadores y fiscalistas · Quienes programan |
| [cfdi-lector](https://github.com/Cumplida/cfdi-lector) | Lee CFDI 4.0 y 3.3 (ingreso, egreso, traslado, pago y nómina) con sus complementos y los entrega como datos. JavaScript, Python y línea de comandos. | Quienes programan |
| [xml-a-excel](https://github.com/Cumplida/xml-a-excel) | Convierte los XML de sus CFDI, sueltos o en ZIP, a un Excel con comprobantes, conceptos, pagos, nómina y resumen por mes. En su navegador, sin subir nada. | Contadores y fiscalistas |
| [plantillas-fiscales-mx](https://github.com/Cumplida/plantillas-fiscales-mx) | Plantillas de Excel y formatos de Word para contadores: control de cartera, recargos, plazos en días hábiles, IVA mensual, ISR de sueldos y validación de RFC, sin macros y con su fundamento. | Contadores y fiscalistas |

<sub>© 2026 Cumplida · Zapopan, Jalisco, México · Licencia de este repositorio: [MIT](LICENSE) · No constituye asesoría fiscal ni legal.</sub>
<!-- /cumplida:pie -->
