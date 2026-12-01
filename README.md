# Clase: Subprogramas — PHP llamando a Python

## Objetivo
Mostrar que un **subprograma** es una unidad de código que **recibe parámetros, ejecuta una tarea y retorna un resultado**, incluso cuando está escrito en **otro lenguaje** y corre como **otro proceso**.

## Archivos
| Archivo | Rol |
|---|---|
| `index.php` | Programa principal: formulario web, arma los parámetros y llama al subprograma |
| `calculadora_factura.py` | Subprograma externo: recibe JSON, calcula la factura y devuelve JSON |

## Flujo
```
[Navegador] --formulario--> [index.php]
                               │ json_encode(parámetros)
                               ▼  stdin
                     [calculadora_factura.py]
                               │ calcular_factura()
                               │   ├─ validar_datos()
                               │   ├─ calcular_subtotal() ─> calcular_importe_linea()
                               │   ├─ calcular_descuento()
                               │   └─ calcular_impuesto()
                               ▼  stdout (JSON)
                          [index.php] json_decode() --> muestra la factura
```

## Cómo ejecutarlo
Requisitos: PHP 7.4+ y Python 3.

```bash
cd factura_subprogramas
php -S localhost:8000
```
Abrir `http://localhost:8000` en el navegador.

**XAMPP / Windows:** copiar la carpeta a `htdocs/` y, si es necesario, cambiar en `index.php`:
```php
const PYTHON = 'python';   // o 'py', o la ruta completa: 'C:\\Python312\\python.exe'
```

Probar el subprograma solo, sin PHP:
```bash
echo '{"cliente":"Ana","items":[{"descripcion":"A","cantidad":2,"precio":10}],"descuento":0,"impuesto":15}' | python3 calculadora_factura.py
```

## Conceptos para explicar en clase
1. **Definición vs. llamada:** `def calcular_impuesto(...)` define; `calcular_impuesto(base, 15)` llama.
2. **Parámetros formales y reales:** `porcentaje` (formal) recibe `datos["impuesto"]` (real).
3. **Parámetros por defecto:** `calcular_impuesto(base, porcentaje=15)`.
4. **Funciones vs. procedimientos:** `calcular_descuento` retorna un valor; `validar_datos` solo verifica y lanza error.
5. **Retorno múltiple:** `calcular_subtotal` retorna una tupla `(lineas, subtotal)`.
6. **Llamadas anidadas:** `calcular_subtotal` llama a `calcular_importe_linea`.
7. **Subprogramas en PHP también:** `llamarSubprogramaPython()`, `moneda()`, `e()`.
8. **Interoperabilidad:** el "contrato" entre lenguajes es el formato JSON (entrada y salida) y los canales stdin/stdout.
9. **Manejo de errores:** Python devuelve `{"ok": false, "error": "..."}` y PHP lo muestra.

## Ejercicios propuestos
1. Agregar un subprograma `calcular_propina(total, porcentaje)` en Python y mostrarlo en PHP.
2. Aplicar descuento solo si el subtotal supera L 500 (nuevo parámetro `minimo_descuento`).
3. Cambiar la comunicación para enviar los datos por argumento (`sys.argv[1]`) en lugar de stdin y discutir ventajas y desventajas.
4. Crear un subprograma que genere un número de factura correlativo.
