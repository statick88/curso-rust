async (page) => {
  const root = page.url();
  const viewport = page.viewportSize();
  const lab = await page.evaluate(() => new URL('laboratorios/03-funciones.html', location.href).href);
  const expected = [
    [
      ['Compra', 'Precio (centavos por unidad)', 'Cantidad (unidades)', 'Descuento por compra (centavos)'],
      ['1', '1200', '4', '800'], ['2', '250', '3', '50'],
    ],
    [
      ['Criterio', 'Máximo', 'Asignación de puntos'],
      ['Definición', '4', '1 por el nombre; 2 por los tres parámetros u32 en orden; 1 por el tipo de retorno.'],
      ['Cálculo', '4', '2 por calcular el subtotal en la función; 2 por devolver la resta del descuento como expresión final.'],
      ['Llamadas', '4', '2 por cada compra que llama a la misma función con los datos correspondientes.'],
      ['Recibos', '4', 'Por cada línea: 1 por el valor correcto y 1 por su etiqueta y unidad.'],
      ['Justificación', '4', 'Por cada fila: 1 por el subtotal correcto y 1 por compararlo con el descuento.'],
    ],
  ];
  const checks = [];
  try {
    await page.goto(lab);
    for (const [width, height] of [[375, 812], [1440, 900]]) {
      await page.setViewportSize({ width, height });
      checks.push(await page.evaluate(async ({ width, expected }) => {
        await document.fonts.ready;
        const scrollWidth = document.documentElement.scrollWidth;
        // El viewport CSS puede redondear un píxel; no se tolera desborde real.
        if (Math.abs(innerWidth - width) > 1 || scrollWidth > innerWidth) {
          throw new Error(`Página: scrollWidth=${scrollWidth}, innerWidth=${innerWidth}, esperado=${width}`);
        }
        const tables = Array.from(document.querySelectorAll('main table'));
        if (tables.length !== expected.length) throw new Error(`Número de tablas: ${tables.length}`);
        const measurements = tables.map((table, i) => {
          const rows = Array.from(table.rows, row => Array.from(row.cells, cell => cell.innerText.trim()));
          if (JSON.stringify(rows) !== JSON.stringify(expected[i])) throw new Error(`Contenido de tabla ${i + 1}: ${JSON.stringify(rows)}`);
          table.scrollLeft = table.scrollWidth;
          const { clientWidth, scrollWidth, scrollLeft } = table;
          table.scrollLeft = 0;
          const { display, overflowX } = getComputedStyle(table);
          const ok = width === 375 ? scrollLeft > 0 && ['auto', 'scroll'].includes(overflowX)
                                   : display === 'table' && scrollLeft === 0;
          if (!ok) throw new Error(`Tabla ${i + 1} a ${width}px: ${display}, ${overflowX}, ${clientWidth}/${scrollWidth}, scrollLeft=${scrollLeft}`);
          return { clientWidth, scrollWidth, scrollLeft };
        });
        return { innerWidth, scrollWidth, tables: measurements };
      }, { width, expected }));
    }
    return { lab, checks };
  } finally {
    if (viewport) await page.setViewportSize(viewport);
    await page.goto(root);
  }
}
