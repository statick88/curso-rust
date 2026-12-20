-- En HTML se conserva el control nativo y su interacción con el teclado.
if FORMAT:match('^html') then return {} end

local etiquetas = {
  ['<details>'] = true, ['</details>'] = true,
  ['<summary>'] = true, ['</summary>'] = true,
}

local function quitar_etiqueta(elemento)
  if elemento.format == 'html' and etiquetas[elemento.text] then return {} end
end

return {{ RawBlock = quitar_etiqueta, RawInline = quitar_etiqueta }}
