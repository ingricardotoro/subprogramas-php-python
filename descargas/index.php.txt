<?php
/*
 * PROGRAMA PRINCIPAL EN PHP
 * =========================
 * Muestra un formulario de factura y, al enviarlo, llama al subprograma
 * en Python (calculadora_factura.py) pasándole los datos como JSON.
 */

// Comando para ejecutar Python. En Windows (XAMPP) suele ser "python" o "py".
const PYTHON = 'python3';
const SCRIPT = __DIR__ . '/calculadora_factura.py';

/**
 * SUBPROGRAMA PHP: llama a un programa externo en Python.
 *
 * @param array $parametros Datos que se enviarán al subprograma
 * @return array            Resultado devuelto por Python (decodificado)
 */
function llamarSubprogramaPython(array $parametros): array
{
    $comando = PYTHON . ' ' . escapeshellarg(SCRIPT);

    // Canales: 0 = entrada (stdin), 1 = salida (stdout), 2 = errores (stderr)
    $canales = [0 => ['pipe', 'r'], 1 => ['pipe', 'w'], 2 => ['pipe', 'w']];
    $proceso = proc_open($comando, $canales, $tuberias);

    if (!is_resource($proceso)) {
        return ['ok' => false, 'error' => 'No se pudo iniciar Python.'];
    }

    // 1. ENVIAR parámetros a Python
    fwrite($tuberias[0], json_encode($parametros, JSON_UNESCAPED_UNICODE));
    fclose($tuberias[0]);

    // 2. RECIBIR el resultado de Python
    $salida  = stream_get_contents($tuberias[1]);
    $errores = stream_get_contents($tuberias[2]);
    fclose($tuberias[1]);
    fclose($tuberias[2]);
    proc_close($proceso);

    $resultado = json_decode($salida, true);
    if ($resultado === null) {
        return ['ok' => false, 'error' => 'Respuesta inválida de Python. ' . $errores];
    }
    return $resultado;
}

/** SUBPROGRAMA PHP: formatea un número como moneda (Lempiras). */
function moneda(float $valor): string
{
    return 'L ' . number_format($valor, 2);
}

/** SUBPROGRAMA PHP: escapa texto para mostrarlo en HTML de forma segura. */
function e(string $texto): string
{
    return htmlspecialchars($texto, ENT_QUOTES, 'UTF-8');
}

// ---------------- Lógica principal ----------------
$resultado = null;
$filas = 3; // cantidad de líneas de producto en el formulario

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Armar los parámetros a partir del formulario
    $items = [];
    foreach ($_POST['descripcion'] as $i => $desc) {
        if (trim($desc) === '') continue; // ignorar filas vacías
        $items[] = [
            'descripcion' => trim($desc),
            'cantidad'    => (float) $_POST['cantidad'][$i],
            'precio'      => (float) $_POST['precio'][$i],
        ];
    }

    $parametros = [
        'cliente'   => trim($_POST['cliente']) ?: 'Consumidor final',
        'items'     => $items,
        'descuento' => (float) $_POST['descuento'],
        'impuesto'  => (float) $_POST['impuesto'],
    ];

    // >>> LLAMADA AL SUBPROGRAMA EN PYTHON <<<
    $resultado = llamarSubprogramaPython($parametros);
}
?>
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Factura simple · PHP + Python</title>
<style>
    * { box-sizing: border-box; }
    body { font-family: system-ui, sans-serif; background: #f2f4f8; margin: 0; padding: 2rem; color: #222; }
    .contenedor { max-width: 820px; margin: auto; }
    .tarjeta { background: #fff; border-radius: 10px; padding: 1.5rem; margin-bottom: 1.5rem; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
    h1 { margin-top: 0; font-size: 1.5rem; }
    h1 small { display: block; font-size: .85rem; color: #666; font-weight: normal; }
    label { font-size: .85rem; color: #555; display: block; margin-bottom: .25rem; }
    input { width: 100%; padding: .5rem; border: 1px solid #ccc; border-radius: 6px; font-size: .95rem; }
    table { width: 100%; border-collapse: collapse; }
    th, td { padding: .45rem; text-align: left; }
    th { font-size: .8rem; text-transform: uppercase; color: #666; border-bottom: 2px solid #e4e7ec; }
    .fila { display: flex; gap: 1rem; margin: 1rem 0; }
    .fila > div { flex: 1; }
    button { background: #2f5bea; color: #fff; border: 0; padding: .7rem 1.4rem; border-radius: 6px; font-size: 1rem; cursor: pointer; }
    button.sec { background: #e4e7ec; color: #222; }
    .num { text-align: right; }
    .totales td { border-top: 1px solid #e4e7ec; }
    .total td { font-weight: bold; font-size: 1.1rem; }
    .error { background: #fde8e8; color: #9b1c1c; padding: 1rem; border-radius: 6px; }
    .nota { font-size: .8rem; color: #777; }</style>
</head>
<body>
<div class="contenedor">

    <div class="tarjeta">
        <h1>Factura simple
            <small>PHP muestra el formulario · Python calcula la factura (subprograma)</small>
        </h1>

        <form method="post">
            <label>Cliente</label>
            <input name="cliente" placeholder="Consumidor final"
                   value="<?= e($_POST['cliente'] ?? '') ?>">

            <table id="productos" style="margin-top:1rem">
                <thead><tr><th>Descripción</th><th style="width:110px">Cantidad</th><th style="width:140px">Precio unit.</th></tr></thead>
                <tbody>
                <?php for ($i = 0; $i < max($filas, count($_POST['descripcion'] ?? [])); $i++): ?>
                    <tr>
                        <td><input name="descripcion[]" value="<?= e($_POST['descripcion'][$i] ?? '') ?>"></td>
                        <td><input name="cantidad[]" type="number" step="any" min="0" value="<?= e($_POST['cantidad'][$i] ?? '1') ?>"></td>
                        <td><input name="precio[]" type="number" step="0.01" min="0" value="<?= e($_POST['precio'][$i] ?? '0') ?>"></td>
                    </tr>
                <?php endfor; ?>
                </tbody>
            </table>
            <button type="button" class="sec" onclick="agregarFila()" style="margin-top:.5rem">+ Agregar producto</button>

            <div class="fila">
                <div>
                    <label>Descuento (%)</label>
                    <input name="descuento" type="number" step="0.01" min="0" max="100" value="<?= e($_POST['descuento'] ?? '0') ?>">
                </div>
                <div>
                    <label>Impuesto ISV (%)</label>
                    <input name="impuesto" type="number" step="0.01" min="0" value="<?= e($_POST['impuesto'] ?? '15') ?>">
                </div>
            </div>

            <button type="submit">Calcular factura</button>
        </form>
    </div>

    <?php if ($resultado !== null): ?>
    <div class="tarjeta">
        <?php if (!$resultado['ok']): ?>
            <div class="error"><strong>Error:</strong> <?= e($resultado['error']) ?></div>
        <?php else: ?>
            <h1>Resultado <small>Cliente: <?= e($resultado['cliente']) ?></small></h1>
            <table>
                <thead><tr><th>Descripción</th><th class="num">Cant.</th><th class="num">Precio</th><th class="num">Importe</th></tr></thead>
                <tbody>
                <?php foreach ($resultado['lineas'] as $l): ?>
                    <tr>
                        <td><?= e($l['descripcion']) ?></td>
                        <td class="num"><?= $l['cantidad'] ?></td>
                        <td class="num"><?= moneda($l['precio']) ?></td>
                        <td class="num"><?= moneda($l['importe']) ?></td>
                    </tr>
                <?php endforeach; ?>
                </tbody>
                <tbody class="totales">
                    <tr><td colspan="3" class="num">Subtotal</td><td class="num"><?= moneda($resultado['subtotal']) ?></td></tr>
                    <tr><td colspan="3" class="num">Descuento (<?= $resultado['porcentaje_descuento'] ?>%)</td><td class="num">- <?= moneda($resultado['descuento']) ?></td></tr>
                    <tr><td colspan="3" class="num">Base imponible</td><td class="num"><?= moneda($resultado['base_imponible']) ?></td></tr>
                    <tr><td colspan="3" class="num">ISV (<?= $resultado['porcentaje_impuesto'] ?>%)</td><td class="num"><?= moneda($resultado['impuesto']) ?></td></tr>
                    <tr class="total"><td colspan="3" class="num">TOTAL</td><td class="num"><?= moneda($resultado['total']) ?></td></tr>
                </tbody>
            </table>
            <p class="nota">Cálculo realizado por <code>calculadora_factura.py</code> y devuelto a PHP en formato JSON.</p>
        <?php endif; ?>
    </div>
    <?php endif; ?>

</div>

<script>
// Agrega una fila vacía de producto al formulario
function agregarFila() {
    const fila = document.querySelector('#productos tbody tr').cloneNode(true);
    fila.querySelectorAll('input').forEach(inp => inp.value = inp.name === 'cantidad[]' ? 1 : (inp.name === 'precio[]' ? 0 : ''));
    document.querySelector('#productos tbody').appendChild(fila);
}
</script>
</body>
</html>
